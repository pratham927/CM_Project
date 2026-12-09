# 4.5: the ASHA profile is stored per account, and concept gaps come from the ASHA's own sessions.
from conftest import token_for


def _h(anon, username):
    r = anon.post("/auth/login", json={"username": username, "password": "asha123"})
    return {"Authorization": f"Bearer {r.json()['token']}"}


def test_profile_starts_from_account_and_round_trips(anon):
    h = _h(anon, "asha2")
    first = anon.get("/profile", headers=h).json()
    assert first["saved"] is False and first["name"] == "Rekha M (ASHA)" and first["district"] == "Mandya"
    body = {"name": "Rekha M", "block": "Maddur", "district": "Mandya", "lang": "en"}
    saved = anon.put("/profile", json=body, headers=h).json()
    assert saved["saved"] is True and {k: saved[k] for k in body} == body
    # a fresh sign-in (another device) sees the same details
    assert anon.get("/profile", headers=_h(anon, "asha2")).json()["name"] == "Rekha M"
    assert anon.delete("/profile", headers=h).json() == {"ok": True}
    assert anon.get("/profile", headers=h).json()["saved"] is False


def test_profile_is_asha_only_and_validated(anon):
    assert anon.get("/profile").status_code == 401
    sup = {"Authorization": f"Bearer {token_for(anon, 'supervisor')}"}
    assert anon.get("/profile", headers=sup).status_code == 403
    h = _h(anon, "asha2")
    assert anon.put("/profile", json={"name": "", "lang": "en"}, headers=h).status_code == 422
    assert anon.put("/profile", json={"name": "x", "lang": "fr"}, headers=h).status_code == 422


def test_profiles_are_per_account(anon):
    anon.put("/profile", json={"name": "Only asha2"}, headers=_h(anon, "asha2"))
    assert anon.get("/profile", headers=_h(anon, "asha")).json()["name"] != "Only asha2"


def test_gaps_and_counts_come_from_sessions(client):
    from api.profile import concept_gaps
    before = client.get("/profile").json()
    sid = client.post("/session/start", json={"topic": "antibiotics", "durationMinutes": 10, "lang": "en",
                                              "priorGaps": []}).json()["sessionId"]
    qs = client.post("/session/step", json={"sessionId": sid, "action": "approve"}).json()["questions"]
    from agents.content import repo
    # answer every question wrong
    wrong = [{"questionId": q["id"], "selectedIndex": (repo().quiz_by_id[q["id"]]["correctIndex"] + 1) % len(q["options"])}
             for q in qs]
    client.post("/session/step", json={"sessionId": sid, "action": "answer", "answers": wrong})
    client.post("/session/complete", json={"sessionId": sid})
    after = client.get("/profile").json()
    assert after["stats"]["sessions"] == before["stats"]["sessions"] + 1
    assert after["stats"]["completed"] == before["stats"]["completed"] + 1
    tags = {repo().quiz_by_id[q["id"]]["conceptTag"] for q in qs}
    gaps = {g["conceptTag"]: g for g in after["gaps"]}
    for tag in tags:
        assert gaps[tag]["stillOpen"] is True and gaps[tag]["asked"] >= 1
        assert gaps[tag]["label"]["en"]
    # open gaps are listed first
    assert after["gaps"][0]["stillOpen"] is True
    assert concept_gaps("asha") == after["gaps"]
