from __future__ import annotations

import os
from pathlib import Path

PKG = Path(__file__).resolve().parent
ROOT = PKG.parent
FONTS = Path(os.environ.get("MX_FONTS", ROOT / "assets" / "fonts"))
HTML = PKG / "html"
BLENDER = PKG / "blender"


def build_dir(brief_id: str) -> Path:
    d = ROOT / "build" / brief_id
    d.mkdir(parents=True, exist_ok=True)
    return d


def out_video(brief_id: str) -> Path:
    d = ROOT / "videos"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{brief_id}.mp4"
