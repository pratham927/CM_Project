"""Publish starter quizzes from the approved question bank in content/modules.json. No model calls.

Usage, from backend/:  python seed_quizzes.py           (publish or update the starter quizzes)
                       python seed_quizzes.py --check   (print what would be published, change nothing)

A fresh checkout has an empty quiz catalogue until someone builds a quiz with the OpenAI key. This script
fills it with quizzes made only from reviewed questions, so learners (and the browser tests) have something
to take straight away. Each question cites the corpus passage it was written from, or, when it was written
from a lesson block, that approved block. Running it again is safe: a quiz gets a new version only when its
questions changed (for example after contentVersion is raised).
"""

import argparse
import json
import sys
from typing import Any, Dict, List, Optional

import knowledge
import quiz_bank
from agents.content import repo

# quiz id -> (title per language, concept tags, questions per tag)
SEED_QUIZZES = {
    "seed-amr-basics": ({"en": "Antibiotics and AMR basics", "kn": "ಪ್ರತಿಜೀವಕ ಮತ್ತು AMR ಮೂಲಭೂತ"},
                        ["antibiotics", "AMR", "resistance", "prevention"], 2),
    "seed-safe-use": ({"en": "Using antibiotics safely", "kn": "ಪ್ರತಿಜೀವಕಗಳ ಸುರಕ್ಷಿತ ಬಳಕೆ"},
                      ["full-course", "compliance", "sharing", "when-to-seek-care"], 2),
}
LANGS = ("en", "kn")


def _passage_citation(ref: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    # find the corpus chunk that holds the candidate's cited passage
    passage = quiz_bank._compact(ref.get("passage", ""))
    if not passage:
        return None
    for chunk in knowledge.search(ref["passage"], limit=20, expand=False):
        if chunk["documentId"] == ref.get("documentId") and passage in quiz_bank._compact(chunk["text"]):
            return {key: chunk.get(key) for key in ("chunkId", "documentId", "title", "url", "location", "provenance")} \
                | {"quote": ref["passage"]}
    return None


def _block_citation(block_id: str, lang: str) -> Dict[str, Any]:
    block = repo().block_by_id[block_id]
    return {"chunkId": f"block-{block_id}", "documentId": "content/modules.json",
            "title": block["title"][lang], "url": None, "location": f"Lesson block {block_id} ({block['source']})",
            "provenance": "approved-lesson-block", "quote": block["body"][lang][:600]}


def _citation(q: Dict[str, Any], lang: str) -> Dict[str, Any]:
    ref = q.get("sourceRef") or {}
    if ref.get("blockId"):
        return _block_citation(ref["blockId"], lang)
    found = _passage_citation(ref) if ref.get("documentId") else None
    if found:
        return found
    # the original five questions predate sourceRef: cite the first approved block that teaches the concept
    block = next(b for b in repo().blocks if q["conceptTag"].lower() in (t.lower() for t in b["conceptTags"]))
    return _block_citation(block["id"], lang)


def build(quiz_id: str, lang: str) -> Dict[str, Any]:
    titles, tags, per_tag = SEED_QUIZZES[quiz_id]
    chosen: List[Dict[str, Any]] = []
    for tag in tags:
        chosen += [q for q in repo().quiz if q["conceptTag"] == tag][:per_tag]
    questions = [{
        "id": f"{q['id']}", "question": q["question"][lang], "options": [o[lang] for o in q["options"]],
        "correctIndex": q["correctIndex"], "explanation": q["explanation"][lang], "conceptTag": q["conceptTag"],
        "citations": [_citation(q, lang)],
    } for q in chosen]
    return {"id": f"{quiz_id}-{lang}", "title": titles[lang], "topic": titles["en"], "lang": lang,
            "difficulty": "basic", "questionCount": len(questions), "questions": questions}


def _latest(quiz_id: str) -> Optional[Dict[str, Any]]:
    with quiz_bank._connect() as conn:
        row = conn.execute("SELECT payload FROM quiz_versions WHERE quiz_id=? ORDER BY version DESC LIMIT 1",
                           (quiz_id,)).fetchone()
    return json.loads(row["payload"]) if row else None


def publish(quiz: Dict[str, Any]) -> Optional[int]:
    """Publish quiz as a new immutable version unless the latest version already has these questions."""
    quiz_bank._ensure_db()
    latest = _latest(quiz["id"])
    if latest and latest["questions"] == quiz["questions"] and latest["title"] == quiz["title"]:
        return None
    version = (latest["version"] if latest else 0) + 1
    now = quiz_bank._now()
    snapshot = dict(quiz, version=version, publishedAt=now)
    # published versions only: seeded quizzes have no editable draft, since their block citations are not
    # corpus chunks the quiz builder could re-validate
    with quiz_bank._connect() as conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("INSERT INTO quiz_versions(quiz_id,version,payload,published_at) VALUES(?,?,?,?)",
                     (quiz["id"], version, json.dumps(snapshot, ensure_ascii=False), now))
    return version


def seed(dry_run: bool = False) -> List[Dict[str, Any]]:
    report = []
    for quiz_id in SEED_QUIZZES:
        for lang in LANGS:
            quiz = build(quiz_id, lang)
            version = None if dry_run else publish(quiz)
            report.append({"id": quiz["id"], "questions": [q["id"] for q in quiz["questions"]],
                           "published": version})
    return report


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="print the quizzes without publishing")
    args = parser.parse_args(argv)
    for row in seed(dry_run=args.check):
        state = "unchanged" if row["published"] is None else f"published v{row['published']}"
        print(f"{row['id']}: {len(row['questions'])} questions ({', '.join(row['questions'])}) - "
              f"{'check only' if args.check else state}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
