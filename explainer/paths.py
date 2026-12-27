from __future__ import annotations

import functools
import os
import shutil
import subprocess
from pathlib import Path

PKG = Path(__file__).resolve().parent
ROOT = PKG.parent
FONTS = Path(os.environ.get("MX_FONTS", ROOT / "assets" / "fonts"))
HTML = PKG / "html"
BLENDER = PKG / "blender"


def load_env(root: Path | None = None) -> None:
    """Load local .env without overriding explicit environment variables.

    Uses python-dotenv when installed, with a stdlib KEY=VALUE fallback for minimal CI.
    An unreadable .env (permissions, sandbox) is skipped: keys can still come from the environment.
    """
    env_file = (root or ROOT) / ".env"
    try:
        if not env_file.is_file():
            return
        try:
            from dotenv import load_dotenv
            load_dotenv(env_file, override=False)
            return
        except ImportError:
            pass
        for raw in env_file.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            key = k.strip().removeprefix("export ").strip()
            if key:
                os.environ.setdefault(key, v.strip().strip('"').strip("'"))
    except OSError:
        pass


load_env()


def _has_filter(exe: str, name: str) -> bool:
    try:
        out = subprocess.run([exe, "-hide_banner", "-filters"], capture_output=True, text=True, timeout=5).stdout
        return f" {name} " in out
    except Exception:  # noqa: BLE001
        return False


@functools.lru_cache(maxsize=1)
def ffmpeg_bin() -> str:
    """Resolve ffmpeg, preferring builds with libass (`ass` filter) such as Homebrew ffmpeg-full."""
    if os.environ.get("MX_FFMPEG"):
        return os.environ["MX_FFMPEG"]
    candidates: list[str] = []
    for p in (
        "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg",
        "/usr/local/opt/ffmpeg-full/bin/ffmpeg",
        shutil.which("ffmpeg"),
    ):
        if p and Path(p).is_file() and p not in candidates:
            candidates.append(p)
    for exe in candidates:
        if _has_filter(exe, "ass"):
            return exe
    return candidates[0] if candidates else "ffmpeg"


@functools.lru_cache(maxsize=1)
def ffprobe_bin() -> str:
    """Resolve ffprobe paired with ffmpeg_bin() when available."""
    if os.environ.get("MX_FFPROBE"):
        return os.environ["MX_FFPROBE"]
    ff = Path(ffmpeg_bin())
    sibling = ff.with_name("ffprobe")
    if sibling.is_file():
        return str(sibling)
    return shutil.which("ffprobe") or "ffprobe"


def build_dir(brief_id: str) -> Path:
    d = ROOT / "build" / brief_id
    d.mkdir(parents=True, exist_ok=True)
    return d


def out_video(brief_id: str) -> Path:
    d = ROOT / "videos"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{brief_id}.mp4"
