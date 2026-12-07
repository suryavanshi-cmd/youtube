"""Paths and channel configuration."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "channels.json"
DATA_DIR = ROOT / "logs"
DB_PATH = DATA_DIR / "studio.sqlite3"
WORK_DIR = ROOT / "videos" / "jobs"
PLATFORMS = {"youtube", "instagram"}


def load_config(path: Path = CONFIG_PATH) -> dict:
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(cfg.get("publishing_enabled"), bool):
        raise ValueError("publishing_enabled must be true or false")
    if not isinstance(cfg.get("daily_limit"), int) or cfg["daily_limit"] < 1:
        raise ValueError("daily_limit must be a positive integer")
    ids = [c["id"] for c in cfg["channels"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate channel IDs")
    for c in cfg["channels"]:
        platforms = c.get("platforms", [])
        if set(platforms) - PLATFORMS or len(set(platforms)) != len(platforms):
            raise ValueError(f"Invalid platforms for channel {c['id']}")
        if not isinstance(c.get("daily_limit"), int) or c["daily_limit"] < 1:
            raise ValueError(f"daily_limit must be a positive integer for {c['id']}")
    return cfg


def channel_by_id(cfg: dict, channel_id: str) -> dict:
    for c in cfg["channels"]:
        if c["id"] == channel_id:
            return c
    raise ValueError(f"Unknown channel: {channel_id}")
