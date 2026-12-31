#!/usr/bin/env python3
"""YouTube Reference Frame Researcher — extracts real HD frames, palettes & layout metrics.

Used by Department 21 (`studio/agents/21-reference-frame-researcher/SKILL.md`) to study
exact YouTube reference videos before designing templates or animation choreography.

Capabilities:
  - Fetches real oEmbed title & author metadata (never guesses from web search).
  - Resolves seekable 720p H.264 stream via `uvx yt-dlp --js-runtimes node` (or `yt-dlp`).
  - Extracts 3x3 contact sheets + HD hero frames around any `?t=` timestamp.
  - Measures dominant k-means RGB/Hex palette, negative-space dark/light ratio, and contrast.

Usage:
  python studio/scripts/youtube_frame_researcher.py \
    "https://www.youtube.com/watch?v=w073xC1JBos&t=1198s" \
    --out build/ref_research
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import numpy as np
from PIL import Image


def parse_youtube_url(url: str) -> tuple[str, int]:
    """Extract (video_id, start_seconds) from a YouTube URL."""
    u = urlparse(url)
    qs = parse_qs(u.query)
    vid = qs.get("v", [""])[0]
    if not vid and "youtu.be" in u.netloc:
        vid = u.path.strip("/").split("/")[0]
    if not vid:
        m = re.search(r"([A-Za-z0-9_-]{11})", url)
        vid = m.group(1) if m else ""
    t_raw = qs.get("t", ["12"])[0].rstrip("s")
    try:
        start = max(0, int(float(t_raw)))
    except ValueError:
        start = 12
    return vid, start


def fetch_oembed(vid: str) -> dict[str, Any]:
    url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json"
    with urllib.request.urlopen(url, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def analyze_image_palette(img_path: Path, k: int = 6) -> dict[str, Any]:
    """Measure dominant hex palette, dark-canvas negative-space ratio, and luminance stats."""
    im = Image.open(img_path).convert("RGB")
    im_small = im.resize((240, max(1, int(240 * im.height / im.width))), Image.Resampling.BILINEAR)
    arr = np.asarray(im_small, dtype=np.float32).reshape(-1, 3)
    luma = (0.2126 * arr[:, 0] + 0.7152 * arr[:, 1] + 0.0722 * arr[:, 2]) / 255.0
    dark_ratio = float(np.mean(luma < 0.14))
    light_ratio = float(np.mean(luma > 0.82))

    # Deterministic mini k-means in pure numpy (no OpenCV dependency required)
    rng = np.random.default_rng(7)
    idx = rng.choice(len(arr), size=min(4000, len(arr)), replace=False)
    pts = arr[idx]
    centers = pts[rng.choice(len(pts), size=min(k, len(pts)), replace=False)].copy()
    for _ in range(12):
        dists = np.sum((pts[:, None, :] - centers[None, :, :]) ** 2, axis=2)
        labels = np.argmin(dists, axis=1)
        for ci in range(len(centers)):
            mask = labels == ci
            if np.any(mask):
                centers[ci] = pts[mask].mean(axis=0)
    dists = np.sum((pts[:, None, :] - centers[None, :, :]) ** 2, axis=2)
    labels = np.argmin(dists, axis=1)
    counts = np.bincount(labels, minlength=len(centers)).astype(float)
    shares = counts / max(1.0, counts.sum())
    order = np.argsort(-shares)
    palette = [
        {
            "hex": "#%02X%02X%02X" % tuple(int(np.clip(round(v), 0, 255)) for v in centers[i]),
            "share": round(float(shares[i]), 3),
        }
        for i in order
    ]
    return {
        "file": str(img_path),
        "mean_luma": round(float(luma.mean()), 3),
        "contrast_std": round(float(luma.std()), 3),
        "dark_negative_space_ratio": round(dark_ratio, 3),
        "light_negative_space_ratio": round(light_ratio, 3),
        "palette": palette,
    }


def _yt_dlp_cmd() -> list[str]:
    if shutil.which("yt-dlp"):
        return ["yt-dlp", "--js-runtimes", "node"]
    if shutil.which("uvx"):
        return ["uvx", "yt-dlp", "--js-runtimes", "node"]
    raise RuntimeError("Neither yt-dlp nor uvx found on PATH")


def extract_reference(url: str, out_dir: Path, *, span_seconds: int = 24) -> dict[str, Any]:
    vid, start = parse_youtube_url(url)
    if not vid:
        raise ValueError(f"Could not parse YouTube video ID from: {url}")
    out_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    meta = fetch_oembed(vid)
    stream_cmd = _yt_dlp_cmd() + ["--no-warnings", "-g", "-f", "136/135/bestvideo[height<=720][ext=mp4]", f"https://www.youtube.com/watch?v={vid}"]
    stream_url = subprocess.check_output(stream_cmd, text=True).strip().splitlines()[0]

    sheet = frames_dir / f"{vid}_t{start}_sheet.jpg"
    hero = frames_dir / f"{vid}_t{start}_hero.jpg"
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-ss", str(max(0, start - 4)), "-i", stream_url, "-t", str(span_seconds),
        "-vf", "fps=0.38,scale=560:-1,tile=3x3:padding=6:margin=6:color=black",
        "-frames:v", "1", str(sheet),
    ], check=True)
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-ss", str(start), "-i", stream_url, "-frames:v", "1", "-q:v", "2", str(hero),
    ], check=True)

    metrics = analyze_image_palette(hero)
    return {
        "video_id": vid,
        "url": url,
        "start_seconds": start,
        "title": meta.get("title", ""),
        "author": meta.get("author_name", ""),
        "contact_sheet": str(sheet),
        "hero_frame": str(hero),
        "metrics": metrics,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Analyze real frames & palettes from YouTube reference videos.")
    ap.add_argument("urls", nargs="*", help="YouTube URLs (supports &t=1198s)")
    ap.add_argument("--analyze-images", nargs="*", type=Path, help="Analyze already-extracted local PNG/JPG frames")
    ap.add_argument("--out", type=Path, default=Path("build/ref_research"))
    args = ap.parse_args(argv)

    results: list[dict[str, Any]] = []
    if args.analyze_images:
        for img in args.analyze_images:
            results.append(analyze_image_palette(img))
    for url in args.urls:
        results.append(extract_reference(url, args.out))

    print(json.dumps(results, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
