"""Per-video performance review: turns CTR / retention / conversion numbers into named fixes (AC-11).

metrics (any key may be missing):
  {"video": id, "format": "shorts"|"longform", "views": int, "impressions": int, "ctr_pct": float,
   "avg_view_pct": float, "avg_view_seconds": float, "duration_seconds": float, "subs_gained": int,
   "shorts_stayed_pct": float,               # Shorts: "viewed" vs "swiped away"
   "retention": [[elapsed_ratio, audience_watch_ratio], ...]}  # YouTube Analytics audienceWatchRatio curve
"""
from __future__ import annotations

THRESHOLDS = {
    "longform": {"ctr_pct": 4.0, "avg_view_pct": 40.0, "retention_30s": 0.70, "subs_per_1k": 3.0},
    "shorts": {"shorts_stayed_pct": 70.0, "avg_view_pct": 80.0, "subs_per_1k": 1.0},
}
MIN_VIEWS = 100  # below this the numbers are noise; say so instead of diagnosing


def scene_at(brief: dict | None, seconds: float) -> tuple[int, str] | None:
    """1-based scene index and name at `seconds`, from planned scene lengths."""
    if not brief or not brief.get("scenes"):
        return None
    t = 0.0
    for i, s in enumerate(brief["scenes"], 1):
        t += float(s.get("seconds", 0))
        if seconds <= t:
            return i, s.get("name", "")
    last = brief["scenes"][-1]
    return len(brief["scenes"]), last.get("name", "")


def _value_at(curve: list[list[float]], ratio: float) -> float | None:
    pts = sorted((float(a), float(b)) for a, b in curve)
    if not pts:
        return None
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= ratio <= x1:
            return y0 if x1 == x0 else y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
    return pts[-1][1] if ratio > pts[-1][0] else pts[0][1]


def steepest_drop(curve: list[list[float]], skip_ratio: float = 0.0) -> tuple[float, float] | None:
    """(elapsed_ratio, drop) of the biggest fall between consecutive points after `skip_ratio`."""
    pts = sorted((float(a), float(b)) for a, b in curve)
    best = None
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 < skip_ratio:
            continue
        d = y0 - y1
        if d > 0 and (best is None or d > best[1]):
            best = (x1, d)
    return best


def review(m: dict, brief: dict | None = None) -> dict:
    fmt = m.get("format", "shorts")
    th = THRESHOLDS[fmt]
    views = int(m.get("views") or 0)
    out = {"video": m.get("video"), "format": fmt, "views": views, "findings": [], "fixes": [], "ok": []}
    if views < MIN_VIEWS:
        out["findings"].append(f"only {views} views: too few to judge (need {MIN_VIEWS}+)")
        return out

    def bad(metric: str, value, limit, fix: str):
        out["findings"].append(f"{metric} {value} below {limit}")
        out["fixes"].append(fix)

    if fmt == "longform" and m.get("ctr_pct") is not None:
        if m["ctr_pct"] < th["ctr_pct"]:
            bad("CTR %", m["ctr_pct"], th["ctr_pct"],
                "Packaging: new thumbnail (one object, ≤3 Marathi words, face/hand pointing) and a curiosity title; "
                "run YouTube Test & Compare with 3 thumbnails")
        else:
            out["ok"].append(f"CTR {m['ctr_pct']}%")
    if fmt == "shorts" and m.get("shorts_stayed_pct") is not None:
        if m["shorts_stayed_pct"] < th["shorts_stayed_pct"]:
            bad("stayed-to-watch %", m["shorts_stayed_pct"], th["shorts_stayed_pct"],
                "Hook: first frame must show the payoff object and say the surprising number within 1.5 s; no greeting")
        else:
            out["ok"].append(f"stayed {m['shorts_stayed_pct']}%")

    dur = float(m.get("duration_seconds") or 0)
    curve = m.get("retention") or []
    if fmt == "longform" and curve and dur:
        r30 = _value_at(curve, min(1.0, 30.0 / dur))
        if r30 is not None and r30 < th["retention_30s"]:
            bad("retention at 30 s", round(r30, 2), th["retention_30s"],
                "Intro: state the promise and the misconception in the first 15 s; cut logo/recap; show the end result first")
    if m.get("avg_view_pct") is not None:
        if m["avg_view_pct"] < th["avg_view_pct"]:
            fix = "Pacing: shorten the slowest scene, add a re-hook (question or open loop) every 30-45 s"
            drop = steepest_drop(curve, skip_ratio=min(1.0, 30.0 / dur) if dur else 0.1) if curve else None
            if drop and dur:
                where = scene_at(brief, drop[0] * dur)
                if where:
                    fix = (f"Pacing: biggest drop at {drop[0] * dur:.0f} s (scene {where[0]} '{where[1]}', −{drop[1]:.0%}); "
                           "tighten or re-visualise that scene and add a re-hook just before it")
            bad("avg view %", m["avg_view_pct"], th["avg_view_pct"], fix)
        else:
            out["ok"].append(f"avg view {m['avg_view_pct']}%")
    if m.get("subs_gained") is not None:
        per1k = round(m["subs_gained"] / views * 1000, 2)
        if per1k < th["subs_per_1k"]:
            bad("subs per 1k views", per1k, th["subs_per_1k"],
                "Conversion: end on the next part's cliffhanger + 'subscribe for part N+1'; pin a comment linking the playlist")
        else:
            out["ok"].append(f"{per1k} subs per 1k views")
    return out
