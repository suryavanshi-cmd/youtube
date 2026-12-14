# AI bridge: Antigravity (Gemini images) + Codex (Blender)

Two desktop helpers that feed the explainer pipeline. Both use the owner's own sign-ins, not API keys.

| Step | Tool | Command |
|---|---|---|
| Images | Antigravity CLI `agy` (Gemini image model) | `tools/ai_bridge/gemini_image.sh explainers/<id>/assets/s03.png "<prompt>"` |
| Use an image in a video | `html:image_kenburns` scene | `params.src = "explainers/<id>/assets/s03.png"` |
| 3D scene in Blender | Codex CLI + `blender` MCP (rust-blender-mcp) | `tools/ai_bridge/codex_blender.sh explainers/<id>/blender_jobs/s04.md` |
| Rules Codex follows | | `codex/BLENDER_INSTRUCTIONS.md` (job template at the bottom) |

## Setup (done 2026-12-14 on the Mac mini)
- Antigravity: `~/.gemini/bin/agy`, signed in. Quota: `agy usage` (Gemini weekly limit is shared with the IDE).
- Codex: bundled CLI at `/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex`, ChatGPT sign-in.
  `codex mcp add blender ...` registered rust-blender-mcp (exec `guarded`); backup of the old config is
  `~/.codex/config.toml.bak-*`.
- Blender 5.2.5 at `~/Applications/Blender.app` with the bridge extension. Check: `rust-blender-mcp doctor`.

## Rules
- No Marathi text inside generated images or Blender. Text goes in captions / `ost`.
- AI images showing realistic scenes need YouTube's altered/synthetic disclosure.
- Codex builds look-dev scenes in the live app; the headless `bpy` renderer stays the pipeline's renderer
  (ADR 0009). Codex output lands in `build/<id>/codex_blender/`; its frames can go into a scene as a video/image clip.
- Video generation (Veo) is not exposed by the `agy` CLI; it stays a manual step in the Gemini app / Flow.
