# 0009 — rust-blender-mcp for Blender look-development; bpy stays the renderer

Status: accepted · Date: 2026-12-10 · Amends the Blender MCP line of ADR 0008

## Context and problem
The owner asked to integrate a Rust Blender MCP server so agents can see and change Blender scenes directly.
The pipeline renders Blender scenes headless with the `bpy` pip module (5.2.5); templates must stay pure functions
of time (`build` / `update(t)`), cacheable, and runnable without the Blender app.

## Options
1. **`EL4CTEO/rust-blender-mcp`** (Apache-2.0, ~1,200 stars, v0.5.5, prebuilt macOS arm64 binary, 21 typed
   tools, one undo step per change, headless launch). Repo created 2026-12-03, so young; its bridge is a
   compiled Blender extension.
2. `zachshallbetter/blender-mcp-rs` (Apache-2.0, 7 stars, game-asset focus) or `JLFN/blender-mcp-rs`
   (MIT, 1 star, port of the Python BlenderMCP) → too little use to trust.
3. Python `ahujasid/mcp-for-blender` (GPL-3.0, named in ADR 0008) → slower tool calls, GPL.
4. Render production frames through the MCP → breaks caching and determinism, needs the app running.

## Decision outcome
Option 1, as an **authoring and inspection** tool only:
- Blender **5.2.5** app in `~/Applications/Blender.app`, the same version as `bpy`, so a scene looks the same in
  both (`python -m explainer mcp-doctor` fails on a mismatch). The pipeline keeps using `bpy`, because
  `find_blender()` only looks at `/Applications`, `$MX_BLENDER` and `PATH`.
- `python -m explainer blend explainers/<id> --scene N --t <s>` freezes a pipeline scene at time t into
  `build/<id>/blend/*.blend`; the MCP opens it (`session action=launch headless=true file=…`).
- What the agent learns there goes back into `explainer/blender/templates/*.py`. A .blend is never a source file.
- `.mcp.json` server `blender`, exec policy `guarded` (Python runs only under the server's guard policy).

## Consequences
+ Agents can look at, measure and try changes on a real scene in milliseconds (measured: object/material calls
  2–5 ms, undo 18 ms, headless launch 0.7–2.4 s) instead of a still render per idea.
+ The same scene renders pixel-identical through the MCP and through `explainer still` (mean abs diff 0.0, 2026-12-10).
− One more binary to keep current (`rust-blender-mcp` + its extension); young upstream, so pin the version.
− Template animation lives in Python `update(t)`, so a .blend is one frozen moment, not the animation.

## Confirmation
`tests/test_blender_mcp.py`: `.mcp.json` keeps every server and adds `blender`; `blend_job` asks the renderer to
save, not render; version check rejects app/bpy mismatch. Manual: `python -m explainer mcp-doctor` all ok;
MCP render of `inference-engine-marathi` scene 4 equals `explainer still` (2026-12-10).
