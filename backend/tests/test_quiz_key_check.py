# 4.2: each generated question gets an advisory second opinion on its answer key, from its quotes alone.
import asyncio

import pytest

import quiz_bank
from tests.test_quiz_bank import _configure, _proposal, _q, _search


def _fake_checker(monkeypatch, answers):
    # answers: question text -> answerIndex (or an Exception to raise)
    seen = []

    async def fake(prompt, schema, **kwargs):
        seen.append(prompt)
        for text, answer in answers.items():
            if text in prompt:
                if isinstance(answer, Exception):
                    raise answer
                return schema(answerIndex=answer, reason="from the passage")
        raise AssertionError("unexpected question")

    monkeypatch.setattr(quiz_bank.openai_client, "generate_structured", fake)
    return seen


QUESTIONS = ["Agrees question?", "Disagrees question?", "Undecided question?", "Broken question?"]


def test_checker_flags_disagreement_without_changing_the_key(monkeypatch, tmp_path):
    _configure(monkeypatch, tmp_path, [_search(), _proposal([_q(text, 0) for text in QUESTIONS])])
    seen = _fake_checker(monkeypatch, {"Agrees": 0, "Disagrees": 1, "Undecided": None,
                                       "Broken": RuntimeError("OpenAI request failed (APITimeoutError)")})
    draft = asyncio.run(quiz_bank.create_draft("antibiotics", question_count=4))
    assert draft["state"] == "AWAITING_REVIEW"
    checks = {q["question"]: q["keyCheck"] for q in draft["questions"]}
    assert checks["Agrees question?"]["status"] == "agrees"
    assert checks["Disagrees question?"] == {"status": "disagrees", "checkerAnswer": 1, "reason": "from the passage"}
    assert checks["Undecided question?"]["status"] == "undecided"
    assert checks["Broken question?"]["status"] == "error"
    # advisory only: keys, state and the generation budget are untouched
    assert all(q["correctIndex"] == 0 for q in draft["questions"])
    assert draft["callsUsed"] == 2
    event = next(e for e in draft["trace"] if e["event"] == "key_check")
    assert sorted(event["detail"]["flagged"]) == sorted(q["id"] for q in draft["questions"][1:])
    # the checker sees the quote and the options, never the proposed answer
    assert all("Antibiotics treat infections caused by bacteria" in p for p in seen)
    assert not any("correctIndex" in p or "Proposed" in p for p in seen)


def test_out_of_range_answer_counts_as_undecided(monkeypatch, tmp_path):
    _configure(monkeypatch, tmp_path, [_search(), _proposal([_q("Agrees question?", 0)])])
    _fake_checker(monkeypatch, {"Agrees": 7})
    draft = asyncio.run(quiz_bank.create_draft("antibiotics", question_count=1))
    assert draft["questions"][0]["keyCheck"]["status"] == "undecided"
    assert draft["questions"][0]["keyCheck"]["checkerAnswer"] is None


def test_published_quiz_never_exposes_the_check(monkeypatch, tmp_path):
    _configure(monkeypatch, tmp_path, [_search(), _proposal([_q("Disagrees question?", 0)])])
    _fake_checker(monkeypatch, {"Disagrees": 1})
    draft = asyncio.run(quiz_bank.create_draft("antibiotics", question_count=1))
    asyncio.run(quiz_bank.mutate_draft(draft["id"], action="publish", expected_revision=draft["revision"]))
    assert "keyCheck" not in str(quiz_bank.get_published(draft["id"]))


def test_check_can_be_turned_off(monkeypatch, tmp_path):
    _configure(monkeypatch, tmp_path, [_search(), _proposal([_q("Agrees question?", 0)])])
    monkeypatch.setattr(quiz_bank.config, "QUIZ_KEY_CHECK", False)
    seen = _fake_checker(monkeypatch, {"Agrees": 0})
    draft = asyncio.run(quiz_bank.create_draft("antibiotics", question_count=1))
    assert seen == [] and "keyCheck" not in draft["questions"][0]
