"""Background loop: ingest new renders, upload private drafts, refresh stats. One thread, one upload at a time."""
from __future__ import annotations

import threading
import time
from datetime import datetime

from . import config, db, library, youtube

STATE = {"started": None, "last_scan": None, "last_stats": None, "busy": None, "errors": 0}
_upload_lock = threading.Lock()


def _today_uploads() -> int:
    today = datetime.now(config.IST).date().isoformat()
    return db.q("SELECT COUNT(*) n FROM videos WHERE uploaded_at LIKE ?", (today + "%",))[0]["n"]


def auto_enabled(channel: str) -> bool:
    s = config.settings()
    return bool(s.get("channel_overrides", {}).get(channel, {}).get("auto_draft_upload", s["auto_draft_upload"]))


def upload_draft(key: str) -> str:
    """Upload one library video as a PRIVATE draft. Safe to call from the dashboard button too."""
    import json
    from pathlib import Path
    with _upload_lock:
        v = db.q("SELECT * FROM videos WHERE key=?", (key,))
        if not v:
            raise KeyError(key)
        v = v[0]
        if v["youtube_id"]:
            return v["youtube_id"]
        if v["silent"]:
            raise RuntimeError("Silent preview: never uploaded. Build with a real voice first.")
        if v["channel"] == library.UNASSIGNED:
            raise RuntimeError("No channel in metadata; build it through the pipeline so it has videos/<id>.json")
        meta_p = Path(v["folder"]) / "youtube.json"
        meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
        STATE["busy"] = f"uploading {key}"
        db.update_video(key, status="uploading", note=None)
        try:
            vid = youtube.upload_private(v, meta)
        except Exception as e:
            db.update_video(key, status="error", note=f"upload: {e}"[:500])
            db.event("error", key, f"upload failed: {e}")
            raise
        finally:
            STATE["busy"] = None
        now = datetime.now(config.IST).isoformat(timespec="seconds")
        db.update_video(key, status="draft", youtube_id=vid, privacy="private", uploaded_at=now)
        db.event("upload", key, f"private draft https://studio.youtube.com/video/{vid}/edit")
        return vid


def tick(do_stats: bool = False) -> None:
    STATE["last_scan"] = datetime.now(config.IST).isoformat(timespec="seconds")
    library.scan()
    s = config.settings()
    limit = int(s.get("draft_uploads_per_day", 20))
    today = datetime.now(config.IST).date().isoformat()
    paused = STATE.setdefault("paused_today", {})
    if STATE.get("quota_exhausted_day") != today:
        uploaded_briefs = {
            (r["channel"], r["brief_id"])
            for r in db.q("SELECT DISTINCT channel, brief_id FROM videos WHERE youtube_id IS NOT NULL")
        }
        locals_desc = db.q(
            "SELECT key, brief_id, channel, created_at FROM videos WHERE status='local' AND silent=0 ORDER BY created_at DESC"
        )
        latest_by_brief: list[dict] = []
        seen_briefs: set[tuple[str, str]] = set()
        for v in locals_desc:
            ident = (v["channel"], v["brief_id"])
            if ident in uploaded_briefs:
                db.update_video(v["key"], status="skipped", note="skipped duplicate: already uploaded for channel")
            elif ident in seen_briefs:
                db.update_video(v["key"], status="skipped", note="skipped duplicate: superseded by newer render")
            else:
                seen_briefs.add(ident)
                latest_by_brief.append(v)
        for v in reversed(latest_by_brief):
            if _today_uploads() >= limit:
                break
            ch = v["channel"]
            if paused.get(ch) == today:
                continue
            if auto_enabled(ch) and youtube.has_token(ch):
                try:
                    upload_draft(v["key"])
                except Exception as e:
                    STATE["errors"] += 1
                    msg = str(e)
                    if "uploadLimitExceeded" in msg:
                        paused[ch] = today
                        db.update_video(v["key"], status="local", note="YouTube daily channel upload limit reached; retrying tomorrow IST")
                        db.event("warn", ch, "YouTube channel daily upload limit reached; pausing channel until tomorrow IST")
                    elif "quotaExceeded" in msg:
                        STATE["quota_exhausted_day"] = today
                        db.update_video(v["key"], status="local", note="YouTube API daily quota reached; retrying tomorrow IST")
                        db.event("warn", ch, "YouTube API daily quota reached; pausing all drafts until tomorrow IST")
                        break
    if do_stats:
        STATE["last_stats"] = datetime.now(config.IST).isoformat(timespec="seconds")
        for ch in {r["channel"] for r in db.q("SELECT DISTINCT channel FROM videos")} | {c["id"] for c in config.channels()}:
            if youtube.has_token(ch):
                try:
                    youtube.refresh_channel(ch)
                except Exception as e:
                    db.x("UPDATE channel_stats SET error=? WHERE channel=?", (str(e)[:500], ch))
                    db.event("error", ch, f"stats: {e}")
                growth_sync(ch)


def growth_sync(channel: str) -> None:
    """Once a day per channel: per-video analytics into growth/data/metrics.jsonl (spec 003). Never fatal."""
    today = datetime.now(config.IST).date().isoformat()
    if STATE.setdefault("growth_synced", {}).get(channel) == today:
        return
    try:
        from growth import analytics_sync
        res = analytics_sync.sync(channel)
        STATE["growth_synced"][channel] = today
        db.event("growth", channel, f"growth sync: {res['videos']} videos {'; '.join(res['notes'])[:300]}")
    except Exception as e:
        db.event("error", channel, f"growth sync: {e}"[:500])


def run_forever(stop: threading.Event) -> None:
    STATE["started"] = datetime.now(config.IST).isoformat(timespec="seconds")
    last_stats = 0.0
    while not stop.is_set():
        s = config.settings()
        due = time.time() - last_stats > float(s["stats_hours"]) * 3600
        try:
            tick(do_stats=due)
        except Exception as e:
            STATE["errors"] += 1
            db.event("error", "worker", str(e))
        if due:
            last_stats = time.time()
        stop.wait(max(5, int(s["scan_seconds"])))
