"""Render blender-engine scenes headless, then encode PNG frames with ffmpeg.

Blender is found via $MX_BLENDER, `blender` on PATH, the macOS app bundle, or
the `bpy` pip module (pip install bpy — must match your Python version).
"""
from __future__ import annotations

import hashlib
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


def scene_key(job: dict) -> str:
    """Content address of a scene render: job inputs + the Blender code that draws it + engine choice."""
    h = hashlib.sha256()
    h.update(json.dumps({k: v for k, v in job.items() if k != "out"}, sort_keys=True, ensure_ascii=False).encode())
    tpl = BLENDER / "templates" / f"{job['scene']['template']}.py"
    if tpl.name == "dusk_wings.py":
        h.update(tpl.with_name("painterly_pass.py").read_bytes())
    for f in (tpl, BLENDER / "lib.py", BLENDER / "studio.py", BLENDER / "good_teacher_npr.py", BLENDER / "render_scene.py"):
        if f.exists():
            h.update(f.read_bytes())
    for var, default in (("MX_BLENDER_ENGINE", "eevee"), ("MX_RENDER_PROFILE", "preview")):
        h.update(os.environ.get(var, default).encode())
    return h.hexdigest()


def render_scenes(brief_json: dict, timing: dict, indices: list[int], outdir: Path, fps: int,
                  scale: float = 1.0, samples: int | None = None, stride: int = 1, log=print) -> list[Path]:
    """stride > 1 renders every Nth frame and holds it (draft speed-up)."""
    stride = int(os.environ.get("MX_BLENDER_STRIDE", stride))
    # MX_BLENDER_SCALE=0.5 renders a quarter of the pixels and lanczos-upscales at encode:
    # measured on an M4 (EEVEE, preview profile) 0.70 -> 0.25 s/frame. Part of the cache key via width/height.
    scale = float(os.environ.get("MX_BLENDER_SCALE", scale))
    outs = []
    for i in indices:
        sc = brief_json["scenes"][i]
        dur = timing["scenes"][i]["seconds"]
        n = max(1, round(dur * fps))
        fdir = build_dir(brief_json["id"]) / "blender" / f"{i + 1:02d}"
        job = {"scene": sc, "theme": brief_json.get("theme", {}), "frames": n, "fps": fps,
               "width": int(brief_json["format"]["width"] * scale) // 2 * 2,
               "height": int(brief_json["format"]["height"] * scale) // 2 * 2,
               "cues": timing["scenes"][i].get("cues", []),
               "samples": samples, "stride": stride, "out": str(fdir)}
        out = outdir / f"{i + 1:02d}.mp4"
        key_file = out.with_suffix(".key")
        key = scene_key(job)
        if out.exists() and key_file.exists() and key_file.read_text().strip() == f"{key} {out.stat().st_size}" and not os.environ.get("MX_NO_CACHE"):
            log(f"  [blender] scene {i + 1} {sc['name']}: unchanged, reusing {out.name}")
            outs.append(out)
            continue
        if fdir.exists():
            shutil.rmtree(fdir)
        log(f"  [blender] scene {i + 1} {sc['name']}: {n} frames ({sc['template']}, stride {stride})")
        _run(job, log)
        outdir.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(f".{out.stem}.tmp.mp4")
        subprocess.run([ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-framerate", f"{fps}/{stride}",
                        "-i", str(fdir / "f_%04d.png"), "-frames:v", str(n),
                        "-vf", f"scale={brief_json['format']['width']}:{brief_json['format']['height']}:flags=lanczos,fps={fps},tpad=stop_mode=clone:stop_duration=1,scale=out_range=pc",
                        # Same full-range yuvj420p as the html engine's clips: a range change mid-concat
                        # made the final ffmpeg assemble hang forever at the first html->blender cut.
                        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuvj420p",
                        "-r", str(fps), str(tmp)], check=True)
        os.replace(tmp, out)  # atomic: a crash never leaves a half-written scene behind
        key_file.write_text(f"{key} {out.stat().st_size}")  # size guards against another engine overwriting NN.mp4
        outs.append(out)
    return outs


def blend_job(brief_json: dict, index: int, t: float, fps: int, seconds: float, out: Path) -> dict:
    """Job that builds scene `index` at time t (full size) and saves it as a .blend instead of rendering."""
    n = max(1, round(seconds * fps))
    return {"scene": brief_json["scenes"][index], "theme": brief_json.get("theme", {}), "frames": n, "fps": fps,
            "width": int(brief_json["format"]["width"]), "height": int(brief_json["format"]["height"]),
            "samples": None, "out": str(out.parent / f"_blend_{index + 1:02d}"),
            "only_frame": min(n, int(t * fps) + 1), "save_blend": str(out.resolve())}


def save_blend(brief_json: dict, index: int, t: float, fps: int, seconds: float, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    job = blend_job(brief_json, index, t, fps, seconds, out)
    _run(job)
    shutil.rmtree(job["out"], ignore_errors=True)
    return out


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
