"""Consistency keeper (spec 007, AC-11..AC-13): did each channel publish on its weekly rhythm, and is there enough in the
queue to keep it up? Read-only.

Targets: factory/channels.json `cadence` per channel, else factory/schedule.json `cadence` (Marathi Sense: 1 lesson +
3 Shorts a week, ADR 0009). Published videos come from the growth ledger (`python -m growth register ... --published`,
which the uploader/runner records) — nothing is guessed: an unregistered upload counts as missing until registered.
Weeks are IST weeks, Monday to Sunday. Judge results only after 8 consistent weeks (coordinator advice, 2026-12-15).
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

from . import economics

DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
WEEKS = 8


def targets(root: Path) -> dict[str, dict]:
    sched_p, ch_p = root / "factory" / "schedule.json", root / "factory" / "channels.json"
    default = json.loads(sched_p.read_text(encoding="utf-8")).get("cadence", {}) if sched_p.exists() else {}
    out = {}
    for c in (json.loads(ch_p.read_text(encoding="utf-8")).get("channels", []) if ch_p.exists() else []):
        cad = c.get("cadence") or (default if c["id"] == "marathi_sense" else None)
        if cad:
            out[c["id"]] = {"longform": int(cad.get("longform_per_week", 0)), "shorts": int(cad.get("shorts_per_week", 0)),
                            "longform_days": cad.get("longform_days", []), "shorts_days": cad.get("shorts_days", [])}
    return out


def week_start(d: date) -> date:
    return d - timedelta(days=d.weekday())


def weekly(videos: dict[str, dict], channel: str, target: dict, today: date, weeks: int = WEEKS) -> dict:
    """videos: economics.videos() rows. Returns per-week counts, hit/miss and the current streak of hit weeks."""
    this = week_start(today)
    firsts = []
    for v in videos.values():
        if v.get("channel") == channel and v.get("published"):
            try:
                firsts.append(date.fromisoformat(str(v["published"])[:10]))
            except ValueError:
                pass
    start = week_start(min(firsts)) if firsts else None
    rows = []
    for k in range(weeks - 1, -1, -1):
        ws = this - timedelta(weeks=k)
        got = {"longform": 0, "shorts": 0}
        for v in videos.values():
            if v.get("channel") != channel or not v.get("published"):
                continue
            try:
                pd = date.fromisoformat(str(v["published"])[:10])
            except ValueError:
                continue
            if ws <= pd < ws + timedelta(days=7):
                got["longform" if v.get("format") == "longform" else "shorts"] += 1
        current = k == 0
        hit = got["longform"] >= target["longform"] and got["shorts"] >= target["shorts"]
        rows.append({"week": ws.isoformat(), **got, "hit": hit, "in_progress": current,
                     "before_start": start is None or ws < start})
    streak = 0
    for r in reversed(rows):
        if r["in_progress"] and not r["hit"]:
            continue
        if not r["hit"] or r["before_start"]:
            break
        streak += 1
    done = [r for r in rows if not r["in_progress"] and not r["before_start"]]
    return {"channel": channel, "target": {"longform": target["longform"], "shorts": target["shorts"]},
            "weeks": rows, "streak_weeks": streak, "missed_weeks": sum(not r["hit"] for r in done),
            "judge_after_weeks": max(0, WEEKS - streak)}


def due_this_week(target: dict, row: dict, today: date) -> list[str]:
    """Slots still to fill this week: [(day, format)] from today on, minus what is already published."""
    out, left = [], {"longform": target["longform"] - row["longform"], "shorts": target["shorts"] - row["shorts"]}
    for i in range(today.weekday(), 7):
        day = DAYS[i]
        for fmt, days in (("longform", target.get("longform_days", [])), ("shorts", target.get("shorts_days", []))):
            if day in days and left[fmt] > 0:
                out.append(f"{day} {fmt}")
                left[fmt] -= 1
    return out


def buffer(root: Path, channel: str, videos: dict[str, dict]) -> int:
    """Enabled queue entries for the channel that are not yet registered as published."""
    p = root / "factory" / "schedule.json"
    if not p.exists():
        return 0
    q = json.loads(p.read_text(encoding="utf-8")).get("queue", [])
    return sum(1 for e in q if e.get("enabled", True) and e.get("channel") == channel
               and not (videos.get(e.get("id")) or {}).get("published"))


def report(root: Path, today: date | None = None, data_dir: Path | None = None) -> dict:
    today = today or date.today()
    vids = economics.videos(data_dir)
    out = []
    for ch, t in targets(root).items():
        w = weekly(vids, ch, t, today)
        per_week = t["longform"] + t["shorts"]
        buf = buffer(root, ch, vids)
        w["due_this_week"] = due_this_week(t, w["weeks"][-1], today)
        w["queue_buffer"] = buf
        w["buffer_weeks"] = round(buf / per_week, 1) if per_week else None
        warn = []
        if per_week and buf < per_week * 2:
            warn.append(f"queue holds {buf} videos (< 2 weeks at {per_week}/week): write the next briefs now")
        if w["missed_weeks"]:
            warn.append(f"missed the target in {w['missed_weeks']} of the last {WEEKS - 1} finished weeks since the "
                        "first registered upload")
        if not any(v.get("channel") == ch and v.get("published") for v in vids.values()):
            warn.append("no published videos registered for this channel: run `python -m growth register` after uploads")
        w["warn"] = warn
        out.append(w)
    return {"as_of": today.isoformat(), "channels": out}
