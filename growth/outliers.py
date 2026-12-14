"""Outlier finder: which videos beat their OWN channel's usual views (lift), for topic research and for our own reviews.

Idea credit: the "outlier / lift" method in github.com/chaitanya7517/yt-agents (ytagents/outliers.py). That repo has no
licence, so this is our own implementation of the idea, not a copy.

Why lift: raw views mostly measure channel size. 80K views on a channel that usually gets 5K (16x) says more about the
topic and packaging than 2M views on a channel that always gets 2M.

    python -m growth outliers --query "neural network explained" --query "AI मराठी"   # search, then check those channels
    python -m growth outliers --handle @someChannel --shorts
    python -m growth lift                                                            # our own videos, from metrics.jsonl

Public data only, through the dashboard's OAuth on the Mac (YouTube Data API: search = 100 units, each channel ~3).
Writes growth/data/outliers.json and growth/data/outliers.md. Study the idea and packaging only: never copy a
competitor's script, lines, characters or pictures.
"""
from __future__ import annotations

import json
import re
import statistics
from datetime import datetime, timezone
from pathlib import Path

from . import ledger

SHORT_MAX_SECONDS = 180   # Shorts can be up to 3 minutes
MIN_AGE_DAYS = 3          # younger videos have not collected views yet: left out of the baseline
MIN_VIDEOS = 4            # fewer than this per format and a median means nothing


def iso_seconds(d: str | None) -> int:
    """'PT1M5S' -> 65"""
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return 0
    dd, h, mi, s = (int(x or 0) for x in m.groups())
    return dd * 86400 + h * 3600 + mi * 60 + s


def label(lift: float) -> str:
    if lift >= 5:
        return "huge"
    if lift >= 2:
        return "strong"
    if lift >= 1.5:
        return "mild"
    return ""


def _when(v) -> datetime:
    p = v["published"]
    if not isinstance(p, datetime):
        p = datetime.fromisoformat(str(p).replace("Z", "+00:00"))
    return p if p.tzinfo else p.replace(tzinfo=timezone.utc)


def score(videos: list[dict], now: datetime | None = None) -> list[dict]:
    """videos of ONE channel: [{id, title, channel, views, seconds, published}].

    Baseline = median views per format (shorts / long), counting only videos at least MIN_AGE_DAYS old.
    Returns those old videos with 'format', 'baseline', 'lift', 'label'. A format with < MIN_VIDEOS old videos is skipped.
    """
    now = now or datetime.now(timezone.utc)
    out = []
    for fmt in ("short", "long"):
        vs = [v for v in videos if (int(v.get("seconds") or 0) <= SHORT_MAX_SECONDS) == (fmt == "short")]
        old = [v for v in vs if (now - _when(v)).days >= MIN_AGE_DAYS]
        if len(old) < MIN_VIDEOS:
            continue
        base = statistics.median(int(v.get("views") or 0) for v in old) or 1
        for v in old:
            lift = int(v.get("views") or 0) / base
            out.append({**v, "format": fmt, "baseline": int(base), "lift": round(lift, 1), "label": label(lift)})
    return out


def top(rows: list[dict], min_lift: float = 2.0, shorts: bool | None = None) -> list[dict]:
    if shorts is not None:
        rows = [r for r in rows if (r["format"] == "short") == shorts]
    return sorted((r for r in rows if r["lift"] >= min_lift), key=lambda r: -r["lift"])


def as_topic_candidates(rows: list[dict], limit: int = 10) -> list[dict]:
    """Stubs for growth/data/topics.json (growth/topics.py format). The strategist fills in topic, fit and competitors."""
    out = []
    for r in rows[:limit]:
        out.append({"topic": f"TODO (idea seen in: {r['title']})", "format": "shorts" if r["format"] == "short" else "longform",
                    "demand_views": int(r["views"]), "marathi_competitors": None, "fit": None, "evergreen": None,
                    "est_cost_inr": None,
                    "notes": f"outlier {r['lift']}x of {r['channel']}'s median {r['baseline']:,}; study the idea, never copy",
                    "sources": [f"https://youtu.be/{r['id']}"]})
    return out


def markdown(rows: list[dict], header: str) -> str:
    md = [header, "", "| lift | label | views | baseline | fmt | channel | title |", "|---:|---|---:|---:|---|---|---|"]
    for r in rows[:40]:
        t = str(r.get("title", "")).replace("|", "/")
        link = f"[{t}](https://youtu.be/{r['id']})" if r.get("id") else t
        md.append(f"| {r['lift']}x | {r['label']} | {int(r['views']):,} | {r['baseline']:,} | {r['format']} | "
                  f"{r.get('channel', '')} | {link} |")
    md += ["", "Read me: the lift is the signal, the reason is a guess. For the top 5 name the hook formula",
           "(docs/HOOKS.md) and the ONE thing they share, then which idea WE can teach better in Marathi this week.",
           "Study only: never copy a script, lines, characters or pictures."]
    return "\n".join(md) + "\n"


# ---------- fetching (Mac only: needs the dashboard OAuth; never runs in tests) ----------

def _channel_videos(yt, cid: str, per: int) -> tuple[dict | None, list[dict]]:
    items = yt.channels().list(part="contentDetails,snippet", id=cid).execute().get("items", [])
    if not items:
        return None, []
    ch = items[0]
    pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    pi = yt.playlistItems().list(part="contentDetails", maxResults=min(per, 50), playlistId=pl).execute().get("items", [])
    ids = [i["contentDetails"]["videoId"] for i in pi]
    vids = []
    if ids:
        for v in yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids)).execute().get("items", []):
            vids.append({"id": v["id"], "title": v["snippet"]["title"], "channel": ch["snippet"]["title"],
                         "views": int(v.get("statistics", {}).get("viewCount", 0)),
                         "seconds": iso_seconds(v["contentDetails"].get("duration")),
                         "published": v["snippet"]["publishedAt"]})
    return ch, vids


def run(channel: str, queries=(), handles=(), shorts: bool | None = None, per: int = 20, min_lift: float = 2.0,
        max_channels: int = 10, region: str = "IN", lang: str = "mr", data_dir: Path | None = None) -> dict:
    from dashboard import youtube as yt_mod  # lazy: google libs + OAuth on the Mac

    yt = yt_mod._yt(channel)
    cids: list[str] = []
    for h in handles:
        h = h if h.startswith("@") else "@" + h
        it = yt.channels().list(part="id", forHandle=h).execute().get("items", [])
        if it:
            cids.append(it[0]["id"])
    for q in queries:
        params = dict(part="snippet", q=q, type="video", order="viewCount", maxResults=25, regionCode=region,
                      relevanceLanguage=lang)
        if shorts:
            params["videoDuration"] = "short"
        for it in yt.search().list(**params).execute().get("items", []):
            c = it["snippet"]["channelId"]
            if c not in cids:
                cids.append(c)
    cids = cids[:max_channels]
    if not cids:
        raise SystemExit("give --query or --handle")
    rows, skipped = [], []
    for cid in cids:
        ch, vids = _channel_videos(yt, cid, per)
        sc = score(vids)
        if not sc:
            skipped.append(ch["snippet"]["title"] if ch else cid)
        rows += sc
    best = top(rows, min_lift, shorts)
    d = Path(data_dir or ledger.DATA)
    d.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).date().isoformat()
    head = (f"# Outliers {stamp}\n\nqueries: {', '.join(queries) or '-'} | handles: {', '.join(handles) or '-'} | "
            f"channels: {len(cids)} | min lift {min_lift}x | skipped (too few videos): {', '.join(skipped) or '-'}")
    (d / "outliers.md").write_text(markdown(best, head), encoding="utf-8")
    (d / "outliers.json").write_text(json.dumps({"as_of": stamp, "rows": best, "topic_stubs": as_topic_candidates(best)},
                                                ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return {"channels": len(cids), "outliers": len(best), "skipped": skipped, "written": str(d / "outliers.md")}


# ---------- our own videos ----------

def own_lift(metrics: dict[str, dict], videos: dict[str, dict] | None = None, now: datetime | None = None) -> list[dict]:
    """Lift of each of OUR videos vs our own median per format, from growth sync metrics (+ registered videos)."""
    videos = videos or {}
    rows = []
    for vid, m in metrics.items():
        reg = videos.get(vid, {})
        fmt = m.get("format") or reg.get("format") or "shorts"
        mins = reg.get("minutes")
        secs = m.get("duration_seconds") or (float(mins) * 60 if mins else (60 if fmt == "shorts" else 600))
        if fmt == "longform":
            secs = max(secs, SHORT_MAX_SECONDS + 1)
        pub = reg.get("published") or m.get("published") or "1970-01-01"
        rows.append({"id": reg.get("youtube_id", ""), "video": vid, "title": vid, "channel": reg.get("channel", ""),
                     "views": int(m.get("views") or 0), "seconds": int(secs), "published": f"{pub}T00:00:00+00:00"})
    return sorted(score(rows, now), key=lambda r: -r["lift"])
