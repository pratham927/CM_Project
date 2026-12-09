"""The signed-in ASHA worker's profile: display details plus what their sessions show about household gaps.

The details (name, block, district, preferred language) used to live only in the browser. They are stored
here so they follow the account across devices. Counts and concept gaps are never typed in: they are
computed from the ASHA's own session records each time.
"""

from collections import defaultdict
from typing import Any, Dict, List, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import func, select

import auth
import db
from agents.content import repo
from agents.models import now_iso

router = APIRouter(prefix="/profile", tags=["profile"])


class ProfileIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    block: str = Field(default="", max_length=60)
    district: str = Field(default="", max_length=60)
    lang: Literal["kn", "en", "hi"] = "kn"


def concept_gaps(username: str) -> List[Dict[str, Any]]:
    """Per concept, across this ASHA's sessions: questions asked and answered correctly, and whether the most
    recent completed session that tested it still listed it as a gap."""
    sessions = sorted(db.list_sessions(limit=1000, asha=username), key=lambda s: s.createdAt)
    stats: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"asked": 0, "correct": 0, "lastSeen": None, "open": False})
    for s in sessions:
        tested = set()
        for a in s.answers:
            row = stats[a.conceptTag]
            row["asked"] += 1
            row["correct"] += int(a.correct)
            row["lastSeen"] = a.at
            tested.add(a.conceptTag)
        if s.summary is not None:
            remaining = {g.conceptTag for g in s.summary.remainingGaps}
            for tag in tested:
                stats[tag]["open"] = tag in remaining
    labels = repo().gap_labels
    out = []
    for tag, row in stats.items():
        accuracy = round(100 * row["correct"] / row["asked"]) if row["asked"] else None
        out.append({"conceptTag": tag, "label": labels.get(tag, {"kn": tag, "en": tag}), "asked": row["asked"],
                    "correct": row["correct"], "accuracyPercent": accuracy, "stillOpen": row["open"],
                    "lastSeen": row["lastSeen"]})
    # open gaps first, then weakest
    return sorted(out, key=lambda g: (not g["stillOpen"], g["accuracyPercent"] if g["accuracyPercent"] is not None else 101))


def _stats(username: str) -> Dict[str, int]:
    sessions = db.list_sessions(limit=1000, asha=username)
    with db.session_factory()() as s:
        visits = s.scalar(select(func.count()).select_from(db.VisitRow).where(db.VisitRow.asha_username == username))
    return {"sessions": len(sessions), "completed": sum(1 for x in sessions if x.state == "COMPLETED"),
            "visits": int(visits or 0)}


def _view(user: auth.User, row: "db.ProfileRow | None") -> Dict[str, Any]:
    # with no saved profile yet, start from the account details
    details = ({"name": row.name, "block": row.block, "district": row.district, "lang": row.lang,
                "createdAt": row.created_at, "updatedAt": row.updated_at, "saved": True} if row else
               {"name": user.name, "block": user.block, "district": user.district, "lang": "kn",
                "createdAt": None, "updatedAt": None, "saved": False})
    return {"username": user.username, **details, "stats": _stats(user.username),
            "gaps": concept_gaps(user.username)}


@router.get("")
def get_profile(user: auth.User = Depends(auth.require_asha)):
    with db.session_factory()() as s:
        return _view(user, s.get(db.ProfileRow, user.username))


@router.put("")
def put_profile(body: ProfileIn, user: auth.User = Depends(auth.require_asha)):
    now = now_iso()
    with db.session_factory()() as s, s.begin():
        row = s.get(db.ProfileRow, user.username)
        if row is None:
            row = db.ProfileRow(username=user.username, created_at=now)
            s.add(row)
        row.name, row.block, row.district = body.name.strip(), body.block.strip(), body.district.strip()
        row.lang, row.updated_at = body.lang, now
    with db.session_factory()() as s:
        return _view(user, s.get(db.ProfileRow, user.username))


@router.delete("")
def delete_profile(user: auth.User = Depends(auth.require_asha)):
    # clears only the editable details; sessions and visits are records and stay
    with db.session_factory()() as s, s.begin():
        row = s.get(db.ProfileRow, user.username)
        if row is not None:
            s.delete(row)
    return {"ok": True}
