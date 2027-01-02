"""Shorts -> long lesson funnel and series linking (spec 007, AC-8..AC-10). WARN only.

One view should lead to the next:
- A series part (id `<series>-NN-...` for a series listed in SERIES, or publish.json `series`) ends by teasing the next part in the last scene's
  voiceover, names its series in the description, and declares its playlist (publish.json `playlist`; default for
  शून्य ते AI is "शून्य ते AI — सगळे भाग").
- A standalone Short (or a series Short once its lesson exists) points to its full lesson: description says where the full video is (a youtu.be link, or the
  {{LONG_URL}} placeholder the publisher fills), and publish.json `long_video` names the lesson's brief id.
- A long lesson ends with a next step (next part or a related lesson) in its last scene.

`map_all` lists the whole funnel: series parts in order with gaps, Shorts with no lesson to send viewers to.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .pacing import is_short

SERIES = {"zero-to-ai": {"name": "शून्य ते AI", "playlist": "शून्य ते AI — सगळे भाग"},
          "zero-to-ai-lessons": {"name": "शून्य ते AI", "playlist": "शून्य ते AI — पूर्ण धडे"}}
NEXT_TEASE = ("पुढच्या भागात", "पुढचा भाग", "पुढील भागात", "पुढच्या video", "पुढच्या व्हिडिओ", "next part", "next video",
              "भाग २", "part 2")
FULL_POINTER = ("youtu.be/", "youtube.com/watch", "{{LONG_URL}}", "पूर्ण व्हिडिओ", "पूर्ण video", "पूर्ण भाग", "full video")
PART = re.compile(r"^(?P<series>.+?)-(?P<lesson>l)?(?P<n>\d{2})-")


def series_of(brief: dict, side: dict | None = None) -> tuple[str | None, int | None]:
    side = side or {}
    if side.get("series"):
        return side["series"], side.get("part")
    m = PART.match(brief.get("id", ""))
    name = m.group("series") + ("-lessons" if m.group("lesson") else "") if m else None
    return (name, int(m.group("n"))) if name in SERIES else (None, None)


def _last_vo(brief: dict) -> str:
    scenes = brief.get("scenes") or []
    return " ".join((scenes[-1].get("voiceover") or "", scenes[-1].get("spoken_voiceover") or "")) if scenes else ""


def check(brief: dict, side: dict | None = None) -> dict:
    side = side or {}
    warns, ok = [], []
    desc = brief.get("description", "")
    series, part = series_of(brief, side)
    last = _last_vo(brief).lower()
    teases = any(t.lower() in last for t in NEXT_TEASE)
    short = is_short(brief) and not side.get("format") == "longform"
    if series:
        info = SERIES.get(series, {})
        if not (teases or side.get("final_part")):
            warns.append("series part: the last scene does not tease the next part ('पुढच्या भागात ...')")
        else:
            ok.append("teases the next part")
        name = info.get("name")
        if name and name not in desc:
            warns.append(f"description does not name the series '{name}'")
        playlist = side.get("playlist") or info.get("playlist")
        if not side.get("playlist"):
            warns.append(f"publish.json has no `playlist`; add \"{playlist or '<series playlist>'}\" so the next part "
                         "autoplays from the series playlist")
        else:
            ok.append(f"playlist: {playlist}")
    if short and series and not side.get("long_video"):
        ok.append("series Short: the next part is its funnel; add publish.json `long_video` once a full lesson exists")
    elif short:
        if not any(p.lower() in desc.lower() for p in FULL_POINTER):
            warns.append("Short: the description does not point to the full lesson (youtu.be link or {{LONG_URL}})")
        if not side.get("long_video") and not side.get("variant_of"):
            warns.append("Short: publish.json has no `long_video` (the lesson this Short sends viewers to)")
        else:
            ok.append(f"funnels to {side.get('long_video') or side.get('variant_of')}")
    elif not series and not teases:
        warns.append("long video: the last scene gives no next step (next part or a related lesson)")
    return {"video": brief.get("id"), "series": series, "part": part, "short": short,
            "status": "WARN" if warns else "PASS", "warn": warns, "pass": ok}


def _side(d: Path) -> dict:
    p = d / "publish.json"
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except ValueError:
        return {}


def check_dir(brief_dir: str | Path) -> dict:
    d = Path(brief_dir)
    return check(json.loads((d / "brief.json").read_text(encoding="utf-8")), _side(d))


def map_all(root: Path) -> dict:
    series: dict[str, list] = {}
    orphans, warns = [], 0
    for p in sorted((root / "explainers").glob("*/brief.json")):
        try:
            b = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        r = check(b, _side(p.parent))
        warns += bool(r["warn"])
        if r["series"]:
            series.setdefault(r["series"], []).append({"part": r["part"], "video": r["video"], "ok": not r["warn"]})
        if r["short"] and any("full lesson" in w or "long_video" in w for w in r["warn"]):
            orphans.append(r["video"])
    gaps = {}
    for s, parts in series.items():
        parts.sort(key=lambda x: (x["part"] or 0, x["video"]))
        nums = sorted({x["part"] for x in parts if x["part"]})
        missing = [n for n in range(nums[0], nums[-1] + 1) if n not in nums] if nums else []
        if missing:
            gaps[s] = missing
    return {"series": series, "missing_parts": gaps, "shorts_without_lesson": orphans, "briefs_with_warnings": warns}
