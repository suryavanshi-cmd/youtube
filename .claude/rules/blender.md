---
paths:
  - "explainer/blender/**"
---
# Blender templates (bpy, Blender 4.2–5.x)

- Module contract: `build(ctx)` once, `update(ctx, t)` every frame; store handles in `ctx.state`.
- Use `explainer/blender/lib.py` helpers; never touch fcurves/keyframes or `scene.node_tree` directly.
- Portrait 1080×1920 camera, lens 30–40 mm; emission 1–8 (bloom is automatic); Latin/digit text only.
- Test half-res: `python -m explainer still explainers/<id> --scene N --t 2`; headless without GPU:
  `MX_BLENDER_ENGINE=cycles`. Budget ≈ 1.5 s/frame full-res on the owner's Mac.
