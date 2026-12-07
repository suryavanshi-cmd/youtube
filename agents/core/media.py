"""Small FFmpeg/ffprobe helpers shared by narrator, renderer and qc."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path


def require(*binaries: str) -> None:
    for b in binaries:
        if not shutil.which(b):
            raise ValueError(f"Install {b} before running this agent")


def require_filter(name: str) -> None:
    """Fail early with a fix when ffmpeg was built without a filter (Homebrew's default ffmpeg lacks drawtext)."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    if not re.search(rf"\s{re.escape(name)}\s", out):
        raise ValueError(f"This ffmpeg has no '{name}' filter. On macOS run `brew install ffmpeg-full` and put "
                         f"/opt/homebrew/opt/ffmpeg-full/bin first on PATH; on Linux install a full ffmpeg build.")


def run(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True)


def probe(path: Path) -> dict:
    out = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)]).stdout
    return json.loads(out)


def duration(path: Path) -> float:
    value = probe(path).get("format", {}).get("duration")
    if value is None:
        raise ValueError(f"{path} has no readable audio/video (is it empty?)")
    return float(value)


def loudness(path: Path) -> dict:
    """Integrated loudness (LUFS) and true peak (dBTP) via the ebur128 filter."""
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", "-i", str(path), "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    summary = proc.stderr[proc.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", summary)
    tp = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary)
    as_float = lambda m: float("-inf") if not m or m.group(1) == "-inf" else float(m.group(1))
    return {"integrated_lufs": as_float(i), "true_peak_dbtp": as_float(tp)}


def faststart(path: Path) -> bool:
    """True when the moov atom comes before mdat (web-friendly MP4)."""
    with open(path, "rb") as f:
        while True:
            header = f.read(8)
            if len(header) < 8:
                return False
            size = int.from_bytes(header[:4], "big")
            kind = header[4:8]
            if kind == b"moov":
                return True
            if kind == b"mdat":
                return False
            if size == 1:
                size = int.from_bytes(f.read(8), "big")
                f.seek(size - 16, 1)
            elif size < 8:
                return False
            else:
                f.seek(size - 8, 1)
