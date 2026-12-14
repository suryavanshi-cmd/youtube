"""Make a video's AI assets (Gemini/Codex images, Codex-built Blender frames), then optionally build it.

    python -m tools.ai_bridge.make_assets explainers/<id>            # make what is missing or changed
    python -m tools.ai_bridge.make_assets explainers/<id> --build    # ...then build the video + phone preview
    python -m tools.ai_bridge.make_assets --status                   # quotas / tool health

Assets are listed in explainers/<id>/ai_assets.json (paths relative to the video folder):

    {"images":  [{"out": "assets/hook.png", "prompt": "...", "aspect": "9:16", "provider": "auto"}],
     "blender": [{"job": "blender_jobs/s07.md", "frames": "assets/codex_battery", "count": 210}]}

- Each asset is skipped when its output exists and its recipe (prompt / job text) is unchanged
  (a `.recipe` stamp next to it). Edit the prompt or job to remake it; delete the output to force it.
- Images: provider "auto" tries Antigravity (Gemini) first, then Codex image generation when Gemini
  is out of quota. "gemini" / "codex" force one.
- Nothing here spends paid credits: both tools run on the owner's subscriptions (they stop at their quota).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
AGY = Path(os.environ.get("AGY", Path.home() / ".gemini/bin/agy"))
CODEX = os.environ.get("CODEX") or shutil.which("codex") or "/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex"
CODEX_IMAGES = Path.home() / ".codex/generated_images"
QUOTA_WORDS = ("quota", "usage limit", "resource_exhausted", "429")


def recipe_hash(*parts: str) -> str:
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()[:16]


def stamp_path(out: Path) -> Path:
    return out.parent / f".{out.name}.recipe"


def is_fresh(out: Path, h: str, frames: int | None = None) -> bool:
    st = stamp_path(out)
    if not st.exists() or st.read_text().strip() != h:
        return False
    if frames is not None:
        return out.is_dir() and len(list(out.glob("*.jpg"))) + len(list(out.glob("*.png"))) >= frames
    return out.exists() and out.stat().st_size > 0


def mark(out: Path, h: str) -> None:
    stamp_path(out).write_text(h + "\n")


def run(cmd: list[str], log: Path, timeout: int) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout, cwd=ROOT)
        text = (p.stdout or "") + (p.stderr or "")
        code = p.returncode
    except subprocess.TimeoutExpired as e:
        text, code = f"timeout after {timeout}s\n{e.stdout or ''}", 124
    log.write_text(text)
    return code, text


def quota_hit(text: str) -> bool:
    t = text.lower()
    return any(w in t for w in QUOTA_WORDS)


def image_prompt(prompt: str, aspect: str, out: Path) -> str:
    return (f"Generate exactly ONE image with your built-in image generation tool (a real generated image, never code, "
            f"SVG or a placeholder). Aspect ratio {aspect}. No text, letters, logos or watermarks. Subject: {prompt}\n"
            f"Save it as a PNG at: {out}\nDo not create or change any other file. Reply with only the saved path.")


def gen_gemini(prompt: str, aspect: str, out: Path) -> tuple[bool, str]:
    if not AGY.exists():
        return False, "agy not installed"
    code, text = run([str(AGY), "--mode", "auto", "--output-format", "stream-json", "--print-timeout", "600s",
                      "-p", image_prompt(prompt, aspect, out)], out.with_suffix(".gemini.log"), 700)
    if out.exists() and out.stat().st_size:
        return True, "gemini"
    return False, "gemini quota reached" if quota_hit(text) else f"gemini failed (exit {code})"


def gen_codex(prompt: str, aspect: str, out: Path) -> tuple[bool, str]:
    t0 = time.time()
    code, text = run([CODEX, "exec", "--skip-git-repo-check", "-C", str(out.parent), image_prompt(prompt, aspect, out)],
                     out.with_suffix(".codex.log"), 700)
    if not (out.exists() and out.stat().st_size):
        # Codex keeps every generated image in ~/.codex/generated_images even when it stops before saving.
        new = [p for p in CODEX_IMAGES.glob("*/*.png") if p.stat().st_mtime >= t0 - 1]
        if new:
            shutil.copy2(max(new, key=lambda p: p.stat().st_mtime), out)
    if out.exists() and out.stat().st_size:
        return True, "codex"
    return False, "codex usage limit reached" if quota_hit(text) else f"codex failed (exit {code})"


def make_image(vid: Path, item: dict) -> str:
    out = (vid / item["out"]).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    aspect = item.get("aspect", "9:16")
    h = recipe_hash("image", item["prompt"], aspect)
    if is_fresh(out, h):
        return f"skip   {item['out']} (unchanged)"
    order = {"gemini": [gen_gemini], "codex": [gen_codex]}.get(item.get("provider", "auto"), [gen_gemini, gen_codex])
    notes = []
    for fn in order:
        ok, note = fn(item["prompt"], aspect, out)
        if ok:
            mark(out, h)
            return f"made   {item['out']} via {note}"
        notes.append(note)
    return f"FAILED {item['out']}: " + "; ".join(notes)


def make_blender(vid: Path, item: dict) -> str:
    job = vid / item["job"]
    frames = (vid / item["frames"]).resolve()
    count = int(item.get("count", 0)) or None
    h = recipe_hash("blender", job.read_text())
    if is_fresh(frames, h, count):
        return f"skip   {item['frames']} (unchanged)"
    frames.mkdir(parents=True, exist_ok=True)
    code, text = run([str(HERE / "codex_blender.sh"), str(job)], job.with_suffix(".codex.log"), 3600)
    got = len(list(frames.glob("*.jpg"))) + len(list(frames.glob("*.png")))
    if code == 0 and (count is None or got >= count):
        mark(frames, h)
        return f"made   {item['frames']} ({got} frames via codex+blender)"
    why = "codex usage limit reached" if quota_hit(text) else f"exit {code}, {got}/{count or '?'} frames"
    return f"FAILED {item['frames']}: {why} (log {job.with_suffix('.codex.log').relative_to(ROOT)})"


def preview(mp4: Path) -> Path:
    """Phone-friendly copy under 20 MB (720p, CRF 28) for sharing in the thread."""
    out = mp4.with_name(mp4.stem + "_preview.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vf", "scale=720:-2", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "28", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(out)],
                   check=True)
    return out


def status() -> None:
    print("Antigravity (Gemini):")
    if AGY.exists():
        print(subprocess.run([str(AGY), "usage"], capture_output=True, text=True).stdout.strip())
    else:
        print("  agy not installed")
    print("\nCodex:")
    print(subprocess.run([CODEX, "login", "status"], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.strip())
    print("\nBlender MCP:")
    env = dict(os.environ, BLENDER_PATH=str(Path.home() / "Applications/Blender.app/Contents/MacOS/Blender"))
    mcp = shutil.which("rust-blender-mcp") or str(Path.home() / ".local/bin/rust-blender-mcp")
    print(subprocess.run([mcp, "doctor"], capture_output=True, text=True, env=env).stdout.strip())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?", help="explainers/<id>")
    ap.add_argument("--build", action="store_true", help="build the video after the assets, then make a preview")
    ap.add_argument("--status", action="store_true", help="show quotas and tool health")
    a = ap.parse_args(argv)
    if a.status:
        status()
        return 0
    if not a.video:
        ap.error("give explainers/<id> or --status")
    vid = (ROOT / a.video).resolve()
    spec_file = vid / "ai_assets.json"
    spec = json.loads(spec_file.read_text()) if spec_file.exists() else {}
    lines = [make_image(vid, it) for it in spec.get("images", [])]
    lines += [make_blender(vid, it) for it in spec.get("blender", [])]
    print("\n".join(lines) or "no ai_assets.json entries")
    failed = any(l.startswith("FAILED") for l in lines)
    if failed:
        print("\nSome assets are missing; not building.", file=sys.stderr)
        return 1
    if a.build:
        b = subprocess.run([sys.executable, "-m", "explainer", "build", str(vid.relative_to(ROOT))], cwd=ROOT)
        if b.returncode:
            return b.returncode
        mp4 = ROOT / "videos" / f"{vid.name}.mp4"
        if mp4.exists():
            print(f"preview {preview(mp4).relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
