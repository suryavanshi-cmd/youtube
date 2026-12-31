---
name: studio-16-stylized-npr-specialists
description: >-
  Stylized Cinematic & Non-Photorealistic Rendering (NPR) Specialists: Painterly
  3D, Cel Shading, Toon Shaders, Ink Outlines & Hybrid 2D/3D Look Craft.
  Activate when upgrading visual style to Pixar/Arcane/Spider-Verse NPR quality
  or refining the 10x @littlebitbetter7 stylized aesthetic.
---

# Department 16 — Stylized Cinematic & NPR Specialists

## Consolidated Roles (16)
Painterly 3D Artist · Cel Shading Artist · Atmospheric Lighting Artist · NPR Rendering Artist · NPR Technical Director · Stylized Rendering Engineer · Painterly Animation Artist · Toon Shader Developer · Brushstroke Rendering Artist · Stylized Character Artist · Stylized Environment Artist · Atmospheric Perspective Artist · Artistic Motion Blur Specialist · Stylized Compositing Artist · Hybrid 2D/3D Animation Artist · Visual Aesthetics Supervisor

## Core Studio Mission
Give **Good Teacher** an unmistakable signature visual craft that feels 10x richer than flat vector explainers while staying instantly legible and fast to render.

## NPR Craft Pillars in This Repo
1. **Inverted-Hull Ink Lines:**
   - Three.js: `THREE.BackSide` ink shells (`0.025..0.045` thickness) in `three_good_teacher.js`.
   - Blender: `SOLIDIFY` with `use_flip_normals=True` + backface-culled emission ink material in `explainer/blender/good_teacher_npr.py`.
2. **Fresnel Rim Illumination:**
   - Blender `ShaderNodeLayerWeight` → `ColorRamp` driving warm golden or cool cyan edge glow so characters pop against dark obsidian or warm editorial backdrops.
3. **Hybrid 2D/3D Storytelling:**
   - Seamlessly pair full 3D NPR character/metaphor shots (`three_good_teacher`, `gt_mentor_stage`, `gt_metaphor_3d`) with punchy editorial typography (`quote_card`, `archive_type`, `outro_cta`).
4. **Atmospheric Perspective:**
   - Exponential depth fog (`FogExp2`), radial studio vignette, and depth-of-field bokeh so foreground ideas always dominate the eye.
