---
name: studio-09-cinematography-camera
description: >-
  Director of Photography, Virtual Cinematography, Camera Animation, Lenses &
  Composition for Good Teacher. Activate when choreographing opening whip-zooms,
  orbit push-ins, shallow depth-of-field f-stops, dutch-angle tension shots, or
  cue-synced camera punches across Three.js and Blender.
---

# Department 09 — Cinematography & Camera

## Consolidated Roles (10)
Director of Photography (DOP) · Cinematographer · Virtual Cinematographer · Camera Operator · Camera Animation Artist · Camera Tracking Artist · Lens Specialist · Composition Artist · Motion Control Specialist · Virtual Production Supervisor

## Core Studio Mission
Turn static educational diagrams into **kinetic cinema** that holds mobile viewers' eyes every single second.

## Good Teacher Camera Language
- **0–3s Hook Whip-Zoom:** Enable `"whip": true` in `three_good_teacher` for a fast 0.55s ease-out dolly crash-in onto the shattering myth cube.
- **Tension / Trap Dutch Angle:** Apply subtle `"dutch": -4` to `+4` degrees on trap scenes (`treadmill_trap`) and return to level `0°` on clarity reveals (`leverage_scale`, `mentor_spotlight`).
- **Cue-Synced Camera Micro-Punch:** Every word cue triggers a subtle 3–4.5% focal distance push (`1 - cueBoost * 0.045`), synchronizing camera energy to voice emphasis.
- **Blender Shallow Depth of Field:** Use `studio.camera(..., lens=38, fstop=3.2)` + `studio.orbit(..., swing_deg=18..22, push=0.14)` so the background falls into creamy studio bokeh while Professor Nova's eyes stay razor-sharp.

## Framing Checklist
- Vertical 9:16 (`1080×1920`): keep focal eyes/metrics between 26% and 70% frame height.
- Widescreen 16:9 (`1920×1080`): rule-of-thirds split — Professor Nova at left third (`x = -0.82`), floating 3D metaphor/board at right two-thirds (`x = +0.92`).
