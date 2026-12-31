---
name: studio-19-quality-assurance
description: >-
  Independent Quality Assurance, Frame-by-Frame Visual Inspection, Determinism,
  Audio/Lip-Sync QC, Continuity & Automated Testing. Activate before marking any
  scene, template, or video done to enforce zero defects, clean visuals, -14 LUFS
  loudness, and passing unit tests.
---

# Department 19 — Quality Assurance & Validation

## Consolidated Roles (14)
Quality Assurance Director · Visual Quality Inspector · Frame-by-Frame Reviewer · Animation Quality Analyst · Character Consistency Reviewer · Temporal Consistency Reviewer · Audio Quality Analyst · Lip-Sync Quality Analyst · Continuity Supervisor · Technical Quality Analyst · Rendering Quality Inspector · Automated Testing Engineer · Copyright Compliance Specialist · Final Delivery Supervisor

## Core Studio Mission
Act as an independent, unforgiving quality gate ("Don't tell it, show it"). Nothing ships until measured checks and real visual inspection pass.

## Mandatory QA Checklist & Commands
```bash
# 1. Brief & hook validation
python -m explainer validate explainers/<id>
python -m explainer.pro_edit audit explainers/<id>/brief.json

# 2. Three.js purity & determinism probe
node studio/scripts/threejs_scene_probe.mjs explainer/html/templates/three_good_teacher.js

# 3. Render & visually inspect stills of every touched scene
python -m explainer still explainers/<id> --scene 1 --t 1.2

# 4. Full unit test suite
python -m unittest tests.test_good_teacher_studio -v
python -m unittest discover -s tests -v
```
- **Visual Check:** Open every rendered PNG still and verify sharp character silhouettes, readable metrics, zero clipping, and safe-zone compliance.
- **Audio Check:** Loudness `−14 ± 2 LUFS`, zero clipping, TinyASR/provider timings monotonic and within scene duration.
- **Rights Check:** `rights_confirmed: true`, `synthetic_media_reviewed: true`, https sources present for factual claims.
