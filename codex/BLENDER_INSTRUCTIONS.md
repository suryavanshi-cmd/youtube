# Codex → Blender: standing instructions

You are building or animating a 3D scene for a **Marathi explainer Short (9:16)** in the owner's running Blender
app. You reach Blender only through the `blender` MCP server (rust-blender-mcp, exec policy `guarded`).
These rules apply to every job; the job text at the end says what to build.

## Canvas
- Output 1080×1920 (9:16), 30 fps. Set `scene.render.resolution_x/y` and `fps` first.
- Keep the subject inside the Shorts safe zone: nothing important in the top 250 px or bottom 420 px.
- Duration comes from the job (seconds × 30 frames). Frame 1 = scene start.

## Style
- Look: clean studio product shots. Dark or paper backdrop as the job says, soft area key + rim light,
  one accent colour (default `#E63946` red), filmic view transform, EEVEE for previews.
- Motion: ease-in/out keyframes (Bezier), one main move per scene, no constant spinning.
  A short settle at the end so the cut lands.
- Name every object, material and collection in English (`Battery_Body`, `Mat_Glow`), grouped in a collection
  named after the job id.

## Hard limits
- **No Devanagari / Marathi text in Blender** (it cannot shape it). Latin, digits and symbols (`80%`) only.
  Marathi words go in the video captions, not in 3D.
- Images from Gemini: load them only from the path the job gives (`explainers/<id>/assets/…` or `build/…`),
  as image textures or a backdrop plane. Do not download anything from the internet.
- Do not delete the user's existing objects outside your job collection. Do not change Preferences or add-ons.
- Write files only under the job's output folder. Never touch `.env*`, `client_secret*`, `token*`, `upload.py`.
- No uploads, no paid APIs.

## Deliver
1. Save the scene to `<out>/scene.blend`.
2. Render 3 preview stills (first, middle, last frame) with EEVEE at 50 % resolution to `<out>/still_###.png`.
3. Only if the job says `render: full`, render the animation as PNG frames to `<out>/frames/` (EEVEE, 100 %).
4. Reply with: what you built (5 lines max), the file paths, and anything you could not do.

## Job template (copy into `explainers/<id>/blender_jobs/<scene>.md`)

```
id: <video id>            # e.g. phone-battery-80
scene: <n>                # scene number in brief.json
out: build/<id>/codex_blender/scene_<n>
seconds: 6
backdrop: dark | paper | <path to Gemini image>
render: stills | full
build:
  - what objects to make
  - how they move, with timings in seconds
  - camera framing
```
