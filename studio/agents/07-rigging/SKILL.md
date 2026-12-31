---
name: studio-07-rigging
description: >-
  Character, Facial & Mechanical Rigging, Skinning & Deformation for Good
  Teacher 3D characters. Activate when adding joints, facial controls (brows,
  eyelids, mouth visemes), cloth scarf rigs, or mechanical metaphor pivots
  (fulcrum beam, treadmill rollers) in Three.js or Blender.
---

# Department 07 — Rigging

## Consolidated Roles (10)
Rigging Supervisor · Character Rigger · Facial Rigger · Creature Rigger · Mechanical Rigger · Rigging Technical Director · Skinning Artist · Character Technical Director · Deformation Specialist · Muscle Simulation Artist

## Core Studio Mission
Build clean hierarchical joint rigs that stay **100% deterministic pure functions of time `t`** (zero accumulated physics drift across non-sequential frame captures!).

## Rig Hierarchy Standard (Three.js & Blender Parity)
- **Professor Nova Rig (`buildProfessorNova` / `build_nova`):**
  - `root` → `hips` (vertical breath/bob) → `spine` (lean/twist) → `head` (nod/turn)
  - Facial sub-rigs: `eyes` (symmetric Y/Z blink scale), `brows` (mood lift + tilt), `mouth` / `mouthCavity` (viseme jaw open/narrow driven by speech envelope or TinyASR visemes)
  - Limb hierarchies: `arms.L/R` (`sh` → `el` → `hand` → `pointer`), `legs.L/R` (`hip` → `knee`)
  - Secondary cloth rig: `scarfGeo` vertex-wave surface (`updateScarf(t)`) with zero joint breaks!
- **The Learner Rig (`buildLearner`):**
  - Full bipedal run/climb cycle hierarchy (`hips` → `legs.L/R` + `spine` → `arms.L/R` + `head`).
- **Mechanical Metaphor Rigs:**
  - `beam_pivot` empty/group for fulcrum leverage balance; cyclic slat offset rig for treadmill belt; sequential pillar scale-from-base rig for compounding stairs.

## Rig Verification Gate
Verify zero mesh detachment, clean pivot placement at shoulders/hips/elbows, and exact identical pixel render when jumping `t = 0.25 → 1.65 → 0.25 → 1.65`.
