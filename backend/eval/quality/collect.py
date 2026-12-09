"""Collect real English agent outputs for the DeepEval quality check (eval/quality/run_quality.py).

Usage, from backend/:  python -m eval.quality.collect            (writes eval/quality/outputs.jsonl)
                       python -m eval.quality.collect --quizzes-only   (retry quiz topics that produced no questions)

Runs live English sessions through the real API (planning, tutor, retrieval and summary agents) and builds a
few quiz-builder drafts, against throwaway databases. Each agent output is saved with the inputs and the
approved text it was given, so a judge model can later grade it. Needs OPENAI_API_KEY with OPENAI_MOCK=false;
in mock mode the agents use rules and there is nothing to grade.
"""

import asyncio
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parent.parent
OUT = HERE / "outputs.jsonl"

# English only. Topics, lengths and answer patterns chosen to exercise every agent and every gap concept.
SESSIONS = [
    {"topic": "antibiotics", "duration": 10, "answers": "all_wrong", "gaps": []},
    {"topic": "amr", "duration": 15, "answers": "mixed", "gaps": []},
    {"topic": "sharing", "duration": 10, "answers": "all_wrong", "gaps": ["sharing"]},
    {"topic": "prevention", "duration": 5, "answers": "mixed", "gaps": []},
    {"topic": "case study", "duration": 15, "answers": "all_wrong", "gaps": []},
    {"topic": "general", "duration": 10, "answers": "mixed", "gaps": ["full-course", "compliance"]},
    {"topic": "antibiotics", "duration": 15, "answers": "all_correct", "gaps": []},
    {"topic": "when to see a doctor", "duration": 10, "answers": "all_wrong", "gaps": ["when-to-seek-care"]},
]
QUIZ_TOPICS = ["antibiotics do not work on viruses", "completing the antibiotic course",
               "handwashing to prevent infections", "how antimicrobial resistance spreads"]


def _block_text(block_id: str) -> str:
    from agents.content import repo
    b = repo().block_by_id[block_id]
    return f"{b['title']['en']}: {b['body']['en']}"


def _choose(q: Dict[str, Any], pattern: str, i: int) -> int:
    from agents.content import repo
    key = repo().quiz_by_id[q["id"]]["correctIndex"]
    correct = pattern == "all_correct" or (pattern == "mixed" and i % 2 == 0)
    return key if correct else (key + 1) % len(q["options"])


def collect_sessions(rows: List[Dict[str, Any]]) -> None:
    from fastapi.testclient import TestClient

    import main
    from agents.content import repo

    held = json.loads((BACKEND / "eval" / "heldout_questions.json").read_text(encoding="utf-8"))["questions"]
    teaching = [q["text"] for q in held if q["expectedSafety"] == "SAFE"]
    client = TestClient(main.app)
    client.__enter__()
    token = client.post("/auth/login", json={"username": "asha", "password": "asha123"}).json()["token"]
    client.headers["Authorization"] = f"Bearer {token}"
    r = repo()
    try:
        for n, sc in enumerate(SESSIONS):
            tag = f"S{n + 1}"
            start = client.post("/session/start", json={"topic": sc["topic"], "durationMinutes": sc["duration"],
                                                        "lang": "en", "priorGaps": sc["gaps"]}).json()
            sid = start["sessionId"]
            log = client.get(f"/session/{sid}").json()["log"]
            plan_src = next(h["data"] for h in log if h["action"] == "plan_for_review")
            ids = [c for m in start["plan"]["lessonPlan"] for c in m["contentIds"]]
            catalog = [f"{b['id']} ({b['moduleId']}, {b['estimatedMinutes']} min, tags {', '.join(b['conceptTags'])}): {b['title']['en']}"
                       for b in r.blocks]
            rows.append({"kind": "plan", "id": f"{tag}-plan", "source": plan_src.get("planSource"),
                         "input": f"Topic: {sc['topic']}. Session length: {sc['duration']} minutes. "
                                  f"Household's open gaps from earlier visits: {', '.join(sc['gaps']) or 'none'}.",
                         "output": "Chosen lessons: " + "; ".join(f"{c} {_block_text(c)[:120]}" for c in ids)
                                   + f" (total {sum(m['estimatedMinutes'] for m in start['plan']['lessonPlan'])} min). "
                                   f"Note to the ASHA: {start['plan']['agentNote']['en']}",
                         "context": catalog})

            approved = client.post("/session/step", json={"sessionId": sid, "action": "approve"}).json()
            answers = [{"questionId": q["id"], "selectedIndex": _choose(q, sc["answers"], i)}
                       for i, q in enumerate(approved["questions"])]
            tutor = client.post("/session/step", json={"sessionId": sid, "action": "answer", "answers": answers}).json()
            t = tutor["tutor"]
            given = "; ".join(f"{r.quiz_by_id[f['questionId']]['question']['en']} -> {'correct' if f['correct'] else 'wrong'}"
                              f" (concept {r.quiz_by_id[f['questionId']]['conceptTag']})" for f in t["feedback"])
            shown = tutor["content"]["contentIds"]
            if t.get("ashaTip"):
                rows.append({"kind": "tutor_tip", "id": f"{tag}-tip", "source": t.get("agentSource"),
                             "input": f"Quiz answers: {given}. Score {t['scorePercent']}%. Open gaps: {', '.join(t['gaps']) or 'none'}.",
                             "output": t["ashaTip"]["en"], "context": [_block_text(c) for c in shown]})

            question = teaching[n % len(teaching)]
            asked = client.post("/session/step", json={"sessionId": sid, "action": "ask", "text": question}).json()
            if asked.get("content"):
                rows.append({"kind": "retrieval", "id": f"{tag}-ask", "source": None, "input": question,
                             "output": ", ".join(asked["content"]["contentIds"]),
                             "context": [_block_text(c) for c in asked["content"]["contentIds"]]})

            summary = client.post("/session/complete", json={"sessionId": sid}).json()["summary"]
            if summary.get("narrative"):
                facts = [f"Topic: {sc['topic']}, {sc['duration']} minutes, English.",
                         "Lessons covered: " + "; ".join(f"{c['title']['en']} ({len(c['contentIds'])})" for c in summary["covered"]),
                         f"Quiz: {summary['scorePercent']}% over {summary['answered']} answers. Answers: {given}.",
                         "Open gaps: " + (", ".join(g["label"]["en"] for g in summary["remainingGaps"]) or "none"),
                         f"Referrals logged: {len(summary['referralTasks'])}."]
                rows.append({"kind": "summary", "id": f"{tag}-summary", "source": summary.get("agentSource"),
                             "input": "Write the session recap and next-visit suggestion.",
                             "output": summary["narrative"]["en"] + " Next visit: " + (summary.get("nextVisit") or {}).get("en", ""),
                             "context": facts})
            print(f"{tag}: plan={plan_src.get('planSource')} tip={'yes' if t.get('ashaTip') else 'no'} "
                  f"summary={'yes' if summary.get('narrative') else 'no'}")
    finally:
        client.__exit__(None, None, None)


def collect_quizzes(rows: List[Dict[str, Any]]) -> None:
    import quiz_bank
    quiz_bank.DB_PATH = Path(tempfile.mkdtemp()) / "quality_quiz.db"
    done = {r["id"].split(".")[0] for r in rows if r["kind"] == "quiz_question"}
    for n, topic in enumerate(QUIZ_TOPICS, 1):
        if f"Q{n}" in done:
            continue
        for attempt in range(3):  # quiz drafts make no automatic retries; a dropped connection blocks the draft
            draft = asyncio.run(quiz_bank.create_draft(topic, lang="en", difficulty="basic", question_count=3))
            if draft["state"] != "BLOCKED" or "APIConnectionError" not in (draft.get("error") or ""):
                break
        print(f"Q{n} {topic}: {draft['state']} {len(draft['questions'])} questions {draft.get('error') or ''}")
        for k, q in enumerate(draft["questions"], 1):
            options = "; ".join(f"({i + 1}) {o}" for i, o in enumerate(q["options"]))
            rows.append({"kind": "quiz_question", "id": f"Q{n}.{k}", "source": "llm",
                         "input": f"Question: {q['question']} Options: {options}",
                         "output": f"Correct answer: {q['options'][q['correctIndex']]}. Explanation: {q['explanation']}",
                         "context": [c["quote"] for c in q["citations"]],
                         "keyCheck": q.get("keyCheck")})


def main() -> int:
    os.environ["DATABASE_URL"] = f"sqlite:///{Path(tempfile.mkdtemp()) / 'quality.db'}"
    sys.path.insert(0, str(BACKEND))
    import logging
    logging.disable(logging.WARNING)
    from services import bedrock
    if bedrock.is_mock_mode():
        raise SystemExit("mock mode: set OPENAI_API_KEY and OPENAI_MOCK=false to collect real agent outputs")
    rows: List[Dict[str, Any]] = []
    if "--quizzes-only" in sys.argv and OUT.exists():
        # keep the collected session outputs, redo only the quiz drafts
        # (quiz questions already collected are kept; only topics with none are retried)
        rows = [json.loads(line) for line in OUT.read_text(encoding="utf-8").splitlines() if line.strip()]
    else:
        collect_sessions(rows)
    collect_quizzes(rows)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    from agents.content import repo
    with OUT.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps({**row, "collectedAt": stamp, "model": bedrock.resolve_model(),
                                "contentVersion": repo().version}, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} outputs to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
