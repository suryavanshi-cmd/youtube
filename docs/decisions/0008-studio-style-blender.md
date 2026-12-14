# 0008 — "studio" style: realistic Blender scenes inside the existing pipeline

Status: accepted · Date: 2026-12-10

## Context and problem
The owner wants a realistic, product-photography look (real materials, soft light, glass, metal) for parts of
Marathi Sense videos, generated in code and reusable across channels. It must not create a parallel pipeline,
must keep Marathi text out of Blender (ADR 0002), and must keep neon, cartoon and archive videos unchanged.

## Options
1. A new `theme.style` that switches every scene to Blender → slow (≈0.7–4 s per frame), and canvas templates
   (tables, lists, Marathi labels) have no 3D equivalent yet.
2. **Per-scene: `engine: "blender"` + `studio_*` templates sharing `explainer/blender/studio.py`** (seamless light
   backdrop that matches cartoon paper, AgX, three soft area lights, PBR materials, DOF, cinematic orbit/push-in).
   Mix with any html style; Marathi stays in `ost` and karaoke captions.
3. A separate Blender project per video edited by hand (or via Blender MCP) → not reproducible, no cache.

## Decision outcome
Option 2. Render quality is a profile (`MX_RENDER_PROFILE=draft|preview|final`), not a brief field, so the same
brief renders fast for review and slow for publishing. Blender scene renders are content-addressed
(`blender_engine.scene_key`) and written atomically, so only changed scenes re-render.
Blender MCP (`ahujasid/mcp-for-blender`, GPL-3.0) is for interactive look-development only; production stays
headless `bpy` (pip `bpy==5.2.*`, Blender 5.2 LTS).

## Consequences
+ Any brief can drop a realistic scene between canvas scenes; cartoon captions and music are unchanged.
+ Changing one scene's params re-renders only that scene.
− No presenter (Gappu) in studio scenes; photoreal humans (MPFB2), viseme lip-sync and motion blur are pending
  (docs/styles/STUDIO_STYLE.md).
− `final` profile (EEVEE ray tracing) costs about 4–6 s per 1080×1920 frame on the M4 Mac mini.

## Confirmation
`tests/test_studio_style.py`: templates registered, briefs validate (Latin-only Blender params), scene cache
re-renders only changed scenes and survives a foreign overwrite, truth tables, one frame of every studio template
renders under bpy 5.2.5. Benchmark `explainers/studio-benchmark-15s`; regression `gpu-deep-dive` (2026-12-10).
