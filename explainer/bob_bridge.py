"""Bndrwe/bob 3D framework bridge for the Good Teacher studio.

Source: https://github.com/bndrwe/bob
Bob is a ~1.2 MB zero-dependency 3D CSG/modeling, lighting, physics, and CPU
path-tracing engine designed for AI agents using a concise `.pipe` DSL.

Capabilities provided here:
  - Detect installed `bob` binary (`$MX_BOB`, `PATH`, or `~/.local/bin/bob`).
  - Static pre-flight linter for `.pipe` scripts (works even before `bob` is installed).
  - Run `bob eval --json` for ~1ms topology diagnostics (watertightness, volume,
    bounding boxes, floating-part / near-touch warnings).
  - Export `.glb`, `.obj`, `.stl` props to drop straight into Blender (`bpy`) or Three.js.
  - Render path-traced stills (`.png`) or animation streams (`.gif`, `.y4m`).

Usage:
  python -m explainer.bob_bridge check
  python -m explainer.bob_bridge validate studio/assets/bob_pipes/leverage_scale.pipe
  python -m explainer.bob_bridge export studio/assets/bob_pipes/leverage_scale.pipe --out build/props/scale.glb
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from .paths import ROOT

BOB_INSTALL_CMD = "curl -fsSL https://raw.githubusercontent.com/bndrwe/bob/main/tools/install.sh | sh"
BOB_REPO_URL = "https://github.com/bndrwe/bob"
DEFAULT_PIPES_DIR = ROOT / "studio" / "assets" / "bob_pipes"

_PRIMITIVES = ("box", "cyl", "sphere", "cone", "torus", "extrude", "revolve", "loft", "text")
_PIPE_ASSIGN = re.compile(r"^\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*=", re.MULTILINE)
_CAMERA_RE = re.compile(r"\bcamera\s*\(")
_LIGHT_RE = re.compile(r"\blight\s*\(")
_RENDER_RE = re.compile(r"\brender\s*\(")


def find_bob() -> str | None:
    """Locate the `bob` binary via $MX_BOB, PATH, or ~/.local/bin/bob."""
    candidates = [
        os.environ.get("MX_BOB", "").strip(),
        shutil.which("bob") or "",
        str(Path.home() / ".local" / "bin" / "bob"),
    ]
    for c in candidates:
        if c and Path(c).is_file() and os.access(c, os.X_OK):
            return c
    return None


def status() -> dict[str, Any]:
    """Return environment status for the Bndrwe/bob framework."""
    exe = find_bob()
    version = None
    if exe:
        try:
            res = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=5)
            version = (res.stdout or res.stderr).strip().splitlines()[0] if (res.stdout or res.stderr).strip() else "unknown"
        except Exception:  # noqa: BLE001
            version = "installed"
    pipes = sorted(p.name for p in DEFAULT_PIPES_DIR.glob("*.pipe")) if DEFAULT_PIPES_DIR.exists() else []
    return {
        "installed": bool(exe),
        "binary": exe,
        "version": version,
        "repo": BOB_REPO_URL,
        "install_command": BOB_INSTALL_CMD,
        "mcp_hint": "claude mcp add -s user bob -- python3 ~/.local/bin/bob-mcp.py",
        "pipes_dir": str(DEFAULT_PIPES_DIR.relative_to(ROOT)),
        "bundled_pipes": pipes,
    }


def lint_pipe(pipe_path: Path) -> dict[str, Any]:
    """Fast static validation of a Bob `.pipe` script (zero external deps)."""
    src = pipe_path.read_text(encoding="utf-8")
    errors: list[str] = []
    warnings: list[str] = []
    if not src.strip():
        errors.append("empty .pipe script")
    # Balanced parentheses check
    depth = 0
    for idx, ch in enumerate(src):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                errors.append(f"unmatched ')' at char {idx}")
                break
    if depth > 0:
        errors.append(f"unclosed '(' ({depth} remaining)")

    parts = _PIPE_ASSIGN.findall(src)
    has_prim = any(re.search(rf"\b{p}\s*\(", src) for p in _PRIMITIVES)
    if not has_prim:
        errors.append("no 3D primitive found (expected box/cyl/sphere/cone/torus/...)")
    if not _CAMERA_RE.search(src):
        warnings.append("no camera() call — fine for GLB prop export, required for --render")
    if not _LIGHT_RE.search(src):
        warnings.append("no light() call — default studio sky will be used")
    return {
        "file": str(pipe_path),
        "ok": not errors,
        "parts": parts,
        "has_camera": bool(_CAMERA_RE.search(src)),
        "has_light": bool(_LIGHT_RE.search(src)),
        "has_render": bool(_RENDER_RE.search(src)),
        "uses_time_animation": bool(re.search(r"\b(t|frame|frames)\b", src)),
        "errors": errors,
        "warnings": warnings,
    }


def eval_pipe(
    pipe_path: Path,
    *,
    out_mesh: Path | None = None,
    out_render: Path | None = None,
    preview: bool = False,
    require_binary: bool = False,
) -> dict[str, Any]:
    """Evaluate a `.pipe` file with Bob (`bob eval --json`), or fall back to static lint."""
    static = lint_pipe(pipe_path)
    if not static["ok"]:
        return {"mode": "static_lint", "ok": False, "static": static, "bob": None}

    exe = find_bob()
    if not exe:
        if require_binary:
            raise RuntimeError(f"bob binary not installed. Install with:\n  {BOB_INSTALL_CMD}")
        return {
            "mode": "static_lint_only",
            "ok": True,
            "static": static,
            "bob": None,
            "hint": f"Install Bndrwe/bob for ~1ms topology check & GLB/path-trace export: {BOB_INSTALL_CMD}",
        }

    cmd = [exe, "eval", "--json"]
    if preview:
        cmd.append("--preview")
    if out_mesh is not None:
        out_mesh.parent.mkdir(parents=True, exist_ok=True)
        cmd += ["--scene", "--out", str(out_mesh)]
    if out_render is not None:
        out_render.parent.mkdir(parents=True, exist_ok=True)
        cmd += ["--render", str(out_render)]
    cmd.append(str(pipe_path))

    res = subprocess.run(cmd, capture_output=True, text=True)
    parsed: Any = None
    if res.stdout.strip():
        try:
            parsed = json.loads(res.stdout)
        except json.JSONDecodeError:
            parsed = {"raw_stdout": res.stdout.strip()}
    ok = res.returncode == 0
    if isinstance(parsed, dict) and parsed.get("errors"):
        ok = False
    return {
        "mode": "bob_native",
        "ok": ok,
        "returncode": res.returncode,
        "static": static,
        "bob": parsed,
        "stderr": res.stderr.strip(),
        "mesh_out": str(out_mesh) if (out_mesh and out_mesh.exists()) else None,
        "render_out": str(out_render) if (out_render and out_render.exists()) else None,
    }


def fetch_spec() -> str:
    """Return `bob spec` (~1,200 token grammar) if installed, else built-in cheat sheet."""
    exe = find_bob()
    if exe:
        res = subprocess.run([exe, "spec"], capture_output=True, text=True)
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout
    return (
        "# Bndrwe/bob .pipe DSL Quick Reference (offline fallback)\n"
        "# Primitives: box(w, d, h), cyl(r, h, segs=48), sphere(r), cone(r1, r2, h), torus(R, r)\n"
        "# Modifiers:  | move(x, y, z) | rot(rx, ry, rz) | scale(sx, sy, sz) | bevel(edges, r, segs=4)\n"
        "# Booleans:   | union(other) | cut(other) | intersect(other)\n"
        "# Materials:  | mat(name, color='#HEX', metallic=0..1, roughness=0..1, emission=0..10)\n"
        "# Scene:      camera((x, y, z), (tx, ty, tz), fov=35)\n"
        "#             light('area'|'point'|'sun', at=(x,y,z), look=(tx,ty,tz), power=800, size=3)\n"
        "#             render(size=(1080, 1920), spp=64, frames=1, fps=30)\n"
        f"# Install full binary for live `bob spec`: {BOB_INSTALL_CMD}\n"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Bndrwe/bob 3D pipeline bridge for Good Teacher Studio.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="Check bob binary status and bundled .pipe props")
    sub.add_parser("spec", help="Print Bob .pipe DSL spec")
    p_val = sub.add_parser("validate", help="Lint and (if installed) topology-validate a .pipe file")
    p_val.add_argument("pipe", type=Path)
    p_exp = sub.add_parser("export", help="Export .pipe prop to GLB/OBJ/STL and/or render PNG/Y4M")
    p_exp.add_argument("pipe", type=Path)
    p_exp.add_argument("--out", type=Path, default=None, help="Output mesh path (.glb/.obj/.stl)")
    p_exp.add_argument("--render", type=Path, default=None, help="Output render path (.png/.gif/.y4m)")
    p_exp.add_argument("--require-binary", action="store_true")

    args = ap.parse_args(argv)
    if args.cmd == "check":
        print(json.dumps(status(), indent=2))
        return 0
    if args.cmd == "spec":
        print(fetch_spec())
        return 0
    if args.cmd == "validate":
        rep = eval_pipe(args.pipe)
        print(json.dumps(rep, indent=2))
        return 0 if rep["ok"] else 1
    if args.cmd == "export":
        rep = eval_pipe(args.pipe, out_mesh=args.out, out_render=args.render, require_binary=args.require_binary)
        print(json.dumps(rep, indent=2))
        return 0 if rep["ok"] else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
