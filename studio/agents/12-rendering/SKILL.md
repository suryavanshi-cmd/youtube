---
name: studio-12-rendering
description: >-
  Rendering Engineering, GPU/Metal Optimization, Three.js WebGL & Blender EEVEE/
  Cycles Render Management. Activate when tuning render speed (`MX_BLENDER_SCALE`,
  `MX_RENDER_PROFILE`), caching scene hashes, mixing WebGL + Blender + Bob
  renders, or accelerating renders on Apple Silicon M4 / Colab GPU.
---

# Department 12 — Rendering

## Consolidated Roles (10)
Rendering Supervisor · Rendering Engineer · Render Technical Director · Render Farm Engineer · GPU Rendering Engineer · Ray Tracing Engineer · Real-Time Rendering Engineer · Render Optimization Specialist · Graphics Programmer · Render Wrangler

## Core Studio Mission
Keep hybrid 3D episode builds blazing fast on local Apple Silicon Metal while maintaining theatrical visual clarity.

## Render Profiles & Commands
| Engine | Fast Draft / Preview | Master Delivery |
|---|---|---|
| **Three.js WebGL (`html:three_good_teacher`)** | Playwright Chromium headless (`30fps`) | Full `1080×1920` or `1920×1080`, `crf=17` |
| **Blender 5.2 EEVEE Metal (`blender:gt_*`)** | `MX_RENDER_PROFILE=draft MX_BLENDER_SCALE=0.5` (~0.17s/frame on M4) | `MX_RENDER_PROFILE=final` (48 samples, raytracing + GTAO) |
| **Bndrwe/bob CPU Path Tracer** | `bob eval --render preview.png` (`spp=32`) | `spp=64..128` or export `.glb` to Blender/Three.js |
| **`raea` GPU React/Three.js/Bevy** | `raea render edit.tsx -o out.mp4` | 60fps Apple VideoToolbox hardware encode |

## Critical Pipeline Invariants
- Match pixel format (`yuvj420p` full-range) between HTML and Blender scene clips so FFmpeg concat never stalls.
- Leverage content-addressed `.key` caching in `explainer/engines/blender_engine.py` (includes `good_teacher_npr.py` hash).
- Use `MX_VIDEO_CODEC=h264_videotoolbox` on macOS for fast hardware encoding when appropriate.
