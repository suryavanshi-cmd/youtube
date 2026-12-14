"""Render manim-engine scenes (code-driven math/CS animation with Manim Community) to scene clips.

Manim runs in its own interpreter so its numpy/cairo stack never clashes with bpy or playwright.
The interpreter is found via $MX_MANIM_PYTHON, a `.venv-manim/` next to the repo (or any parent folder,
so git worktrees inside the main checkout share it), or the current Python if it can import manim.
Setup: python -m venv .venv-manim && .venv-manim/bin/pip install manim   (macOS needs: brew install pkgconf cairo pango)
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

from ..paths import FONTS, ROOT, build_dir, ffmpeg_bin

MANIM_DIR = ROOT / "explainer" / "manim"


def find_manim_python() -> str:
    env = os.environ.get("MX_MANIM_PYTHON")
    if env:
        return env
    for d in [ROOT, *ROOT.parents]:
        for rel in (".venv-manim/bin/python", ".venv-manim/Scripts/python.exe"):
            if (d / rel).exists():
                return str(d / rel)
    if importlib.util.find_spec("manim") is not None:
        return sys.executable
    raise RuntimeError("Manim not found. Create it once: python -m venv .venv-manim && "
                       ".venv-manim/bin/pip install manim  (or set MX_MANIM_PYTHON=/path/to/python)")


def _run(job: dict) -> Path:
    out = Path(job["out"])
    out.mkdir(parents=True, exist_ok=True)
    jp = out / "job.json"
    jp.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
    env = {**os.environ, "MX_FONTS": str(FONTS)}
    res = subprocess.run([find_manim_python(), str(MANIM_DIR / "render_scene.py"), str(jp)],
                         capture_output=True, text=True, env=env, cwd=str(out))
    if res.returncode != 0 or "MX_DONE" not in res.stdout:
        tail = "\n".join((res.stdout + "\n" + res.stderr).strip().splitlines()[-30:])
        raise RuntimeError(f"Manim render failed:\n{tail}")
    return out / "scene.mp4"


def make_job(brief_json: dict, timing: dict, i: int, scale: float, out: Path) -> dict:
    ts = timing["scenes"][i]
    return {"scene": brief_json["scenes"][i], "theme": brief_json.get("theme", {}),
            "seconds": float(ts["seconds"]), "fps": int(brief_json["format"]["fps"]),
            "width": int(brief_json["format"]["width"] * scale) // 2 * 2,
            "height": int(brief_json["format"]["height"] * scale) // 2 * 2,
            "words": ts.get("words", []), "cues": ts.get("cues", []),
            "index": i, "total": len(brief_json["scenes"]), "out": str(out)}


def scene_key(job: dict) -> str:
    """Content address: job inputs + template code + shared lib/entry point."""
    h = hashlib.sha256()
    h.update(json.dumps({k: v for k, v in job.items() if k != "out"}, sort_keys=True, ensure_ascii=False).encode())
    for f in (MANIM_DIR / "templates" / f"{job['scene']['template']}.py", MANIM_DIR / "lib.py",
              MANIM_DIR / "render_scene.py"):
        if f.exists():
            h.update(f.read_bytes())
    return h.hexdigest()


def _normalize(src: Path, out: Path, brief_json: dict, n: int) -> None:
    """Same size, fps, exact frame count and full-range yuvj420p as the other engines' clips
    (a range change mid-concat once made the final assemble hang)."""
    fps = brief_json["format"]["fps"]
    tmp = out.with_name(f".{out.stem}.tmp.mp4")
    subprocess.run([ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-frames:v", str(n),
                    "-vf", f"scale={brief_json['format']['width']}:{brief_json['format']['height']}:flags=lanczos,"
                           f"fps={fps},tpad=stop_mode=clone:stop_duration=2,scale=out_range=pc",
                    "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuvj420p",
                    "-r", str(fps), str(tmp)], check=True)
    os.replace(tmp, out)


def render_scenes(brief_json: dict, timing: dict, indices: list[int], outdir: Path, fps: int,
                  scale: float = 1.0, log=print) -> list[Path]:
    scale = float(os.environ.get("MX_MANIM_SCALE", scale))
    outs = []
    for i in indices:
        sc = brief_json["scenes"][i]
        n = max(1, round(float(timing["scenes"][i]["seconds"]) * fps))
        work = build_dir(brief_json["id"]) / "manim" / f"{i + 1:02d}"
        job = make_job(brief_json, timing, i, scale, work)
        out = outdir / f"{i + 1:02d}.mp4"
        key_file = out.with_suffix(".key")
        key = scene_key(job)
        if out.exists() and key_file.exists() and key_file.read_text().strip() == f"{key} {out.stat().st_size}" \
                and not os.environ.get("MX_NO_CACHE"):
            log(f"  [manim] scene {i + 1} {sc['name']}: unchanged, reusing {out.name}")
            outs.append(out)
            continue
        if work.exists():
            shutil.rmtree(work)
        log(f"  [manim] scene {i + 1} {sc['name']}: {n} frames ({sc['template']}, scale {scale})")
        src = _run(job)
        outdir.mkdir(parents=True, exist_ok=True)
        _normalize(src, out, brief_json, n)
        key_file.write_text(f"{key} {out.stat().st_size}")
        outs.append(out)
    return outs


def still(brief_json: dict, timing: dict, index: int, t: float, out: Path, scale: float = 0.5) -> Path:
    """Render the scene small, then grab the frame at t (Manim has no random access to time)."""
    work = out.parent / f"_manim_still_{index + 1:02d}"
    if work.exists():
        shutil.rmtree(work)
    src = _run(make_job(brief_json, timing, index, scale, work))
    out.parent.mkdir(parents=True, exist_ok=True)
    dur = float(timing["scenes"][index]["seconds"])
    subprocess.run([ffmpeg_bin(), "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{min(t, dur - 0.05):.3f}",
                    "-i", str(src), "-frames:v", "1",
                    "-vf", f"scale={brief_json['format']['width']}:{brief_json['format']['height']}:flags=lanczos",
                    str(out)], check=True)
    shutil.rmtree(work, ignore_errors=True)
    return out
