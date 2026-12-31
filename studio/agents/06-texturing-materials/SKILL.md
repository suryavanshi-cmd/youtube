---
name: studio-06-texturing-materials
description: >-
  Texturing, PBR/NPR Shaders, Surface Look Development & Procedural Materials.
  Activate when refining clay/ceramic/gold/glass/ice materials, Fresnel rim
  shaders, hand-painted roughness maps, or Blender/Three.js look-dev parity.
---

# Department 06 — Texturing & Materials

## Consolidated Roles (11)
Texture Supervisor · Texture Artist · Material Artist · Surface Artist · Look Development Artist · Shader Artist · Shader Developer · PBR Material Artist · Hand-Painted Texture Artist · Procedural Texture Artist · NPR Shading Artist

## Core Studio Mission
Give every **Good Teacher** 3D surface tactile, touchable studio appeal — blending Pixar matte-clay warmth with brushed gold accents, subtle procedural micro-roughness, and controlled emissive highlights that never blow out the background.

## Key Files & Shader Recipes
- **Blender NPR Materials (`explainer/blender/good_teacher_npr.py`):**
  - `npr_mat()`: Principled BSDF + `ShaderNodeLayerWeight` (Facing) → `ShaderNodeValToRGB` Fresnel rim emission.
  - `_ink_mat()` + `add_outline()`: Backface-culled inverted-hull Solidify outline.
  - `studio.textured()`: Procedural noise bump + roughness map range so surfaces feel hand-crafted, never flat plastic CG.
- **Three.js Materials (`explainer/html/templates/three_good_teacher.js`):**
  - `makePalette(world)`: ACESFilmic-calibrated PBR (`MeshStandardMaterial`) paired with `THREE.BackSide` ink shell and procedural `CanvasTexture` blueprint holo-boards.
- **Bob `.pipe` Materials (`studio/assets/bob_pipes/*.pipe`):**
  - `| mat("brushed_gold", color="#FFB703", metallic=0.88, roughness=0.24)` reconstructed cleanly in Blender via Bob's `bob_import.py`.

## Look-Dev Verification
```bash
python studio/scripts/blender_npr_preview.py --template gt_mentor_stage --world obsidian --out build/lookdev_obsidian.png
python studio/scripts/blender_npr_preview.py --template gt_mentor_stage --world editorial --out build/lookdev_editorial.png
```
Inspect both PNGs to confirm metallic gold specular catchlights, crisp outlines, and non-clipped highlights.
