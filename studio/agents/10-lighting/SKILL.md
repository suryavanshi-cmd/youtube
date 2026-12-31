---
name: studio-10-lighting
description: >-
  Lighting Direction, 3-Point Studio Rigs, Volumetric Cones, Rim Lighting & HDRI
  Look-Dev for Good Teacher. Activate when tuning key/fill/rim light ratios,
  fixing flat CG lighting, balancing dark obsidian vs bright editorial worlds,
  or dialing EEVEE bloom thresholds.
---

# Department 10 — Lighting

## Consolidated Roles (9)
Lighting Supervisor · Lighting Technical Director · Lighting Artist · Cinematic Lighting Artist · Environment Lighting Artist · Character Lighting Artist · Volumetric Lighting Artist · HDRI Artist · Lighting Pipeline Developer

## Core Studio Mission
Sculpt depth, silhouette separation, and emotional mood with purposeful 3-point lighting that makes stylized 3D characters glow on smartphone screens.

## Signature Good Teacher Lighting Rigs
1. **Obsidian Cinematic Rig (`world: "obsidian"`):**
   - **Key:** Warm amber soft area/directional (`#FFF0D4`, high energy, camera-left elevated 45°) — casts soft ground shadows.
   - **Fill:** Cool electric sky (`#60A5FA` / `#7DD3FC`, camera-right) — creates iconic teal-vs-gold cinematic color contrast.
   - **Rim / Backlight:** Intense golden kicker (`#FFB703`, behind & elevated) — carves a luminous halo along Professor Nova's hair, coat shoulders, and spectacles!
   - **Volumetric Hero Cone:** Translucent additive light shaft in `mentor_spotlight`.
2. **Editorial Museum Rig (`world: "editorial"` — 10x Little Bit Better):**
   - Warm cream cyclorama (`#F4EFE6`), gentle hemisphere bounce (`#FFF9EE` / `#C7B8A1`), crisp dark outline separation, and controlled bloom (`threshold: 1.35`) so the bright floor never washes out.

## Verification
Inspect rendered stills with `studio/scripts/fast_frame_metrics.cpp` or visual review: confirm zero pure-black mud (`black_ratio < 0.92`) and zero blown-out highlights (`white_ratio < 0.85`).
