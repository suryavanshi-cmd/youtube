"""YouTube Data + Analytics API: per-channel OAuth, private draft upload, owner-approved publish, stats.

Tokens live in secrets/youtube/<channel>.json (gitignored). Authorize once per channel:
    python -m dashboard auth marathi_sense
"""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import config, db

SCOPES = [
    "https://www.googleapis.com/auth/youtube",              # upload + update privacy of your own videos
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


def token_path(channel: str) -> Path:
    return config.SECRETS_DIR / f"{channel}.json"


def client_secrets_path(channel: str) -> Path:
    per_channel = config.SECRETS_DIR / f"{channel}_client_secrets.json"
    return per_channel if per_channel.exists() else config.CLIENT_SECRETS


def has_token(channel: str) -> bool:
    return token_path(channel).exists()


def _creds(channel: str):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    p = token_path(channel)
    if not p.exists():
        raise RuntimeError(f"No YouTube authorization for '{channel}'. Run: python -m dashboard auth {channel}")
    creds = Credentials.from_authorized_user_file(str(p), SCOPES)
    if not creds.valid and creds.refresh_token:
        creds.refresh(Request())
        p.write_text(creds.to_json(), encoding="utf-8")
    return creds


def authorize(channel: str) -> dict:
    """Opens the browser once; pick the Google account / brand channel that owns this channel."""
    from google_auth_oauthlib.flow import InstalledAppFlow
    secrets_file = client_secrets_path(channel)
    if not secrets_file.exists():
        raise RuntimeError(f"Missing OAuth client file ({secrets_file.name}) for channel '{channel}'.")
    flow = InstalledAppFlow.from_client_secrets_file(str(secrets_file), SCOPES)
    creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
    config.SECRETS_DIR.mkdir(parents=True, exist_ok=True)
    p = token_path(channel)
    p.write_text(creds.to_json(), encoding="utf-8")
    p.chmod(0o600)
    me = _yt(channel).channels().list(part="snippet,statistics", mine=True).execute().get("items", [])
    return {"channel": channel, "youtube_channel": (me[0]["snippet"]["title"] if me else None),
            "youtube_channel_id": (me[0]["id"] if me else None)}


def _yt(channel: str):
    from googleapiclient.discovery import build
    return build("youtube", "v3", credentials=_creds(channel), cache_discovery=False)


def _yta(channel: str):
    from googleapiclient.discovery import build
    return build("youtubeAnalytics", "v2", credentials=_creds(channel), cache_discovery=False)


def upload_private(v: dict, meta: dict) -> str:
    """Upload library/<...>/video.mp4 as a PRIVATE draft. Never public here."""
    from googleapiclient.http import MediaFileUpload
    s = config.settings()
    folder = Path(v["folder"])
    body = {
        "snippet": {"title": (meta.get("title") or v["title"])[:100], "description": (meta.get("description") or "")[:4900],
                    "tags": meta.get("tags", [])[:30], "categoryId": str(meta.get("category") or s["category_id"]),
                    "defaultLanguage": "mr", "defaultAudioLanguage": "mr"},
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": bool(v.get("made_for_kids")),
                   "containsSyntheticMedia": bool(s.get("contains_synthetic_media", True))},
    }
    req = _yt(v["channel"]).videos().insert(part="snippet,status", body=body,
                                            media_body=MediaFileUpload(str(folder / "video.mp4"), chunksize=8 * 1024 * 1024, resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    thumb = folder / "thumbnail.jpg"
    if thumb.exists():
        try:
            _yt(v["channel"]).thumbnails().set(videoId=vid, media_body=str(thumb)).execute()
        except Exception as e:  # custom thumbnails need a verified channel
            db.event("warn", v["key"], f"thumbnail not set: {e}")
    return vid


def set_visibility(v: dict, privacy: str, publish_at: str | None = None) -> dict:
    """Owner approval from the dashboard: public / unlisted now, or scheduled (private + publishAt)."""
    yt = _yt(v["channel"])
    cur = yt.videos().list(part="status", id=v["youtube_id"]).execute().get("items", [])
    if not cur:
        raise RuntimeError("Video not found on YouTube (deleted?)")
    status = cur[0]["status"]
    status.pop("uploadStatus", None); status.pop("failureReason", None); status.pop("rejectionReason", None)
    status.pop("madeForKids", None)
    if publish_at:
        status.update(privacyStatus="private", publishAt=publish_at)
    else:
        status.pop("publishAt", None)
        status["privacyStatus"] = privacy
    res = yt.videos().update(part="status", body={"id": v["youtube_id"], "status": status}).execute()
    return res.get("status", {})


def refresh_channel(channel: str) -> dict:
    yt = _yt(channel)
    now = datetime.now(config.IST).isoformat(timespec="seconds")
    me = yt.channels().list(part="snippet,statistics,contentDetails", mine=True).execute().get("items", [])
    if not me:
        raise RuntimeError("Authorized account has no YouTube channel")
    ch = me[0]
    st = ch.get("statistics", {})
    # Our uploaded videos: stats in batches of 50 (1 unit each call)
    ids = [r["youtube_id"] for r in db.q("SELECT youtube_id FROM videos WHERE channel=? AND youtube_id IS NOT NULL", (channel,))]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    pl = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50).execute()
    ids = list(dict.fromkeys(ids + [i["contentDetails"]["videoId"] for i in pl.get("items", [])]))
    top = []
    for i in range(0, len(ids), 50):
        for it in yt.videos().list(part="statistics,status,snippet", id=",".join(ids[i:i + 50])).execute().get("items", []):
            s2 = it.get("statistics", {})
            row = (it["id"], now, int(s2.get("viewCount", 0)), int(s2.get("likeCount", 0)), int(s2.get("commentCount", 0)),
                   it["status"]["privacyStatus"])
            db.x("INSERT OR REPLACE INTO video_stats VALUES (?,?,?,?,?,?)", row)
            db.x("UPDATE videos SET privacy=?, status=CASE WHEN ? IN ('public','unlisted') THEN ? ELSE status END WHERE youtube_id=?",
                 (row[5], row[5], row[5], it["id"]))
            top.append({"id": it["id"], "title": it["snippet"]["title"], "views": row[2], "likes": row[3],
                        "comments": row[4], "privacy": row[5], "published": it["snippet"].get("publishedAt")})
    top.sort(key=lambda r: r["views"], reverse=True)
    analytics, err = {}, None
    try:
        end = date.today()
        start = end - timedelta(days=28)
        rep = _yta(channel).reports().query(ids="channel==MINE", startDate=start.isoformat(), endDate=end.isoformat(),
                                            metrics="views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost,likes,shares",
                                            dimensions="day", sort="day").execute()
        cols = [h["name"] for h in rep.get("columnHeaders", [])]
        days = [dict(zip(cols, r)) for r in rep.get("rows", [])]
        tot = lambda k: sum(d.get(k, 0) or 0 for d in days)
        analytics = {"range": f"{start} → {end}", "days": days, "views": tot("views"),
                     "watch_hours": round(tot("estimatedMinutesWatched") / 60, 1),
                     "avg_view_seconds": round(sum(d.get("averageViewDuration", 0) for d in days) / max(1, len(days)), 1),
                     "subs_net": tot("subscribersGained") - tot("subscribersLost"), "likes": tot("likes"), "shares": tot("shares")}
    except Exception as e:
        err = f"analytics: {e}"
    db.x("INSERT OR REPLACE INTO channel_stats VALUES (?,?,?,?,?,?,?,?,?,?)",
         (channel, ch["id"], ch["snippet"]["title"], now, int(st.get("subscriberCount", 0)), int(st.get("viewCount", 0)),
          int(st.get("videoCount", 0)), db.dumps(analytics), db.dumps(top[:10]), err))
    return {"channel": channel, "title": ch["snippet"]["title"], "error": err}
