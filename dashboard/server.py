"""Always-on dashboard server (stdlib ThreadingHTTPServer, no extra deps).

Binds 127.0.0.1 by default. Set DASHBOARD_PASSWORD in .env to require a login (mandatory if HOST is not localhost).
"""
from __future__ import annotations

import base64
import hmac
import json
import mimetypes
import os
import shutil
import threading
import time
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import config, costs, db, worker, youtube

STATIC = config.PKG / "static"
STARTED = time.time()


def state() -> dict:
    vids = db.q("""SELECT v.*, s.views, s.likes, s.comments FROM videos v
                   LEFT JOIN video_stats s ON s.youtube_id = v.youtube_id ORDER BY v.created_at DESC""")
    chans = {c["id"]: {"id": c["id"], "name": c.get("name", c["id"]), "language": c.get("language"),
                       "enabled": c.get("enabled", False), "daily_limit": c.get("daily_limit")} for c in config.channels()}
    for v in vids:
        chans.setdefault(v["channel"], {"id": v["channel"], "name": config.channel_name(v["channel"])})
    for cid, c in chans.items():
        mine = [v for v in vids if v["channel"] == cid]
        c.update(generated=len(mine), silent=sum(v["silent"] for v in mine),
                 drafts=sum(v["status"] == "draft" for v in mine),
                 approved=sum(v["status"] in ("approved", "scheduled") for v in mine),
                 public=sum(v["status"] == "public" for v in mine), unlisted=sum(v["status"] == "unlisted" for v in mine),
                 cost_inr=round(sum(v["est_cost_inr"] or 0 for v in mine), 2), authorized=youtube.has_token(cid),
                 has_client_secrets=youtube.client_secrets_path(cid).exists(),
                 auto_draft=worker.auto_enabled(cid))
        st = db.q("SELECT * FROM channel_stats WHERE channel=?", (cid,))
        if st:
            s = st[0]
            c["youtube"] = {k: s[k] for k in ("youtube_channel_id", "title", "fetched_at", "subscribers", "views", "video_count", "error")}
            c["youtube"]["analytics"] = json.loads(s["analytics"] or "{}")
            c["youtube"]["top_videos"] = json.loads(s["top_videos"] or "[]")
    du = shutil.disk_usage(str(config.ROOT))
    lib_bytes = sum(p.stat().st_size for p in config.LIBRARY.rglob("*") if p.is_file()) if config.LIBRARY.exists() else 0
    return {
        "now": datetime.now(config.IST).isoformat(timespec="seconds"),
        "totals": {"generated": len(vids), "silent": sum(v["silent"] for v in vids),
                   "drafts": sum(v["status"] == "draft" for v in vids),
                   "waiting_approval": sum(v["status"] == "draft" for v in vids),
                   "public": sum(v["status"] == "public" for v in vids),
                   "scheduled": sum(v["status"] == "scheduled" for v in vids),
                   "errors": sum(v["status"] == "error" for v in vids),
                   "uploads_today": worker._today_uploads()},
        "channels": list(chans.values()), "videos": vids, "costs": costs.summary(),
        "events": db.q("SELECT * FROM events ORDER BY id DESC LIMIT 60"),
        "settings": config.settings(),
        "system": {"uptime_hours": round((time.time() - STARTED) / 3600, 2), "worker": worker.STATE,
                   "library": str(config.LIBRARY), "library_gb": round(lib_bytes / 1e9, 2),
                   "disk_free_gb": round(du.free / 1e9, 1), "disk_total_gb": round(du.total / 1e9, 1),
                   "client_secrets": config.CLIENT_SECRETS.exists()},
    }


def policy_gate(v: dict) -> dict:
    """growth.policy gate for a library video before it may go public / unlisted / scheduled (spec 003 AC-15)."""
    from growth import policy
    folder = Path(v["folder"])
    brief_dir = folder if (folder / "brief.json").exists() else config.EXPLAINERS / v["brief_id"]
    since = (datetime.now(config.IST) - timedelta(hours=24)).isoformat(timespec="seconds")
    recent_public = db.q("SELECT count(*) n FROM videos WHERE channel=? AND status IN ('public','scheduled','unlisted') "
                         "AND approved_at >= ?", (v["channel"], since))[0]["n"]
    return policy.gate_brief_dir(brief_dir, root=config.ROOT, public_last_24h=recent_public,
                                 synthetic_declared=bool(config.settings().get("contains_synthetic_media", True))).to_dict()


def approve(key: str, mode: str, publish_at: str | None) -> dict:
    v = db.q("SELECT * FROM videos WHERE key=?", (key,))
    if not v:
        raise KeyError(key)
    v = v[0]
    if not v["youtube_id"]:
        raise RuntimeError("Upload the private draft first.")
    gate = policy_gate(v)
    if gate["status"] == "BLOCK":
        db.event("policy", key, "policy gate BLOCK: " + "; ".join(gate["block"]))
        raise RuntimeError("Policy gate BLOCK (spec 003): " + "; ".join(gate["block"]))
    now = datetime.now(config.IST).isoformat(timespec="seconds")
    db.update_video(key, status="approved", approved_at=now)
    db.event("approve", key, f"owner approved: {mode} {publish_at or ''}")
    try:
        if mode == "schedule":
            if not publish_at:
                raise ValueError("publish_at required")
            at = datetime.fromisoformat(publish_at)
            if at.tzinfo is None:
                at = at.replace(tzinfo=config.IST)
            iso = at.astimezone(__import__("datetime").timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            st = youtube.set_visibility(v, "private", iso)
            db.update_video(key, status="scheduled", publish_at=iso, privacy=st.get("privacyStatus"))
        elif mode in ("public", "unlisted"):
            st = youtube.set_visibility(v, mode)
            got = st.get("privacyStatus")
            db.update_video(key, status=got if got in ("public", "unlisted") else "approved", privacy=got,
                            note=None if got == mode else "YouTube kept it private: unverified API projects can't publish via API. Publish in Studio.")
        else:
            raise ValueError("mode must be public, unlisted or schedule")
    except Exception as e:
        db.update_video(key, note=f"approve: {e}"[:500])
        db.event("error", key, f"publish via API failed: {e}")
        raise
    return db.q("SELECT * FROM videos WHERE key=?", (key,))[0]


class Handler(BaseHTTPRequestHandler):
    server_version = "StudioDashboard/1"

    def log_message(self, fmt, *args):  # quiet access log
        pass

    # ---------------------------------------------------------------- auth
    def _authorized(self) -> bool:
        pw = os.environ.get("DASHBOARD_PASSWORD", "")
        if not pw:
            return True
        h = self.headers.get("Authorization", "")
        if h.startswith("Basic "):
            try:
                user, _, given = base64.b64decode(h[6:]).decode().partition(":")
                return hmac.compare_digest(given, pw)
            except Exception:
                return False
        return False

    def _deny(self):
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="Studio dashboard"')
        self.end_headers()

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # ---------------------------------------------------------------- GET
    def do_GET(self):
        if not self._authorized():
            return self._deny()
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            return self._file(STATIC / "index.html")
        if u.path == "/api/state":
            return self._json(state())
        if u.path == "/healthz":
            return self._json({"ok": True})
        if u.path == "/media":
            qs = parse_qs(u.query)
            key, name = qs.get("key", [""])[0], qs.get("f", [""])[0]
            v = db.q("SELECT folder FROM videos WHERE key=?", (key,))
            if not v:
                return self._json({"error": "unknown"}, 404)
            base = Path(v[0]["folder"]).resolve()
            p = (base / name).resolve()
            if base not in p.parents or not p.is_file():
                return self._json({"error": "not found"}, 404)
            return self._file(p)
        self._json({"error": "not found"}, 404)

    def _file(self, p: Path):
        size = p.stat().st_size
        ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        rng = self.headers.get("Range")
        start, end = 0, size - 1
        if rng and rng.startswith("bytes="):
            a, _, b = rng[6:].partition("-")
            start = int(a) if a else max(0, size - int(b))
            end = int(b) if a and b else size - 1
            end = min(end, size - 1)
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype + ("; charset=utf-8" if ctype.startswith("text/") else ""))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Cache-Control", "no-cache" if p.suffix == ".html" else "max-age=3600")
        self.end_headers()
        with open(p, "rb") as f:
            f.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = f.read(min(1 << 20, left))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    return
                left -= len(chunk)

    # ---------------------------------------------------------------- POST
    def do_POST(self):
        if not self._authorized():
            return self._deny()
        if self.headers.get("X-Studio") != "1":  # blocks cross-site form posts
            return self._json({"error": "missing X-Studio header"}, 403)
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}") if n else {}
        path = urlparse(self.path).path
        try:
            if path == "/api/scan":
                threading.Thread(target=worker.tick, daemon=True).start()
                return self._json({"ok": True})
            if path == "/api/sync":
                threading.Thread(target=worker.tick, kwargs={"do_stats": True}, daemon=True).start()
                return self._json({"ok": True})
            if path == "/api/upload":
                return self._json({"youtube_id": worker.upload_draft(body["key"])})
            if path == "/api/approve":
                v = db.q("SELECT title FROM videos WHERE key=?", (body.get("key"),))
                if not v or body.get("confirm") != "APPROVE":
                    return self._json({"error": "type APPROVE to confirm"}, 400)
                return self._json(approve(body["key"], body.get("mode", "public"), body.get("publish_at")))
            if path == "/api/reject":
                db.update_video(body["key"], status="local" if not body.get("keep_draft") else "draft", note=body.get("note", "rejected"))
                db.event("reject", body["key"], body.get("note", ""))
                return self._json({"ok": True})
            if path == "/api/settings":
                s = config.settings()
                for k in ("auto_draft_upload", "scan_seconds", "stats_hours", "draft_uploads_per_day", "contains_synthetic_media"):
                    if k in body:
                        s[k] = body[k]
                if "channel" in body and "channel_auto_draft" in body:
                    s.setdefault("channel_overrides", {}).setdefault(body["channel"], {})["auto_draft_upload"] = bool(body["channel_auto_draft"])
                config.save_settings(s)
                return self._json(s)
        except Exception as e:
            return self._json({"error": str(e)}, 400)
        self._json({"error": "not found"}, 404)


def serve(host: str = "127.0.0.1", port: int = 8790, run_worker: bool = True) -> None:
    config.load_env()
    if host not in ("127.0.0.1", "localhost", "::1") and not os.environ.get("DASHBOARD_PASSWORD"):
        raise SystemExit("Refusing to listen on the network without DASHBOARD_PASSWORD in .env")
    db.conn()
    stop = threading.Event()
    if run_worker:
        threading.Thread(target=worker.run_forever, args=(stop,), daemon=True, name="worker").start()
    httpd = ThreadingHTTPServer((host, port), Handler)
    httpd.daemon_threads = True
    print(f"Studio dashboard on http://{host}:{port}  (library: {config.LIBRARY})", flush=True)
    try:
        httpd.serve_forever(poll_interval=1.0)
    finally:
        stop.set()
