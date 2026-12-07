"""Resumable job state machine backed by SQLite.

Every job is one brief. Agents move it forward one state at a time and every
move is written to the `events` table, so a crash can resume where it stopped.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from .config import DB_PATH

STATES = [
    "brief_ready",     # brief exists and is structurally valid
    "compliant",       # compliance agent passed rights/disclosure/source gates
    "narrated",        # narrator produced audio (or chose silent)
    "rendered",        # renderer produced the 1080x1920 MP4
    "qc_passed",       # automated QC passed, preview stills written
    "approved",        # a person reviewed and approved it
    "scheduled",       # scheduler reserved publishing slots
    "published",       # publisher got an accepted upload id for every platform
]
BLOCKED = ["blocked_compliance", "qc_failed", "rejected", "publish_failed"]

ALLOWED = {
    "brief_ready": {"compliant", "blocked_compliance"},
    "blocked_compliance": {"brief_ready"},
    "compliant": {"narrated"},
    "narrated": {"rendered"},
    "rendered": {"qc_passed", "qc_failed"},
    "qc_failed": {"brief_ready"},
    "qc_passed": {"approved", "rejected"},
    "rejected": {"brief_ready"},
    "approved": {"scheduled"},
    "scheduled": {"published", "publish_failed"},
    "publish_failed": {"scheduled"},
    "published": set(),
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
  id TEXT PRIMARY KEY,
  channel TEXT NOT NULL,
  title TEXT NOT NULL,
  state TEXT NOT NULL,
  brief TEXT NOT NULL,
  artifacts TEXT NOT NULL DEFAULT '{}',
  error TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  job_id TEXT NOT NULL,
  ts TEXT NOT NULL,
  agent TEXT NOT NULL,
  from_state TEXT,
  to_state TEXT NOT NULL,
  note TEXT
);
CREATE TABLE IF NOT EXISTS slots (
  id TEXT PRIMARY KEY,
  job_id TEXT NOT NULL,
  channel TEXT NOT NULL,
  platform TEXT NOT NULL,
  day TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS metrics (
  video_id TEXT NOT NULL,
  channel TEXT NOT NULL,
  day TEXT NOT NULL,
  views INTEGER, watch_minutes REAL, avg_view_pct REAL,
  likes INTEGER, comments INTEGER, shares INTEGER, subscribers_gained INTEGER,
  title TEXT,
  PRIMARY KEY (video_id, day)
);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self, path: Path = DB_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.session() as conn:
            conn.executescript(SCHEMA)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=30)
        conn.row_factory = sqlite3.Row
        return conn

    @contextmanager
    def session(self):
        """Connection that commits on success, rolls back on error, and always closes."""
        conn = self.connect()
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    # jobs ---------------------------------------------------------------
    def create_job(self, job_id: str, brief: dict) -> tuple[dict, bool]:
        """Create a job for a brief; returns (job, created). Same brief = same job."""
        with self.session() as conn:
            row = conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
            if row:
                return self._row(row), False
            ts = now()
            conn.execute(
                "INSERT INTO jobs (id, channel, title, state, brief, created_at, updated_at) VALUES (?,?,?,?,?,?,?)",
                (job_id, brief["channel"], brief["title"], "brief_ready", json.dumps(brief, ensure_ascii=False), ts, ts),
            )
            conn.execute(
                "INSERT INTO events (job_id, ts, agent, from_state, to_state, note) VALUES (?,?,?,?,?,?)",
                (job_id, ts, "orchestrator", None, "brief_ready", "job created"),
            )
        return self.get(job_id), True

    def get(self, job_id: str) -> dict:
        with self.session() as conn:
            rows = conn.execute("SELECT * FROM jobs WHERE id LIKE ?", (job_id + "%",)).fetchall()
        if not rows:
            raise ValueError(f"No job {job_id}")
        if len(rows) > 1:
            raise ValueError(f"Job id prefix {job_id} is ambiguous")
        return self._row(rows[0])

    def list(self, state: str | None = None) -> list[dict]:
        q, args = "SELECT * FROM jobs", ()
        if state:
            q, args = q + " WHERE state=?", (state,)
        with self.session() as conn:
            return [self._row(r) for r in conn.execute(q + " ORDER BY updated_at DESC", args)]

    def transition(self, job_id: str, to_state: str, agent: str, note: str = "", artifacts: dict | None = None, error: str | None = None) -> dict:
        with self.session() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("SELECT state, artifacts FROM jobs WHERE id=?", (job_id,)).fetchone()
            if not row:
                raise ValueError(f"No job {job_id}")
            if to_state not in ALLOWED[row["state"]]:
                raise ValueError(f"Cannot move job from {row['state']} to {to_state}")
            merged = json.loads(row["artifacts"])
            merged.update(artifacts or {})
            ts = now()
            conn.execute(
                "UPDATE jobs SET state=?, artifacts=?, error=?, updated_at=? WHERE id=?",
                (to_state, json.dumps(merged, ensure_ascii=False), error, ts, job_id),
            )
            conn.execute(
                "INSERT INTO events (job_id, ts, agent, from_state, to_state, note) VALUES (?,?,?,?,?,?)",
                (job_id, ts, agent, row["state"], to_state, note or error),
            )
        return self.get(job_id)

    def add_artifacts(self, job_id: str, artifacts: dict) -> None:
        with self.session() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("SELECT artifacts FROM jobs WHERE id=?", (job_id,)).fetchone()
            merged = json.loads(row["artifacts"])
            merged.update(artifacts)
            conn.execute("UPDATE jobs SET artifacts=?, updated_at=? WHERE id=?", (json.dumps(merged, ensure_ascii=False), now(), job_id))

    def events(self, job_id: str) -> list[dict]:
        with self.session() as conn:
            return [dict(r) for r in conn.execute("SELECT * FROM events WHERE job_id=? ORDER BY id", (job_id,))]

    @staticmethod
    def _row(row: sqlite3.Row) -> dict:
        d = dict(row)
        d["brief"] = json.loads(d["brief"])
        d["artifacts"] = json.loads(d["artifacts"])
        return d
