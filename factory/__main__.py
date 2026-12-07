import argparse
import json
import hashlib
import sqlite3
import sys
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "factory" / "channels.json"
DB = ROOT / "logs" / "factory.sqlite3"
PLATFORMS = {"youtube", "instagram"}

def load_config():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    if cfg.get("publishing_enabled") is not False:
        raise ValueError("Publishing is not implemented; keep publishing_enabled false")
    if not isinstance(cfg.get("daily_limit"), int) or cfg["daily_limit"] < 1:
        raise ValueError("daily_limit must be a positive integer")
    ids = [c["id"] for c in cfg["channels"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate channel IDs")
    return cfg

def validate_brief(brief, cfg):
    channels = {c["id"]: c for c in cfg["channels"]}
    if brief.get("channel") not in channels:
        raise ValueError("Unknown channel")
    if brief.get("language") != channels[brief["channel"]]["language"]:
        raise ValueError("Brief language must match channel configuration")
    for k in ("title", "description"):
        if not isinstance(brief.get(k), str) or not brief[k].strip():
            raise ValueError(f"Missing {k}")
    if len(brief["title"]) > 100:
        raise ValueError("Title exceeds YouTube limit")
    if brief.get("rights_confirmed") is not True:
        raise ValueError("Confirm ownership or licenses before rendering")
    if not isinstance(brief.get("made_for_kids"), bool):
        raise ValueError("Explicit audience classification is required")
    if not isinstance(brief.get("synthetic_media_reviewed"), bool) or not brief["synthetic_media_reviewed"]:
        raise ValueError("Review platform synthetic media disclosure requirements")
    if brief.get("kind") not in {"fiction", "factual"}:
        raise ValueError("Specify fiction or factual")
    sources = brief.get("sources", [])
    if not isinstance(sources, list) or any(not isinstance(s, str) or not s.startswith("https://") for s in sources):
        raise ValueError("Sources must be HTTPS URLs")
    if brief["kind"] == "factual" and not sources:
        raise ValueError("Factual briefs require source URLs")
    scenes = brief.get("scenes")
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= 12:
        raise ValueError("Provide 1–12 scenes")
    total = 0
    for scene in scenes:
        for key in ("text", "narration"):
            if not isinstance(scene.get(key), str) or not scene[key].strip():
                raise ValueError(f"Missing scene {key}")
        if len(scene["text"]) > 180 or len(scene["narration"]) > 400:
            raise ValueError("Scene text or narration too long")
        seconds = scene.get("seconds")
        if type(seconds) is not int or not 3 <= seconds <= 20:
            raise ValueError("Scene seconds must be an integer from 3 to 20")
        total += seconds
    if total > 90:
        raise ValueError("Keep preview under 90 seconds")
    return brief

def read_brief(path, cfg):
    return validate_brief(json.loads(Path(path).read_text(encoding="utf-8")), cfg)

def digest(brief):
    normalized = json.dumps(brief, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(normalized.encode()).hexdigest()

def init_db(path=DB):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=30)
    conn.execute("CREATE TABLE IF NOT EXISTS drafts (id TEXT PRIMARY KEY, channel TEXT NOT NULL, platform TEXT NOT NULL, day TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('draft','reviewed')), brief TEXT NOT NULL, UNIQUE(channel,platform,id))")
    return conn

def queue_brief(brief, cfg, day, path=DB):
    """Local draft reservation only, not a distributed publication ledger."""
    channel = next(c for c in cfg["channels"] if c["id"] == brief["channel"])
    platforms = channel["platforms"]
    if set(platforms) - PLATFORMS or len(set(platforms)) != len(platforms):
        raise ValueError("Invalid channel platform configuration")
    ids = [digest(brief) + ":" + p for p in platforms]
    conn = init_db(path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        missing = [(p, i) for p, i in zip(platforms, ids) if not conn.execute("SELECT 1 FROM drafts WHERE id=?", (i,)).fetchone()]
        count = conn.execute("SELECT count(*) FROM drafts WHERE day=?", (day,)).fetchone()[0]
        if count + len(missing) > cfg["daily_limit"]:
            raise ValueError("Local daily draft reservation cap reached")
        for platform, item_id in missing:
            n = conn.execute("SELECT count(*) FROM drafts WHERE day=? AND channel=? AND platform=?", (day, channel["id"], platform)).fetchone()[0]
            if n >= channel["daily_limit"]:
                raise ValueError("Local channel/platform cap reached")
            conn.execute("INSERT INTO drafts VALUES (?,?,?,?,?,?)", (item_id, channel["id"], platform, day, "draft", json.dumps(brief, ensure_ascii=False)))
        conn.commit()
        return len(missing)
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()

def main():
    p = argparse.ArgumentParser(description="Offline draft factory — never publishes")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    for cmd in ("validate", "queue", "render"):
        s = sub.add_parser(cmd)
        s.add_argument("--brief", required=True)
        if cmd == "render":
            s.add_argument("--out", required=True)
            s.add_argument("--font", default=None)
            s.add_argument("--tts", choices=["none", "say", "espeak-ng"], default="none")
            s.add_argument("--voice", default=None)
    a = p.parse_args()
    cfg = load_config()
    if a.cmd == "status":
        print(json.dumps({"mode":"offline_drafts_only", "publishing_enabled":False, "daily_draft_cap":cfg["daily_limit"], "channels":[c["id"] for c in cfg["channels"]]}, indent=2))
        return
    brief = read_brief(a.brief, cfg)
    if a.cmd == "validate":
        print("Brief structure valid; factual accuracy and licenses require human review.")
    elif a.cmd == "queue":
        day = datetime.now(ZoneInfo(cfg["timezone"])).date().isoformat()
        print(f"New local draft reservations: {queue_brief(brief, cfg, day)}. Nothing published.")
    else:
        from .render import render
        print("Local preview:", render(brief, a.out, a.font, a.tts, a.voice))

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, sqlite3.Error) as exc:
        print(f"Factory stopped: {exc}", file=sys.stderr)
        sys.exit(1)
