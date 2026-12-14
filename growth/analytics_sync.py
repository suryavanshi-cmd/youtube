"""Pull real per-video numbers from the YouTube Analytics API into growth/data/metrics.jsonl (and revenue.jsonl).

Uses the dashboard's per-channel OAuth (secrets/youtube/<channel>.json, never read by agents).
- Scope `yt-analytics.readonly` (already requested by `python -m dashboard auth`): views, watch time, avg view %,
  subscribers, retention curve, thumbnail impressions + CTR where the API returns them.
- Scope `yt-analytics-monetary.readonly` (add after the channel joins YPP): estimatedRevenue per video.
  Without it, revenue stays Rs0 and economics uses the RPM assumption in pricing.json (clearly marked).
Quota: ~1 unit per query; a 20-video channel costs ~45 units per sync (of 10,000/day).
"""
from __future__ import annotations

import re
from datetime import date, timedelta

from . import economics, ledger

BASE_METRICS = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,shares,comments"
REACH_METRICS = "videoThumbnailImpressions,videoThumbnailImpressionsClickRate"


def _iso_seconds(d: str) -> int:
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return 0
    dd, h, mi, s = (int(x or 0) for x in m.groups())
    return dd * 86400 + h * 3600 + mi * 60 + s


def _rows(rep: dict) -> list[dict]:
    cols = [h["name"] for h in rep.get("columnHeaders", [])]
    return [dict(zip(cols, r)) for r in rep.get("rows", [])]


def sync(channel: str, days: int = 90, with_revenue: bool = False, retention: bool = True) -> dict:
    from dashboard import youtube as yt_mod  # lazy: needs google libs + OAuth on the Mac

    yt, yta = yt_mod._yt(channel), yt_mod._yta(channel)
    end = date.today()
    start = end - timedelta(days=days)
    base = dict(ids="channel==MINE", startDate=start.isoformat(), endDate=end.isoformat(), dimensions="video",
                sort="-views", maxResults=200)
    rows = {r["video"]: r for r in _rows(yta.reports().query(metrics=BASE_METRICS, **base).execute())}
    notes = []
    try:
        for r in _rows(yta.reports().query(metrics=REACH_METRICS, **base).execute()):
            rows.setdefault(r["video"], {}).update(r)
    except Exception as e:  # noqa: BLE001 - metric not offered for this channel/API version
        notes.append(f"thumbnail impressions/CTR not available: {str(e)[:120]}")
    if with_revenue:
        try:
            for r in _rows(yta.reports().query(metrics="estimatedRevenue", **base).execute()):
                rows.setdefault(r["video"], {}).update(r)
        except Exception as e:  # noqa: BLE001 - needs yt-analytics-monetary.readonly + YPP
            notes.append(f"revenue not available (needs monetary scope + YPP): {str(e)[:120]}")

    ids = list(rows)
    meta = {}
    for i in range(0, len(ids), 50):
        for it in yt.videos().list(part="snippet,contentDetails", id=",".join(ids[i:i + 50])).execute().get("items", []):
            meta[it["id"]] = it
    period = f"{start.isoformat()}..{end.isoformat()}"
    known = {v.get("youtube_id"): k for k, v in economics.videos().items() if v.get("youtube_id")}
    written = 0
    for yid, r in rows.items():
        m = meta.get(yid, {})
        dur = _iso_seconds(m.get("contentDetails", {}).get("duration", ""))
        fmt = "shorts" if 0 < dur <= 180 else "longform"
        vid = known.get(yid, yid)
        rec = {"video": vid, "youtube_id": yid, "channel": channel, "format": fmt, "period": period,
               "title": m.get("snippet", {}).get("title", ""), "duration_seconds": dur,
               "views": int(r.get("views", 0)), "watch_minutes": float(r.get("estimatedMinutesWatched", 0)),
               "avg_view_seconds": float(r.get("averageViewDuration", 0)),
               "avg_view_pct": float(r.get("averageViewPercentage", 0)),
               "subs_gained": int(r.get("subscribersGained", 0)), "likes": int(r.get("likes", 0)),
               "shares": int(r.get("shares", 0)), "comments": int(r.get("comments", 0))}
        if "videoThumbnailImpressions" in r:
            rec["impressions"] = int(r["videoThumbnailImpressions"])
            rec["ctr_pct"] = round(float(r.get("videoThumbnailImpressionsClickRate", 0)) * 100, 2)
        if retention and rec["views"] >= 100:
            try:
                cur = yta.reports().query(ids="channel==MINE", startDate=start.isoformat(), endDate=end.isoformat(),
                                          metrics="audienceWatchRatio", dimensions="elapsedVideoTimeRatio",
                                          filters=f"video=={yid}").execute()
                rec["retention"] = [[float(x["elapsedVideoTimeRatio"]), float(x["audienceWatchRatio"])] for x in _rows(cur)]
            except Exception as e:  # noqa: BLE001
                notes.append(f"retention for {yid}: {str(e)[:80]}")
        ledger._append("metrics", rec)
        if "estimatedRevenue" in r:
            ledger.add_revenue(vid, channel, "shorts" if fmt == "shorts" else "ads", float(r["estimatedRevenue"]) *
                               ledger.pricing()["usd_to_inr"], views=rec["views"], period=period,
                               source="youtube_analytics", note="estimatedRevenue (USD) x usd_to_inr")
        written += 1
    return {"channel": channel, "videos": written, "period": period, "notes": notes}


def latest_metrics(data_dir=None) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in ledger._read("metrics", data_dir):
        out[r["video"]] = r
    return out


def ypp_inputs(channel: str) -> dict:
    """Subscribers, long-form watch hours (365 d) and Shorts views (90 d) for economics.ypp_progress."""
    from dashboard import youtube as yt_mod

    yt, yta = yt_mod._yt(channel), yt_mod._yta(channel)
    me = yt.channels().list(part="statistics", mine=True).execute()["items"][0]
    end = date.today()
    out = {"subscribers": int(me["statistics"].get("subscriberCount", 0)), "watch_hours_365d": 0.0, "shorts_views_90d": 0,
           "note": ""}
    try:
        for start, key in ((end - timedelta(days=365), "hours"), (end - timedelta(days=90), "shorts")):
            rep = yta.reports().query(ids="channel==MINE", startDate=start.isoformat(), endDate=end.isoformat(),
                                      metrics="views,estimatedMinutesWatched", dimensions="creatorContentType").execute()
            for r in _rows(rep):
                t = r.get("creatorContentType", "")
                if key == "hours" and t in ("videoOnDemand", "VIDEO_ON_DEMAND", "liveStream", "LIVE_STREAM"):
                    out["watch_hours_365d"] += float(r["estimatedMinutesWatched"]) / 60
                if key == "shorts" and t in ("shorts", "SHORTS"):
                    out["shorts_views_90d"] += int(r["views"])
        out["note"] = "approximation: API totals include private/unlisted views that YPP does not count"
    except Exception as e:  # noqa: BLE001
        out["note"] = f"creatorContentType split unavailable: {str(e)[:120]}"
    out["watch_hours_365d"] = round(out["watch_hours_365d"], 1)
    return out
