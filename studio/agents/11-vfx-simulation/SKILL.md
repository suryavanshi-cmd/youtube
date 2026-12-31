---
name: studio-11-vfx-simulation
description: >-
  Visual Effects, Particles, Shatter Destruction, Cloth Wave, Water/Ice &
  Atmospheric Simulation for Good Teacher. Activate when adding deterministic
  idea motes, myth-cube shatter bursts, scarf cloth waves, translucent water/ice
  planes, or volumetric dust/atmosphere in Three.js or Blender.
---

# Department 11 — Visual Effects & Simulation

## Consolidated Roles (17)
VFX Director · FX Supervisor · FX Technical Director · FX Artist · Particle Effects Artist · Fluid Simulation Artist · Fire and Smoke Simulation Artist · Destruction Artist · Cloth Simulation Artist · Hair Simulation Artist · Grooming Artist · Water Simulation Artist · Weather Effects Artist · Atmospheric Effects Artist · Crowd Simulation Artist · Physics Simulation Engineer · Procedural Effects Artist

## Core Studio Mission
Deliver high-impact, **deterministic** visual effects that amplify educational metaphors without breaking frame-exact reproducibility.

## Deterministic FX Toolkit (Pure Functions of `t`)
- **Myth Shatter Destruction (`hook_paradox`):** 18 seeded crimson/gold fragments bursting radially around a radiant cyan octahedron core via `outBack((t - 0.55) / 0.85)`.
- **Cloth Secondary Motion (`updateScarf`):** Continuous sinusoidal vertex-displaced golden mentor scarf with zero joint gaps.
- **Atmospheric Idea Motes:** 90 seeded additive-blended floating particles drifting upward across depth fog.
- **Water & Iceberg Subsurface (`iceberg_truth` / `gt_metaphor_3d`):** Translucent Fresnel water plane separating bright surface results from glowing submerged systems.
- **Distraction Dispersion (`mind_vault`):** Orbiting red noise cubes shattering outward when focus locks in.

## Rule
Zero unseeded random calls, zero stateful frame-to-frame particle accumulators. Every FX value must compute identically for any random jump to timestamp `t`.
