"""Near-repeat guard and channel separation across ALL our briefs (spec 007, AC-4..AC-7). Read-only, WARN/BLOCK report.

- Repeats: every pair of briefs is scored with policy.similarity (voiceover 4-grams + scene-template order) and a title
  similarity. Same channel >= 0.80 is a BLOCK (the gate blocks it at publish time anyway; this finds it before the
  render). 0.55-0.80, or near-identical titles, is a WARN. A pair declared as a format variant
  (publish.json `variant_of`) is reported, not flagged.
- Separation: each channel in factory/channels.json may carry a `lane` {"own": [...], "not": [...]} of topic terms.
  A brief whose title/tags hit its own channel's `not` list, or that shares a lane term in its title with a brief of the
  other channel, is a WARN: the two channels must not compete for the same viewer and search phrase.
"""
from __future__ import annotations

import difflib
import json
import re
from pathlib import Path

from .policy import SIMILARITY_BLOCK, _hits, similarity

REPEAT_WARN = 0.55
TITLE_WARN = 0.75
GENERIC = {"ai", "एआय", "computer", "कॉम्प्युटर", "chip"}  # alone, too broad to call two titles "the same topic"


def _title(b: dict) -> str:
    return re.sub(r"#\S+", "", b.get("title", "")).strip().lower()


def title_similarity(a: dict, b: dict) -> float:
    ta, tb = _title(a), _title(b)
    return round(difflib.SequenceMatcher(None, ta, tb).ratio(), 3) if ta and tb else 0.0


def load_briefs(root: Path) -> list[dict]:
    out = []
    for p in sorted((root / "explainers").glob("*/brief.json")):
        try:
            b = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        side = p.parent / "publish.json"
        try:
            b["_variant_of"] = json.loads(side.read_text(encoding="utf-8")).get("variant_of") if side.exists() else None
        except ValueError:
            b["_variant_of"] = None
        b.setdefault("id", p.parent.name)
        out.append(b)
    return out


def _variant(a: dict, b: dict) -> bool:
    ida, idb = a.get("id"), b.get("id")
    return a.get("_variant_of") == idb or b.get("_variant_of") == ida


def repeats(briefs: list[dict], warn_at: float = REPEAT_WARN) -> list[dict]:
    rows = []
    for i, a in enumerate(briefs):
        for b in briefs[i + 1:]:
            s, t = similarity(a, b), title_similarity(a, b)
            if s < warn_at and t < TITLE_WARN:
                continue
            same = a.get("channel") == b.get("channel")
            if _variant(a, b):
                level = "VARIANT"
            elif same and s >= SIMILARITY_BLOCK:
                level = "BLOCK"
            else:
                level = "WARN"
            rows.append({"a": a["id"], "b": b["id"], "similarity": s, "title_similarity": t, "same_channel": same,
                         "level": level})
    return sorted(rows, key=lambda r: (-r["similarity"], -r["title_similarity"]))


def lanes(channels: dict) -> dict[str, dict]:
    return {c["id"]: c.get("lane") or {} for c in channels.get("channels", []) if c.get("lane")}


def _lane_text(b: dict) -> str:
    return " ".join([b.get("title", ""), " ".join(b.get("tags", []))])


def separation(briefs: list[dict], channels: dict, only: set[str] | None = None) -> list[dict]:
    """only: ids to check (e.g. the queue); the rest still count as the other channel's existing topics."""
    ln = lanes(channels)
    out = []
    mine = lambda b: only is None or b["id"] in only
    for b in filter(mine, briefs):
        own = ln.get(b.get("channel"), {})
        hit = _hits(_lane_text(b), own.get("not", []))
        if hit:
            out.append({"video": b["id"], "channel": b.get("channel"), "issue": "off-lane",
                        "terms": hit, "fix": "move it to the other channel's queue or change the angle"})
    every_term = sorted({t for lane in ln.values() for k in ("own", "not") for t in lane.get(k, [])})
    by_ch: dict[str, list[dict]] = {}
    for b in briefs:
        if b.get("channel") in ln:
            by_ch.setdefault(b["channel"], []).append(b)
    chans = sorted(by_ch)
    for i, ca in enumerate(chans):
        for cb in chans[i + 1:]:
            for a in by_ch[ca]:
                ta = set(_hits(_title(a), every_term))
                for b in by_ch[cb]:
                    if not (mine(a) or mine(b)):
                        continue
                    shared = sorted(ta & set(_hits(_title(b), every_term)))
                    specific = [t for t in shared if t.lower() not in GENERIC]
                    sim = similarity(a, b)
                    if specific or sim >= REPEAT_WARN:
                        out.append({"video": a["id"], "other": b["id"], "channels": [ca, cb], "issue": "same topic",
                                    "terms": shared, "similarity": sim,
                                    "fix": "keep the topic on one channel; give the other a different object or angle"})
    return out


def queued_ids(root: Path) -> set[str]:
    """Enabled queue entries in factory/schedule.json: what will still be built and published."""
    p = root / "factory" / "schedule.json"
    if not p.exists():
        return set()
    q = json.loads(p.read_text(encoding="utf-8")).get("queue", [])
    return {Path(e.get("brief", e.get("id", ""))).name for e in q if e.get("enabled", True)}


def report(root: Path, scope: str = "queue") -> dict:
    """scope 'queue': separation only for briefs still to publish (plus new ones); 'all': audit every brief."""
    briefs = load_briefs(root)
    ch_p = root / "factory" / "channels.json"
    channels = json.loads(ch_p.read_text(encoding="utf-8")) if ch_p.exists() else {"channels": []}
    only = queued_ids(root) if scope == "queue" else None
    rep, sep = repeats(briefs), separation(briefs, channels, only)
    status = "BLOCK" if any(r["level"] == "BLOCK" for r in rep) else ("WARN" if rep or sep else "PASS")
    return {"briefs": len(briefs), "scope": scope, "status": status,
            "repeats": [r for r in rep if r["level"] != "VARIANT"],
            "declared_variants": [r for r in rep if r["level"] == "VARIANT"],
            "separation": sep}
