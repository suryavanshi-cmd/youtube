"""Paths, settings and .env loading for the dashboard. Stdlib only."""
from __future__ import annotations

import json
import os
from datetime import timedelta, timezone
from pathlib import Path

ROOT = Path(os.environ.get("MX_ROOT", Path(__file__).resolve().parent.parent))
PKG = Path(__file__).resolve().parent
VIDEOS = ROOT / "videos"
BUILD = ROOT / "build"
EXPLAINERS = ROOT / "explainers"
LIBRARY = Path(os.environ.get("MX_LIBRARY", ROOT / "library"))
DB_PATH = LIBRARY / "library.sqlite3"
SECRETS_DIR = Path(os.environ.get("MX_SECRETS", ROOT / "secrets" / "youtube"))
CLIENT_SECRETS = ROOT / "client_secrets.json"
CHANNELS_JSON = ROOT / "factory" / "channels.json"
PRICING_JSON = PKG / "pricing.json"
SETTINGS_JSON = LIBRARY / "settings.json"
LOG_FILE = ROOT / "logs" / "dashboard.log"
IST = timezone(timedelta(hours=5, minutes=30), "IST")

DEFAULT_SETTINGS = {
    "auto_draft_upload": True,      # new non-silent videos go to YouTube as PRIVATE drafts
    "scan_seconds": 30,             # how often videos/ is checked for new renders
    "stats_hours": 6,               # how often channel/video stats are refreshed (quota friendly)
    "category_id": "27",            # Education
    "contains_synthetic_media": True,
    "channel_overrides": {},        # {"marathi_sense": {"auto_draft_upload": false}}
}


def load_env(path: Path | None = None) -> None:
    """Minimal .env reader: KEY=VALUE lines; never overrides variables already set."""
    p = path or ROOT / ".env"
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip().removeprefix("export ").strip(), v.strip().strip('"').strip("'"))


def settings() -> dict:
    s = dict(DEFAULT_SETTINGS)
    if SETTINGS_JSON.exists():
        try:
            s.update(json.loads(SETTINGS_JSON.read_text(encoding="utf-8")))
        except ValueError:
            pass
    return s


def save_settings(s: dict) -> None:
    LIBRARY.mkdir(parents=True, exist_ok=True)
    SETTINGS_JSON.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")


def channels() -> list[dict]:
    if not CHANNELS_JSON.exists():
        return []
    return json.loads(CHANNELS_JSON.read_text(encoding="utf-8")).get("channels", [])


def channel_name(cid: str) -> str:
    for c in channels():
        if c.get("id") == cid:
            return c.get("name", cid)
    return cid


def pricing() -> dict:
    return json.loads(PRICING_JSON.read_text(encoding="utf-8"))
