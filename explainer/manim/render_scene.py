"""Manim entry point. Usage (called by explainer/engines/manim_engine.py with a Python that has `manim`):

    python render_scene.py job.json

job.json: {scene:{template,params,...}, theme, seconds, fps, width, height, words, cues, index, total, out}
Writes <out>/scene.mp4 and prints MX_DONE. Must not import the explainer package.
"""
import importlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def main() -> None:
    job = json.loads(Path(sys.argv[-1]).read_text(encoding="utf-8"))
    out = Path(job["out"])
    out.mkdir(parents=True, exist_ok=True)
    from manim import tempconfig

    w, h = int(job["width"]), int(job["height"])
    fh = 16.0 if h >= w else 16.0  # portrait: 9 x 16 units; wide: 28.4 x 16 units
    cfg = {
        "pixel_width": w, "pixel_height": h, "frame_rate": int(job["fps"]),
        "frame_height": fh, "frame_width": fh * w / h,
        "background_color": (job.get("theme") or {}).get("bg", "#FFFFFF"),
        "media_dir": str(out / "media"), "video_dir": str(out), "partial_movie_dir": str(out / "partial"),
        "output_file": "scene", "disable_caching": True, "write_to_movie": True, "format": "mp4",
        "verbosity": "WARNING", "progress_bar": "none", "movie_file_extension": ".mp4",
    }
    with tempconfig(cfg):
        tpl = importlib.import_module("templates." + job["scene"]["template"])
        tpl.Template(job).render()
    mp4 = out / "scene.mp4"
    if not mp4.exists():
        found = sorted(out.rglob("scene.mp4")) or sorted(out.rglob("*.mp4"))
        if not found:
            raise SystemExit("manim produced no mp4")
        shutil.move(str(found[-1]), mp4)
    shutil.rmtree(out / "partial", ignore_errors=True)
    shutil.rmtree(out / "media", ignore_errors=True)
    print("MX_DONE", mp4)


if __name__ == "__main__":
    main()
