"""Analytics agent: closes the loop from published videos back to research.

Import: a CSV exported from YouTube Studio (Analytics → Advanced mode → Export)
or any CSV with similar columns. Report: per-channel summary, best/worst videos,
and plain-language suggestions the research agent can use next time.
"""
from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from ..core.base import Agent, AgentResult
from ..core.config import DATA_DIR

COLUMNS = {
    "video_id": ("content", "video id", "video_id", "id"),
    "title": ("video title", "title"),
    "views": ("views",),
    "watch_minutes": ("watch time (minutes)", "watch_minutes"),
    "watch_hours": ("watch time (hours)",),
    "avg_view_pct": ("average percentage viewed (%)", "avg_view_pct", "average percentage viewed"),
    "likes": ("likes",),
    "comments": ("comments added", "comments"),
    "shares": ("shares",),
    "subscribers_gained": ("subscribers gained", "subscribers", "subscribers_gained"),
}


def _num(value, cast=float):
    try:
        return cast(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def import_csv(store, path: Path, channel: str, day: str | None = None) -> int:
    day = day or date.today().isoformat()
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        lookup = {h.strip().lower(): h for h in reader.fieldnames or []}
        col = {k: next((lookup[n] for n in names if n in lookup), None) for k, names in COLUMNS.items()}
        if not col["video_id"] or not col["views"]:
            raise ValueError("CSV needs at least a video id ('Content') and 'Views' column")
        rows = 0
        with store.session() as conn:
            for r in reader:
                vid = (r.get(col["video_id"]) or "").strip()
                if not vid or vid.lower() == "total":
                    continue
                minutes = _num(r.get(col["watch_minutes"])) if col["watch_minutes"] else None
                if minutes is None and col["watch_hours"]:
                    hours = _num(r.get(col["watch_hours"]))
                    minutes = hours * 60 if hours is not None else None
                get = lambda k, cast=float: _num(r.get(col[k]), cast) if col[k] else None
                conn.execute(
                    "INSERT OR REPLACE INTO metrics VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (vid, channel, day, get("views", int), minutes, get("avg_view_pct"), get("likes", int),
                     get("comments", int), get("shares", int), get("subscribers_gained", int),
                     r.get(col["title"]) if col["title"] else None),
                )
                rows += 1
    return rows


def summarize(store, channel: str | None = None) -> dict:
    q = ("SELECT m.* FROM metrics m JOIN (SELECT video_id, max(day) d FROM metrics GROUP BY video_id) x "
         "ON m.video_id=x.video_id AND m.day=x.d")
    args: tuple = ()
    if channel:
        q, args = q + " WHERE m.channel=?", (channel,)
    with store.session() as conn:
        rows = [dict(r) for r in conn.execute(q, args)]
    if not rows:
        return {"videos": 0}
    views = [r["views"] or 0 for r in rows]
    pct = [r["avg_view_pct"] for r in rows if r["avg_view_pct"] is not None]
    by_retention = sorted((r for r in rows if r["avg_view_pct"] is not None), key=lambda r: r["avg_view_pct"], reverse=True)
    engagement = lambda r: ((r["likes"] or 0) + (r["shares"] or 0) * 3 + (r["comments"] or 0) * 2) / max(r["views"] or 0, 1)
    suggestions = []
    avg_pct = sum(pct) / len(pct) if pct else None
    if avg_pct is not None and avg_pct < 60:
        suggestions.append(f"Average viewed is {avg_pct:.0f}%. Shorten scene 1 and put the payoff earlier.")
    if by_retention:
        suggestions.append(f"Best retention: '{by_retention[0]['title']}'. Make more ideas with the same hook style.")
    low = [r for r in rows if (r["views"] or 0) < (sorted(views)[len(views) // 2] or 0) / 3]
    if low:
        suggestions.append(f"{len(low)} video(s) got under a third of the median views. Review their titles and first frames.")
    return {
        "videos": len(rows),
        "total_views": sum(views),
        "median_views": sorted(views)[len(views) // 2],
        "avg_view_pct": round(avg_pct, 1) if avg_pct is not None else None,
        "top_retention": [{"title": r["title"], "avg_view_pct": r["avg_view_pct"], "views": r["views"]} for r in by_retention[:3]],
        "top_engagement": [{"title": r["title"], "rate": round(engagement(r), 4)} for r in sorted(rows, key=engagement, reverse=True)[:3]],
        "suggestions": suggestions,
    }


def write_report(summary: dict, channel: str | None) -> Path:
    out = DATA_DIR / "reports" / f"analytics-{channel or 'all'}-{date.today().isoformat()}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"# Analytics report: {channel or 'all channels'} ({date.today().isoformat()})", ""]
    for k in ("videos", "total_views", "median_views", "avg_view_pct"):
        lines.append(f"- **{k.replace('_', ' ')}**: {summary.get(k)}")
    lines += ["", "## Best retention"] + [f"- {t['title']}: {t['avg_view_pct']}% viewed, {t['views']} views" for t in summary.get("top_retention", [])]
    lines += ["", "## Best engagement"] + [f"- {t['title']}: {t['rate']}" for t in summary.get("top_engagement", [])]
    lines += ["", "## Suggestions for the research agent"] + [f"- {s}" for s in summary.get("suggestions", [])]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


class AnalyticsAgent(Agent):
    name = "analytics"

    def report(self, store, channel: str | None = None) -> AgentResult:
        summary = summarize(store, channel)
        path = write_report(summary, channel) if summary.get("videos") else None
        return AgentResult(True, {"summary": summary, "report": str(path) if path else None})
