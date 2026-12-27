"""SQLite store (WAL) for the library, uploads, approvals and cached YouTube stats."""
from __future__ import annotations

import atexit
import json
import sqlite3
import threading
from pathlib import Path

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS videos (
  key TEXT PRIMARY KEY,            -- <channel>/<folder>
  brief_id TEXT NOT NULL,
  channel TEXT NOT NULL,
  folder TEXT NOT NULL,            -- absolute library folder
  created_at TEXT NOT NULL,        -- ISO time of the render (IST)
  source_mtime REAL NOT NULL,
  title TEXT, seconds REAL, voice_provider TEXT, voice TEXT, tts_chars INTEGER DEFAULT 0,
  est_cost_inr REAL DEFAULT 0, silent INTEGER DEFAULT 0, made_for_kids INTEGER DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'local',  -- local | uploading | draft | approved | scheduled | public | unlisted | error | skipped
  youtube_id TEXT, privacy TEXT, publish_at TEXT, note TEXT,
  uploaded_at TEXT, approved_at TEXT, updated_at TEXT
);
CREATE INDEX IF NOT EXISTS videos_channel ON videos(channel);
CREATE TABLE IF NOT EXISTS channel_stats (
  channel TEXT PRIMARY KEY, youtube_channel_id TEXT, title TEXT, fetched_at TEXT,
  subscribers INTEGER, views INTEGER, video_count INTEGER, analytics TEXT, top_videos TEXT, error TEXT
);
CREATE TABLE IF NOT EXISTS video_stats (
  youtube_id TEXT PRIMARY KEY, fetched_at TEXT, views INTEGER, likes INTEGER, comments INTEGER, privacy TEXT
);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT, kind TEXT, key TEXT, message TEXT
);
"""

_lock = threading.RLock()
_conn: sqlite3.Connection | None = None


def conn(path: Path | None = None) -> sqlite3.Connection:
    global _conn
    with _lock:
        if _conn is None or path is not None:
            if _conn is not None:
                _conn.close()
            p = path or config.DB_PATH
            p.parent.mkdir(parents=True, exist_ok=True)
            c = sqlite3.connect(str(p), check_same_thread=False, isolation_level=None)
            c.row_factory = sqlite3.Row
            c.execute("PRAGMA journal_mode=WAL")
            c.execute("PRAGMA synchronous=NORMAL")
            c.executescript(SCHEMA)
            _conn = c
        return _conn


def close() -> None:
    """Close the module-level SQLite connection if open."""
    global _conn
    with _lock:
        if _conn is not None:
            _conn.close()
            _conn = None


atexit.register(close)


def q(sql: str, args: tuple = ()) -> list[dict]:
    with _lock:
        return [dict(r) for r in conn().execute(sql, args).fetchall()]


def x(sql: str, args: tuple = ()) -> None:
    with _lock:
        conn().execute(sql, args)


def event(kind: str, key: str, message: str) -> None:
    from datetime import datetime
    x("INSERT INTO events(at, kind, key, message) VALUES (?,?,?,?)",
      (datetime.now(config.IST).isoformat(timespec="seconds"), kind, key, message[:2000]))


def update_video(key: str, **fields) -> None:
    from datetime import datetime
    fields["updated_at"] = datetime.now(config.IST).isoformat(timespec="seconds")
    cols = ", ".join(f"{k}=?" for k in fields)
    x(f"UPDATE videos SET {cols} WHERE key=?", (*fields.values(), key))


def dumps(v) -> str:
    return json.dumps(v, ensure_ascii=False)
