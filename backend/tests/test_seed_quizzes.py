# 4.3: starter quizzes are published from the approved bank with no model calls.
import asyncio

import knowledge
import quiz_bank
import seed_quizzes
from agents.content import repo


def _use_tmp_db(monkeypatch, tmp_path):
    monkeypatch.setattr(quiz_bank, "DB_PATH", tmp_path / "quiz_bank.db")


def test_seed_publishes_quizzes_that_can_be_taken(monkeypatch, tmp_path):
    _use_tmp_db(monkeypatch, tmp_path)
    report = seed_quizzes.seed()
    assert all(row["published"] == 1 for row in report)
    published = {q["id"]: q for q in quiz_bank.list_published()}
    assert set(published) == {"seed-amr-basics-en", "seed-amr-basics-kn", "seed-safe-use-en", "seed-safe-use-kn"}

    attempt = asyncio.run(quiz_bank.create_attempt("seed-amr-basics-en", 1))
    snapshot = quiz_bank._load_snapshot("seed-amr-basics-en", 1)
    answers = [{"questionId": q["id"], "selectedIndex": q["correctIndex"]} for q in snapshot["questions"]]
    result = asyncio.run(quiz_bank.submit_attempt(attempt["id"], answers))
    assert result["result"]["scorePercent"] == 100


def test_seed_is_idempotent_and_hides_answers(monkeypatch, tmp_path):
    _use_tmp_db(monkeypatch, tmp_path)
    seed_quizzes.seed()
    assert all(row["published"] is None for row in seed_quizzes.seed())
    public = quiz_bank.get_published("seed-safe-use-en")
    assert public["version"] == 1
    assert all("correctIndex" not in q and "citations" not in q for q in public["questions"])


def test_every_seeded_question_is_approved_and_cited():
    approved = {q["id"]: q for q in repo().quiz}
    for quiz_id in seed_quizzes.SEED_QUIZZES:
        for lang in seed_quizzes.LANGS:
            quiz = seed_quizzes.build(quiz_id, lang)
            assert quiz["questionCount"] == 8
            for q in quiz["questions"]:
                bank = approved[q["id"]]
                assert q["question"] == bank["question"][lang] and q["correctIndex"] == bank["correctIndex"]
                (cite,) = q["citations"]
                if cite["provenance"] == "approved-lesson-block":
                    assert cite["chunkId"].removeprefix("block-") in repo().block_by_id
                else:
                    # a corpus citation must quote the chunk it names
                    chunk = knowledge.get_chunk(cite["chunkId"])
                    assert chunk and quiz_bank._compact(cite["quote"]) in quiz_bank._compact(chunk["text"])


def test_promoted_candidates_cite_their_corpus_passage():
    quiz = seed_quizzes.build("seed-amr-basics", "en")
    corpus = [q for q in quiz["questions"] if repo().quiz_by_id[q["id"]].get("sourceRef", {}).get("documentId")]
    assert corpus, "expected at least one promoted candidate in the seed"
    assert all(q["citations"][0]["provenance"] != "approved-lesson-block" for q in corpus)


def test_session_question_budget_ends_the_quiz(client):
    # with 30 questions in the bank, follow-ups must stop at the budget for the session length
    from agents import tutor_agent
    for minutes in (5, 10, 15):
        sid = client.post("/session/start", json={"topic": "antibiotics", "durationMinutes": minutes, "lang": "en",
                                                  "priorGaps": []}).json()["sessionId"]
        pending = client.post("/session/step", json={"sessionId": sid, "action": "approve"}).json()["questions"]
        answered = 0
        while pending:
            q = pending.pop(0)
            key = repo().quiz_by_id[q["id"]]["correctIndex"]
            out = client.post("/session/step", json={"sessionId": sid, "action": "answer",
                                                     "answers": [{"questionId": q["id"], "selectedIndex": key}]}).json()
            answered += 1
            pending += [n for n in out["tutor"]["nextQuestions"] if n["id"] not in {p["id"] for p in pending}]
            assert answered <= 20, "quiz never ended"
        assert answered == tutor_agent.question_budget(minutes)
