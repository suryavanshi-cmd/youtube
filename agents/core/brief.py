"""The brief is the contract between the writing agents and the production agents."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .config import channel_by_id

ASSET_LICENSES = {"original", "licensed", "public_domain", "cc_by", "cc0"}


def validate_brief(brief: dict, cfg: dict) -> dict:
    """Structural checks. Factual accuracy and licenses still need a human."""
    if not isinstance(brief, dict):
        raise ValueError("Brief must be a JSON object")
    try:
        channel = channel_by_id(cfg, brief.get("channel"))
    except ValueError:
        raise ValueError("Unknown channel") from None
    if brief.get("language") != channel["language"]:
        raise ValueError("Brief language must match channel configuration")
    for k in ("title", "description"):
        if not isinstance(brief.get(k), str) or not brief[k].strip():
            raise ValueError(f"Missing {k}")
    if len(brief["title"]) > 100:
        raise ValueError("Title exceeds YouTube limit")
    if len(brief["description"]) > 5000:
        raise ValueError("Description exceeds YouTube limit")
    if brief.get("kind") not in {"fiction", "factual"}:
        raise ValueError("Specify fiction or factual")
    sources = brief.get("sources", [])
    if not isinstance(sources, list) or any(not isinstance(s, str) or not s.startswith("https://") for s in sources):
        raise ValueError("Sources must be HTTPS URLs")
    tags = brief.get("tags", [])
    if not isinstance(tags, list) or any(not isinstance(t, str) for t in tags) or sum(len(t) for t in tags) > 450:
        raise ValueError("Tags must be strings totalling under 450 characters")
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
    assets = brief.get("assets", [])
    if not isinstance(assets, list):
        raise ValueError("assets must be a list")
    for a in assets:
        if not isinstance(a, dict) or not a.get("path") or a.get("license") not in ASSET_LICENSES:
            raise ValueError(f"Each asset needs a path and a license in {sorted(ASSET_LICENSES)}")
    return brief


def read_brief(path, cfg: dict) -> dict:
    return validate_brief(json.loads(Path(path).read_text(encoding="utf-8")), cfg)


def digest(brief: dict) -> str:
    normalized = json.dumps(brief, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(normalized.encode()).hexdigest()
