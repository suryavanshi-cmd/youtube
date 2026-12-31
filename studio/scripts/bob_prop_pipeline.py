#!/usr/bin/env python3
"""Batch validate & (when Bndrwe/bob is installed) export all Good Teacher .pipe 3D props."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from explainer import bob_bridge  # noqa: E402


def main() -> int:
    pipes = sorted(bob_bridge.DEFAULT_PIPES_DIR.glob("*.pipe"))
    out_dir = ROOT / "build" / "bob_props"
    report = {"bob_status": bob_bridge.status(), "props": []}
    all_ok = True
    for p in pipes:
        glb = out_dir / f"{p.stem}.glb" if report["bob_status"]["installed"] else None
        png = out_dir / f"{p.stem}.png" if report["bob_status"]["installed"] else None
        res = bob_bridge.eval_pipe(p, out_mesh=glb, out_render=png, preview=True)
        all_ok &= bool(res["ok"])
        report["props"].append(res)
    print(json.dumps(report, indent=2))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
