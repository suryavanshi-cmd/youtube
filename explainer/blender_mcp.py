"""rust-blender-mcp integration (ADR 0012).

The MCP server (https://github.com/EL4CTEO/rust-blender-mcp) lets an agent drive a running Blender app:
look at a scene, measure it, try materials and lights. It is an authoring and inspection tool. Final frames
still come from headless `bpy` (explainer/engines/blender_engine.py), because templates must stay pure
functions of time and work without the Blender app.

Workflow: `python -m explainer blend explainers/<id> --scene N --t 2` freezes a pipeline scene into a .blend,
then the MCP `session` tool opens it (`action=launch, file=<path>, headless=true`). Anything worth keeping is
written back into explainer/blender/templates/<name>.py, never saved only in the .blend.
"""
from __future__ import annotations

import importlib.metadata
import os
import re
import shutil
import subprocess
from pathlib import Path

HOME = Path.home()
MCP_CANDIDATES = (
    HOME / "Library/Application Support/rust-blender-mcp/bin/rust-blender-mcp",  # where `install` copies itself
    HOME / ".local/bin/rust-blender-mcp",
)
BLENDER_CANDIDATES = (
    HOME / "Applications/Blender.app/Contents/MacOS/Blender",
    Path("/Applications/Blender.app/Contents/MacOS/Blender"),
)


def find_mcp() -> Path | None:
    for c in (os.environ.get("BMCP_BIN"), shutil.which("rust-blender-mcp"), *MCP_CANDIDATES):
        if c and Path(c).is_file():
            return Path(c)
    return None


def find_blender_app() -> Path | None:
    for c in (os.environ.get("BLENDER_PATH"), *BLENDER_CANDIDATES):
        if c and Path(c).is_file():
            return Path(c)
    return None


def parse_blender_version(text: str) -> str | None:
    m = re.search(r"Blender (\d+\.\d+\.\d+)", text)
    return m.group(1) if m else None


def bpy_version() -> str | None:
    try:
        return importlib.metadata.version("bpy")
    except importlib.metadata.PackageNotFoundError:
        return None


def check_versions(app: str | None, bpy: str | None) -> tuple[bool, str]:
    """The app and the headless renderer must be the same Blender, or a .blend may look different in each."""
    if not app:
        return False, "Blender app not found (set BLENDER_PATH)"
    if not bpy:
        return True, f"Blender app {app}; no bpy module, the pipeline will render with the app"
    if app != bpy:
        return False, f"Blender app {app} != bpy {bpy}: install the matching Blender so MCP and renders agree"
    return True, f"Blender app and bpy are both {app}"


def doctor() -> list[tuple[bool, str]]:
    checks: list[tuple[bool, str]] = []
    mcp = find_mcp()
    checks.append((mcp is not None, f"rust-blender-mcp: {mcp or 'not found (see docs/decisions/0012-rust-blender-mcp.md)'}"))
    app = find_blender_app()
    app_v = None
    if app:
        out = subprocess.run([str(app), "--version"], capture_output=True, text=True, timeout=60).stdout
        app_v = parse_blender_version(out)
    checks.append(check_versions(app_v, bpy_version()))
    if mcp:
        env = {**os.environ, **({"BLENDER_PATH": str(app)} if app else {})}
        res = subprocess.run([str(mcp), "doctor"], capture_output=True, text=True, timeout=120, env=env)
        checks.append((res.returncode == 0 and "Everything looks good" in res.stdout,
                       "mcp doctor: " + " / ".join(ln.strip() for ln in res.stdout.splitlines() if ln.startswith("["))))
    return checks
