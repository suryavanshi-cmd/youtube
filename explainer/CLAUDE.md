# explainer/

- Fast loop: change code → `python -m explainer still explainers/<id> --scene N --t <s>` → Read the PNG → tests.
- `timing.json` drives everything (html, Blender, captions, mix). Change the timing contract only with
  `specs/001-audio-sync` and update `docs/ALGORITHMS.md` §3–5.
- Brief schema changes must stay backward compatible (new fields with defaults); all `explainers/*/brief.json` must still validate.
- `html/runtime.js` is shared by every template: after editing it, render a still from a neon brief (`zero-to-ai`)
  and a cartoon brief (`fastest-cpu-gpu-2026`).
- Blender templates: `build(ctx)` once, `update(ctx, t)` per frame. No keyframe/fcurve API (it differs across 4.x and 5.x).
- Headless Blender without a GPU: `MX_BLENDER_ENGINE=cycles`; quick check `MX_BLENDER_STRIDE=6` with `--draft`.
