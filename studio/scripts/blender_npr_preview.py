#!/usr/bin/env python3
"""Fast Blender 5.2 NPR preview still renderer for Good Teacher templates."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RENDER_SCRIPT = ROOT / "explainer" / "blender" / "render_scene.py"


def main() -> int:
    ap = argparse.ArgumentParser(description="Render a fast Blender NPR preview still.")
    ap.add_argument("--template", choices=("gt_mentor_stage", "gt_metaphor_3d"), default="gt_mentor_stage")
    ap.add_argument("--mode", default="scale", help="For gt_metaphor_3d: scale|stairs|treadmill|iceberg")
    ap.add_argument("--world", choices=("obsidian", "editorial"), default="obsidian")
    ap.add_argument("--label", default="LEVERAGE")
    ap.add_argument("--metric", default="37.7x")
    ap.add_argument("--out", type=Path, default=ROOT / "build" / "gt_blender_preview.png")
    ap.add_argument("--profile", choices=("draft", "preview", "final"), default="draft")
    ap.add_argument("--frame", type=int, default=30)
    args = ap.parse_args()

    params = {"world": args.world, "label": args.label}
    if args.template == "gt_mentor_stage":
        params["metric"] = args.metric
    else:
        params["mode"] = args.mode

    with tempfile.TemporaryDirectory() as td:
        job_dir = Path(td)
        job = {
            "scene": {"name": "Preview", "engine": "blender", "template": args.template, "seconds": 3.0, "params": params},
            "theme": {"bg": "#090E1A" if args.world == "obsidian" else "#F4EFE6"},
            "frames": 90,
            "fps": 30,
            "width": 540,
            "height": 960,
            "cues": [],
            "samples": None,
            "stride": 1,
            "only_frame": args.frame,
            "out": str(job_dir),
        }
        jp = job_dir / "job.json"
        jp.write_text(json.dumps(job), encoding="utf-8")
        env = {**os.environ, "MX_RENDER_PROFILE": args.profile}
        res = subprocess.run([sys.executable, str(RENDER_SCRIPT), "--", str(jp)], capture_output=True, text=True, env=env)
        if res.returncode != 0 or "MX_DONE" not in res.stdout:
            print(res.stdout[-1500:], res.stderr[-1500:], file=sys.stderr)
            return 1
        src = next(job_dir.glob("f_*.png"))
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_bytes(src.read_bytes())
        print(f"rendered {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
