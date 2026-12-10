"""Render blender-engine scenes headless, then encode PNG frames with ffmpeg.

Blender is found via $MX_BLENDER, `blender` on PATH, the macOS app bundle, or
the `bpy` pip module (pip install bpy — must match your Python version).
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from ..paths import BLENDER, build_dir, ffmpeg_bin

MAC_APP = "/Applications/Blender.app/Contents/MacOS/Blender"


def find_blender() -> list[str]:
    exe = os.environ.get("MX_BLENDER") or shutil.which("blender") or (MAC_APP if Path(MAC_APP).exists() else None)
    if exe:
        return [exe, "-b", "--factory-startup", "-noaudio", "--python-exit-code", "1", "-P"]
    if importlib.util.find_spec("bpy") is not None:
        return [sys.executable]
    raise RuntimeError("Blender not found. Install Blender 4.2+ (set MX_BLENDER=/path/to/blender) or `pip install bpy`.")


def _run(job: dict, log=print) -> None:
    jp = Path(job["out"]) / "job.json"
    jp.parent.mkdir(parents=True, exist_ok=True)
    jp.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
    cmd = find_blender() + [str(BLENDER / "render_scene.py"), "--", str(jp)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or "MX_DONE" not in res.stdout:
        tail = "\n".join((res.stdout + "\n" + res.stderr).strip().splitlines()[-30:])
        raise RuntimeError(f"Blender render failed:\n{tail}")


def render_scenes(brief_json: dict, timing: dict, indices: list[int], outdir: Path, fps: int,
                  scale: float = 1.0, samples: int | None = None, stride: int = 1, log=print) -> list[Path]:
    """stride > 1 renders every Nth frame and holds it (draft speed-up)."""
    stride = int(os.environ.get("MX_BLENDER_STRIDE", stride))
    outs = []
    for i in indices:
        sc = brief_json["scenes"][i]
        dur = timing["scenes"][i]["seconds"]
        n = max(1, round(dur * fps))
        fdir = build_dir(brief_json["id"]) / "blender" / f"{i + 1:02d}"
        if fdir.exists():
            shutil.rmtree(fdir)
        log(f"  [blender] scene {i + 1} {sc['name']}: {n} frames ({sc['template']}, stride {stride})")
        _run({"scene": sc, "theme": brief_json.get("theme", {}), "frames": n, "fps": fps,
              "width": int(brief_json["format"]["width"] * scale) // 2 * 2,
              "height": int(brief_json["format"]["height"] * scale) // 2 * 2,
              "cues": timing["scenes"][i].get("cues", []),
              "samples": samples, "stride": stride, "out": str(fdir)}, log)
        out = outdir / f"{i + 1:02d}.mp4"
        outdir.mkdir(parents=True, exist_ok=True)
        subprocess.run([ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-framerate", f"{fps}/{stride}",
                        "-i", str(fdir / "f_%04d.png"), "-frames:v", str(n),
                        "-vf", f"scale={brief_json['format']['width']}:{brief_json['format']['height']}:flags=lanczos,fps={fps},tpad=stop_mode=clone:stop_duration=1",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                        "-r", str(fps), str(out)], check=True)
        outs.append(out)
    return outs


def still(brief_json: dict, index: int, t: float, fps: int, seconds: float, out: Path, scale: float = 0.5) -> Path:
    sc = brief_json["scenes"][index]
    fdir = out.parent / f"_still_{index + 1:02d}"
    if fdir.exists():
        shutil.rmtree(fdir)
    n = max(1, round(seconds * fps))
    _run({"scene": sc, "theme": brief_json.get("theme", {}), "frames": n, "fps": fps,
          "width": int(brief_json["format"]["width"] * scale) // 2 * 2,
          "height": int(brief_json["format"]["height"] * scale) // 2 * 2,
          "samples": None, "out": str(fdir), "only_frame": min(n, int(t * fps) + 1)})
    src = next(fdir.glob("f_*.png"))
    shutil.move(src, out)
    shutil.rmtree(fdir, ignore_errors=True)
    return out
