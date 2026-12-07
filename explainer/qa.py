"""Automated checks + review images for the render-qa agent / a human."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from .brief import Brief
from .paths import build_dir, out_video
from .tts import probe_seconds


def _ff(args: list[str]) -> str:
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True).stderr


def loudness(video: Path) -> float | None:
    err = _ff(["-i", str(video), "-af", "ebur128=framelog=quiet", "-f", "null", "-"])
    m = re.findall(r"I:\s+(-?\d+(?:\.\d+)?) LUFS", err)
    return float(m[-1]) if m else None


def stream_info(video: Path) -> dict:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                   "stream=codec_type,width,height,r_frame_rate,sample_rate", "-of", "json", str(video)], text=True)
    return json.loads(out)


def frames(video: Path, timing: dict, qd: Path) -> list[Path]:
    qd.mkdir(parents=True, exist_ok=True)
    outs = []
    for sc in timing["scenes"]:
        for tag, frac in (("a", 0.35), ("b", 0.8)):
            t = sc["start"] + sc["seconds"] * frac
            p = qd / f"scene_{sc['index'] + 1:02d}{tag}.jpg"
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", str(video),
                            "-frames:v", "1", "-vf", "scale=540:960", "-q:v", "3", str(p)], check=True)
            outs.append(p)
    return outs


def contact_sheet(imgs: list[Path], out: Path, cols: int = 6) -> Path:
    from PIL import Image

    ims = [Image.open(p) for p in imgs]
    w, h = 270, 480
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * h), "black")
    for i, im in enumerate(ims):
        sheet.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
    sheet.save(out, quality=88)
    return out


def run(brief: Brief, timing: dict, log=print) -> dict:
    video = out_video(brief.id)
    if not video.exists():
        raise RuntimeError("no final video yet; run assemble")
    qd = build_dir(brief.id) / "qa"
    rep: dict = {"video": str(video), "errors": [], "warnings": []}
    dur = probe_seconds(video)
    rep["seconds"] = round(dur, 2)
    if dur > brief.format.max_seconds + 0.05:
        rep["errors"].append(f"duration {dur:.1f}s > max_seconds {brief.format.max_seconds}. Tighten voiceover or scenes.")
    info = stream_info(video)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not v or (v["width"], v["height"]) != (brief.format.width, brief.format.height):
        rep["errors"].append(f"video stream wrong: {v}")
    if not a:
        rep["errors"].append("no audio stream")
    lufs = loudness(video)
    rep["lufs"] = lufs
    if lufs is not None and not -16.5 <= lufs <= -12.0:
        rep["warnings"].append(f"integrated loudness {lufs} LUFS (target -14)")
    for sc, s in zip(timing["scenes"], brief.scenes):
        if sc.get("grew", 0) > 1.5:
            rep["warnings"].append(f"scene {sc['index'] + 1} '{s.name}' grew {sc['grew']:.1f}s to fit voiceover — shorten its voiceover or raise seconds")
        if sc.get("vo_seconds", 0) and sc["vo_seconds"] / max(0.1, len(s.voiceover.split())) < 0.18:
            rep["warnings"].append(f"scene {sc['index'] + 1}: speech rate looks very fast")
    imgs = frames(video, timing, qd)
    rep["contact_sheet"] = str(contact_sheet(imgs, qd / "contact.jpg"))
    rep["frames"] = [str(p) for p in imgs]
    rep["ok"] = not rep["errors"]
    (qd / "report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    return rep
