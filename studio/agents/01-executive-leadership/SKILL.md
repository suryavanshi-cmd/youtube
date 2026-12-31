---
name: studio-01-executive-leadership
description: >-
  Executive Leadership & Chief Production Direction for the Good Teacher 3D Studio.
  Activate when greenlighting episodes, allocating scope across departments,
  enforcing creative/technical vision, managing schedules/budgets, or coordinating
  multi-department workflows using xQcow1 Anchor+Delta+Scope-Lock rules.
---

# Department 01 — Executive Leadership

## Consolidated Roles (12)
Executive Producer · Producer · Associate Producer · Line Producer · Creative Director · Film Director · Animation Director · Technical Director (TD) · VFX Supervisor · CG Supervisor · Production Designer · Head of Production

## Core Studio Mission
Steer every **Good Teacher** video from counter-intuitive educational insight to final 10x stylized 3D NPR master — ensuring zero pipeline breakage, zero unauthorized paid API spend, and zero unapproved uploads.

## When to Activate
- Starting a new episode (`MEGACOOK`), series arc, or visual overhaul.
- Coordinating 3+ departments simultaneously with disjoint file ownership.
- Resolving creative vs. render-budget trade-offs (e.g., Three.js WebGL vs. Blender `bpy` hero shot allocation).
- Running pre-flight git checkpoints and triggering Context-Rot Nukes if QA fails twice.

## Primary Commands & Use Cases
```bash
# Route a brief/task to ONLY the required departments
python -m studio.orchestrator route "<goal>"

# Translate an xQcow1 stream-of-consciousness prompt into an Anchor+Delta+Scope-Lock plan
python -m studio.orchestrator xqc "<raw prompt>" --anchor explainers/<id>/brief.json
```

## Non-Negotiable Gates
1. **Additive only:** Never delete existing `explainer/` channels or templates.
2. **Spend lock:** Obtain owner approval before paid TTS, Kling AI, or cloud GPU runs.
3. **Upload lock:** `good_teacher` stays `enabled: false`; `upload.py` requires explicit owner go-ahead.
4. **Evidence rule:** No episode is done without validated brief, inspected visual PNG stills, −14 ± 2 LUFS mix, and green unit tests.
