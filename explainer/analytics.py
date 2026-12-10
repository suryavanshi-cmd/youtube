"""Closed-loop analytics importer, retention reporter, and strategy bandit recommender.

Reads YouTube Studio / Instagram Insights CSV exports into `logs/studio.sqlite3`
and feeds win/loss counts into `workers.colab_tpu_worker.select_hook_archetype`
so winning retention patterns steer the next research round.
"""
from __future__ import annotations

import csv
import json
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from .paths import ROOT

DEFAULT_DB = ROOT / "logs" / "studio.sqlite3"

SCHEMA = """
CREATE TABLE IF NOT EXISTS metrics (
  video_id TEXT NOT NULL,
  channel TEXT NOT NULL,
  day TEXT NOT NULL,
  strategy TEXT,
  views INTEGER,
  watch_minutes REAL,
  avg_view_pct REAL,
  likes INTEGER,
  comments INTEGER,
  shares INTEGER,
  saves INTEGER,
  subscribers_gained INTEGER,
  title TEXT,
  PRIMARY KEY (video_id, day)
);
"""

COLUMNS = {
    "video_id": ("content", "video id", "video_id", "id", "media id"),
    "title": ("video title", "title", "caption"),
    "strategy": ("strategy", "archetype"),
    "views": ("views", "plays", "reach"),
    "watch_minutes": ("watch time (minutes)", "watch_minutes"),
    "watch_hours": ("watch time (hours)",),
    "avg_view_pct": ("average percentage viewed (%)", "avg_view_pct", "average percentage viewed"),
    "likes": ("likes",),
    "comments": ("comments added", "comments"),
    "shares": ("shares", "sends"),
    "saves": ("saves",),
    "subscribers_gained": ("subscribers gained", "subscribers", "subscribers_gained"),
}


def _num(value, cast=float):
    try:
        return cast(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


@contextmanager
def _conn(db_path: Path = DEFAULT_DB):
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            conn.executescript(SCHEMA)
            yield conn
    finally:
        conn.close()


def _brief_strategy_index() -> dict[str, str]:
    """Map normalized title -> strategy from local explainers/*/brief.json."""
    mapping: dict[str, str] = {}
    exp_dir = ROOT / "explainers"
    if not exp_dir.is_dir():
        return mapping
    for bp in exp_dir.glob("*/brief.json"):
        try:
            b = json.loads(bp.read_text(encoding="utf-8"))
            st = b.get("strategy") or ""
            if st and b.get("title"):
                mapping[b["title"].strip().lower()] = st
        except Exception:  # noqa: BLE001
            continue
    return mapping


def import_csv(csv_path: Path, channel: str, day: str | None = None, db_path: Path = DEFAULT_DB) -> int:
    day = day or date.today().isoformat()
    titles_to_strat = _brief_strategy_index()
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        lookup = {h.strip().lower(): h for h in (reader.fieldnames or [])}
        col = {k: next((lookup[n] for n in names if n in lookup), None) for k, names in COLUMNS.items()}
        if not col["video_id"] or not col["views"]:
            raise ValueError("CSV needs at least a video id ('Content'/'id') and 'Views'/'Plays' column")
        rows = 0
        with _conn(db_path) as conn:
            for r in reader:
                vid = (r.get(col["video_id"]) or "").strip()
                if not vid or vid.lower() == "total":
                    continue
                minutes = _num(r.get(col["watch_minutes"])) if col["watch_minutes"] else None
                if minutes is None and col["watch_hours"]:
                    hours = _num(r.get(col["watch_hours"]))
                    minutes = hours * 60 if hours is not None else None
                get = lambda k, cast=float: _num(r.get(col[k]), cast) if col[k] else None  # noqa: E731
                title = r.get(col["title"]).strip() if col["title"] and r.get(col["title"]) else None
                strat = (r.get(col["strategy"]) or "").strip() if col["strategy"] else ""
                if not strat and title:
                    strat = titles_to_strat.get(title.lower(), "")
                conn.execute(
                    "INSERT OR REPLACE INTO metrics VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (vid, channel, day, strat or None, get("views", int), minutes, get("avg_view_pct"),
                     get("likes", int), get("comments", int), get("shares", int), get("saves", int),
                     get("subscribers_gained", int), title),
                )
                rows += 1
    return rows


def summarize(channel: str | None = None, db_path: Path = DEFAULT_DB, seed: int | None = None) -> dict:
    q = ("SELECT m.* FROM metrics m JOIN (SELECT video_id, max(day) d FROM metrics GROUP BY video_id) x "
         "ON m.video_id=x.video_id AND m.day=x.d")
    args: tuple = ()
    if channel:
        q, args = q + " WHERE m.channel=?", (channel,)
    with _conn(db_path) as conn:
        rows = [dict(r) for r in conn.execute(q, args)]
    if not rows:
        return {"videos": 0, "suggestions": ["Import YouTube Studio or IG Insights CSV first."]}

    views = [r["views"] or 0 for r in rows]
    pct = [r["avg_view_pct"] for r in rows if r["avg_view_pct"] is not None]
    avg_pct = sum(pct) / len(pct) if pct else None
    median_views = sorted(views)[len(views) // 2]

    def engagement(r: dict) -> float:
        return ((r["likes"] or 0) + (r["comments"] or 0) * 2 + (r["shares"] or 0) * 3 + (r["saves"] or 0) * 3) / max(r["views"] or 0, 1)

    by_retention = sorted((r for r in rows if r["avg_view_pct"] is not None), key=lambda r: r["avg_view_pct"], reverse=True)
    strategy_stats: dict[str, list[int]] = {}
    for r in rows:
        st = r.get("strategy") or "default"
        wins, losses = strategy_stats.setdefault(st, [0, 0])
        is_win = (r["avg_view_pct"] is not None and r["avg_view_pct"] >= 85.0) or ((r["views"] or 0) >= max(1, median_views))
        if is_win:
            strategy_stats[st][0] += 1
        else:
            strategy_stats[st][1] += 1

    recommended_strategy = None
    if strategy_stats:
        from workers.colab_tpu_worker import select_hook_archetype
        recommended_strategy = select_hook_archetype({k: (v[0], v[1]) for k, v in strategy_stats.items()}, seed=seed)

    suggestions: list[str] = []
    if avg_pct is not None and avg_pct < 75:
        suggestions.append(f"Average viewed is {avg_pct:.1f}%. Tighten scene 1 hook <= 3.5s and add open loops every 20s.")
    if by_retention:
        suggestions.append(f"Top retention: '{by_retention[0]['title']}' ({by_retention[0]['avg_view_pct']}%). Expand into a 10-min 16:9 deep dive.")
    if recommended_strategy:
        suggestions.append(f"Bandit next-strategy pick: '{recommended_strategy}' (stats={strategy_stats}).")

    return {
        "videos": len(rows),
        "total_views": sum(views),
        "median_views": median_views,
        "avg_view_pct": round(avg_pct, 1) if avg_pct is not None else None,
        "strategy_stats": {k: {"wins": v[0], "losses": v[1]} for k, v in strategy_stats.items()},
        "recommended_strategy": recommended_strategy,
        "top_retention": [{"title": r["title"], "avg_view_pct": r["avg_view_pct"], "views": r["views"]} for r in by_retention[:3]],
        "top_engagement": [{"title": r["title"], "rate": round(engagement(r), 4)} for r in sorted(rows, key=engagement, reverse=True)[:3]],
        "suggestions": suggestions,
    }
