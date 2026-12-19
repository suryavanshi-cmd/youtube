"""Hook + retention pacing check (spec 007, AC-1..AC-3). WARN only; the policy gate owns blocking.

Rules (docs/STRATEGY.md, docs/HOOKS.md, research/Long form teaching channel system):
- The hook (sentence 1 of scene 1) is fully spoken by 3 s, and scene 1 has on-screen text from frame 1.
- A new beat (a new scene, or a new question asked in the voiceover) arrives at least every 40 s; 25-40 s is the target
  rhythm for long lessons (re-hooks). Gaps over 40 s are where viewers leave.
- A Short (format.max_seconds <= 65 or #Shorts) stays within the 3-minute Shorts limit.

Durations come from build/<id>/timing.json when its scene count matches the brief (real voice length, lead included);
otherwise they are estimated from the voiceover length, so a brief can be checked before any TTS is paid for.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HOOK_MAX_S = 3.0
BEAT_MAX_GAP_S = 40.0
BEAT_TARGET_S = (25.0, 40.0)
SHORTS_MAX_S = 180.0  # YouTube Shorts limit since Oct 2024; Fakt 60 Seconds aims for 60
CHARS_PER_S = 13.0   # Chirp 3 HD Marathi at default rate, measured on zero-to-ai parts (estimate)
LEAD_S = 0.15        # same lead the TTS step adds (explainer/tts.py)
SENTENCE_END = re.compile(r"(?<=[?!.।])\s+|—\s*")


def _vo(scene: dict) -> str:
    return (scene.get("spoken_voiceover") or scene.get("voiceover") or "").strip()


def _sentences(text: str) -> list[str]:
    return [s for s in (p.strip() for p in SENTENCE_END.split(text)) if s]


def _screen_text(scene: dict) -> str:
    """ost, or the words a template draws itself (archive lines, image labels, titles)."""
    p = scene.get("params") or {}
    bits = [scene.get("ost") or ""] + [str(p.get(k) or "") for k in ("title", "label", "headline", "text", "note", "sub")]
    bits += [str(x) for x in (p.get("lines") or []) if isinstance(x, str)]
    return " ".join(b for b in bits if b.strip()).strip()


def est_seconds(text: str) -> float:
    return len(text) / CHARS_PER_S


def is_short(brief: dict) -> bool:
    fmt = brief.get("format") or {}
    return (fmt.get("max_seconds") or 999) <= 65 or "#shorts" in (brief.get("title", "") + brief.get("description", "")).lower()


def scene_spans(brief: dict, timing: dict | None = None) -> tuple[list[tuple[float, float]], str]:
    """[(start, seconds)] per scene and where the numbers came from: 'timing' or 'estimate'."""
    scenes = brief.get("scenes") or []
    if timing and len(timing.get("scenes", [])) == len(scenes):
        return [(float(s["start"]), float(s["seconds"])) for s in timing["scenes"]], "timing"
    out, t = [], 0.0
    for s in scenes:
        d = max(float(s.get("seconds") or 0), LEAD_S + est_seconds(_vo(s)) + 0.4)
        out.append((round(t, 2), round(d, 2)))
        t += d
    return out, "estimate"


def hook_end(brief: dict, timing: dict | None = None) -> float | None:
    """Seconds until sentence 1 of scene 1 is fully spoken."""
    scenes = brief.get("scenes") or []
    if not scenes:
        return None
    first = _sentences(_vo(scenes[0]))
    if not first:
        return None
    words = ((timing or {}).get("scenes") or [{}])[0].get("words") if timing else None
    if words:
        n = len(first[0].split())
        if len(words) >= n:
            return round(float(words[n - 1]["end"]), 2)
    return round(LEAD_S + est_seconds(first[0]), 2)


def beats(brief: dict, timing: dict | None = None) -> list[dict]:
    """Every scene start, plus every question sentence inside a scene (estimated position)."""
    spans, _ = scene_spans(brief, timing)
    out = []
    for s, (start, dur) in zip(brief.get("scenes") or [], spans):
        out.append({"t": start, "kind": "scene", "what": s.get("name") or s.get("ost") or ""})
        text, pos = _vo(s), 0.0
        sents = _sentences(text)
        for i, sent in enumerate(sents):
            if i and sent.rstrip().endswith("?"):
                at = start + LEAD_S + pos / max(len(text), 1) * max(dur - LEAD_S, 0.1)
                out.append({"t": round(at, 2), "kind": "question", "what": sent[:60]})
            pos += len(sent) + 1
    return sorted(out, key=lambda b: b["t"])


def check(brief: dict, timing: dict | None = None) -> dict:
    warns, ok = [], []
    spans, source = scene_spans(brief, timing)
    total = round(sum(d for _, d in spans), 1)
    scenes = brief.get("scenes") or []
    h = hook_end(brief, timing)
    if h is None:
        warns.append("scene 1 has no voiceover: the hook must be spoken in the first 3 s")
    elif h > HOOK_MAX_S:
        warns.append(f"hook sentence ends at {h:.1f} s (> {HOOK_MAX_S:.0f} s); cut it to one short sentence")
    else:
        ok.append(f"hook spoken by {h:.1f} s")
    if scenes and not _screen_text(scenes[0]):
        warns.append("scene 1 has no on-screen text (ost); the first frame must show the promise")
    bs = beats(brief, timing)
    points = [b["t"] for b in bs] + [total]
    gaps = []
    for b, nxt in zip(bs, points[1:]):
        gap = round(nxt - b["t"], 1)
        if gap > BEAT_MAX_GAP_S:
            gaps.append({"at": b["t"], "gap": gap, "after": b["what"]})
    for g in gaps:
        warns.append(f"no new scene or question for {g['gap']:.0f} s after {g['at']:.0f} s ('{g['after']}'); "
                     "add a re-hook: a new question, picture or stakes")
    if not gaps and bs:
        ok.append(f"longest beat gap ≤ {BEAT_MAX_GAP_S:.0f} s")
    if is_short(brief) and total > SHORTS_MAX_S:
        warns.append(f"Short runs {total:.0f} s (> {SHORTS_MAX_S:.0f} s)")
    questions = sum(1 for b in bs if b["kind"] == "question")
    return {"video": brief.get("id"), "status": "WARN" if warns else "PASS", "source": source, "seconds": total,
            "hook_ends_at": h, "beats": len(bs), "questions": questions, "long_gaps": gaps, "warn": warns, "pass": ok}


def check_dir(brief_dir: str | Path, root: Path | None = None) -> dict:
    d = Path(brief_dir)
    brief = json.loads((d / "brief.json").read_text(encoding="utf-8"))
    root = root or d.parent.parent
    tp = root / "build" / str(brief.get("id", d.name)) / "timing.json"
    timing = json.loads(tp.read_text(encoding="utf-8")) if tp.exists() else None
    return check(brief, timing)
