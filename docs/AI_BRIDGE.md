# AI bridge: Antigravity (Gemini images) + Codex (images, Blender)

Desktop AI tools that feed the explainer pipeline. They use the owner's own sign-ins and subscriptions,
never a paid API key, so they stop at their quota instead of spending money.

## One command per video
1. List the AI assets in `explainers/<id>/ai_assets.json` (paths relative to the video folder):
   ```json
   {"images":  [{"out": "assets/hook.png", "prompt": "glowing phone at 80% on a dark desk", "aspect": "9:16"}],
    "blender": [{"job": "blender_jobs/s07.md", "frames": "assets/codex_battery", "count": 210}]}
   ```
2. Point scenes at them: `html:image_kenburns` with `params.src`, or `html:image_seq` with
   `params.seq = {dir, count, ext, pad, fps}` for Blender frames.
3. Run:
   ```
   .venv/bin/python -m tools.ai_bridge.make_assets explainers/<id> --build
   ```
   It makes only missing or changed assets (a `.recipe` stamp per asset), builds the video, and writes
   `videos/<id>_preview.mp4` (720p, a few MB) for phones.
4. Health and quotas: `python -m tools.ai_bridge.make_assets --status`.

Image provider `auto` = Antigravity Gemini first, then Codex image generation when Gemini is out of quota.
Codex saves every image in `~/.codex/generated_images/` even when it stops early; the script recovers it from there.

## Single steps
| Step | Command |
|---|---|
| One Gemini image | `tools/ai_bridge/gemini_image.sh explainers/<id>/assets/s03.png "<prompt>"` |
| One Blender job via Codex | `tools/ai_bridge/codex_blender.sh explainers/<id>/blender_jobs/s04.md` |
| Rules Codex follows in Blender | `codex/BLENDER_INSTRUCTIONS.md` (job template at the bottom) |

## Setup (done 2026-12-14 on the Mac mini)
- Antigravity CLI `~/.gemini/bin/agy`, signed in. Weekly Gemini quota is shared with the IDE (`agy usage`).
- Codex CLI `/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex`, ChatGPT sign-in, its own usage limit.
  `codex mcp add blender …` registered rust-blender-mcp (exec `guarded`); backup `~/.codex/config.toml.bak-*`.
  `codex exec` must get `</dev/null`, or it waits on stdin forever.
- Blender 5.2.5 at `~/Applications/Blender.app` with the bridge extension (`rust-blender-mcp doctor`).
- `node`/`npm`/`gemini` CLI fail because Homebrew's node 26.3.1 wants llhttp 9.4. Workaround without installing:
  `DYLD_LIBRARY_PATH=/opt/homebrew/Cellar/llhttp/9.4.2/lib gemini …`. Real fix: `brew upgrade node`.
  (The gemini CLI is set to API-key auth, which is paid; the pipeline uses `agy` instead.)

## Rules
- No Marathi text inside generated images or Blender. Text goes in captions / `ost`.
- AI images or renders showing realistic scenes need YouTube's altered/synthetic disclosure; say so in the description.
- Codex builds look-dev scenes in the live app; headless `bpy` stays the pipeline's own 3D renderer (ADR 0009).
- Large frame folders stay out of git; their `blender_jobs/*.md` regenerate them.
- Video generation (Veo) is not exposed by `agy`; it stays a manual step in the Gemini app / Flow.
