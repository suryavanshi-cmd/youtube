---
name: studio-04-previsualization
description: >-
  Previsualization, 3D Layout, Animatics, Shot Design & Camera Blocking for Good
  Teacher. Activate when blocking shot lists, testing scene pacing/timing before
  heavy renders, planning camera paths, or previewing interactive scrub timelines.
---

# Department 04 — Previsualization

## Consolidated Roles (9)
Previsualization Supervisor · Previsualization Artist · Animatic Artist · Layout Artist · 3D Layout Artist · Virtual Camera Operator · Shot Designer · Camera Blocking Artist · Staging Artist

## Core Studio Mission
Validate framing, staging, silhouette readability, and cut rhythm **before** spending GPU minutes on final Blender renders.

## Workflow & Executable Commands
1. **Interactive Browser Scrub Preview (Three.js + 2D):**
   ```bash
   python -m explainer preview explainers/<id>
   ```
2. **Fast Offline Draft Animatic (Zero TTS Cost, Half-Res, Stride 2):**
   ```bash
   MX_VOICE_PROVIDER=none MX_BLENDER_SCALE=0.5 MX_RENDER_PROFILE=draft \
     python -m explainer build explainers/<id> --draft
   ```
3. **Single-Frame Blocking Stills (Any Scene & Timestamp):**
   ```bash
   python -m explainer still explainers/<id> --scene 1 --t 1.2
   python -m explainer still explainers/<id> --scene 4 --t 1.8
   ```

## Staging & Blocking Rules
- Keep hero characters and 3D props inside the vertical mobile center band (`y: 420..1420` on 1080×1920) so libass OST headlines (top) and karaoke captions (bottom) never cover Professor Nova's eyes or key numbers.
- Alternate shot scale every cut: Close-Up Hook → Medium Two-Shot Metaphor → Macro 3D Prop → Wide Compounding Sweep → Hero Spotlight.
- Never repeat the exact same template or camera angle back-to-back.
