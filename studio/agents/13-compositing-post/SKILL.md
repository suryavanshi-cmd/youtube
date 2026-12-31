---
name: studio-13-compositing-post
description: >-
  Compositing, Color Grading, Film Grain, Vignette, Depth Polish & Finishing
  for Good Teacher. Activate when applying pro FFmpeg color grades, subtle 35mm
  film grain, micro-sharpening, vignette framing, or unifying Three.js and
  Blender clips into one seamless look.
---

# Department 13 — Compositing & Post-Production

## Consolidated Roles (14)
Compositing Supervisor · Compositor · Digital Compositor · Rotoscoping Artist · Paint Artist · Matchmove Artist · Depth Compositing Artist · Colorist · Color Grading Artist · Digital Intermediate Artist · Film Grain Specialist · Motion Blur Specialist · Visual Cleanup Artist · Post-Production Supervisor

## Core Studio Mission
Glue hybrid Three.js WebGL, Blender EEVEE NPR, and motion-graphics scenes into one cohesive theatrical finish so no cut feels mismatched.

## Pro Finishing Presets (`explainer/pro_edit.py` + `studio/scripts/ffmpeg_pro_edit.sh`)
- **`good_teacher_cinematic`:** Warm amber highlights + deep obsidian-teal shadows (`colorbalance`), `contrast=1.06`, `saturation=1.10`, subtle 35mm grain (`noise=alls=4`), crisp outline pop (`unsharp=5:5:0.45`), subtle `PI/6` vignette.
- **`good_teacher_museum_warm`:** Bright tactile museum cream grade (10x Little Bit Better) with gentle warmth and fine paper-like grain.
- **`arcane_dramatic`:** High-contrast dramatic teal/gold look for intense paradox hooks.

## Commands
```bash
# Preview the FFmpeg filtergraph
python -m explainer.pro_edit filter --preset good_teacher_cinematic

# Apply full pro finishing & verify loudness
./studio/scripts/ffmpeg_pro_edit.sh videos/<id>.mp4 videos/<id>_pro.mp4 good_teacher_cinematic
```
