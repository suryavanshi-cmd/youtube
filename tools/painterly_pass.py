"""Render a silent five-second proof with the repo's standard Blender driver."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wings", action="store_true", help="Render Dusk Wings in portrait")
    parser.add_argument("--portrait", action="store_true")
    parser.add_argument("--final", action="store_true", help="1080p with two exposure samples")
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    width, height = (1920, 1080) if args.final else (640, 360)
    template = "dusk_wings" if args.wings else "painterly_pass"
    params = {"seed": 45, "haze": .002, "grain": .022} if args.wings else {"seed": 17}
    if args.output is None:
        args.output = ROOT / "build" / (template.replace("_", "-") + ".mp4")
    if args.wings and not args.final:
        width, height = 768, 432
    if args.portrait or args.wings:
        width, height = height, width
    rate = 48 if args.final else 24
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "shot.json"
        job = dict(scene={"template": template, "params": params},
                   width=width, height=height, frames=5*rate, fps=rate, out=directory,
                   samples=32 if args.final else 8, stride=1 if args.final else 2)
        path.write_text(json.dumps(job))
        subprocess.run(["blender", "-b", "--factory-startup", "--python-exit-code", "1",
                        "-P", ROOT / "explainer/blender/render_scene.py", "--", path], check=True)
        # Integrate successive subframes in pairs. The draft holds each pose twice.
        filt = ("tmix=frames=2:weights='1 1',select='mod(n,2)',setpts=N/(24*TB),fps=24"
                if args.final else "hqdn3d=3:3:2:2,fps=24")
        subprocess.run(["ffmpeg", "-n", "-framerate", str(rate // job["stride"]),
                        "-i", Path(directory) / "f_%04d.png", "-vf", filt,
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                        "-movflags", "faststart", args.output], check=True)


if __name__ == "__main__":
    main()
