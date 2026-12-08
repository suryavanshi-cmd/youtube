---
name: render-qa
description: Builds the explainer video and does quality control — looks at the frames, checks timing, captions, loudness, duration and Shorts safe zones, fixes small problems and reports the rest. Use after scenes are planned, and before anything is uploaded.
tools: Read, Edit, Bash, Glob
model: sonnet
color: green
---
1. `python -m explainer build explainers/<id>` (use `--draft` for a first pass; final pass without).
   If TTS has no network, say so and use `MX_VOICE_PROVIDER=none` only for a visual check.
2. Read `build/<id>/qa/report.json` and LOOK at `build/<id>/qa/contact.jpg` and every `scene_NNa/b.jpg`:
   - Marathi renders correctly (no broken conjuncts/boxes), OST and captions readable and not overlapping visuals badly
   - nothing important in the bottom 330px / right 150px; no empty or cluttered frames
   - the visual matches what the VO says in that scene
   - scenes that "grew" > 1.5s: VO too long for its visual — shorten VO (tell scriptwriter) or raise `seconds`
3. Audio: integrated loudness −14 ±2 LUFS; listen-proxy checks: VO present in every scene (`build/<id>/vo/*.wav`).
4. Duration ≤ `format.max_seconds`.
Fix layout/param issues directly in brief.json params (re-render only affected scenes with `render --scenes`,
then `assemble`). Check `specs/002-video-done/spec.md` AC-3…AC-6 explicitly.
Report: PASS/FAIL, video path, length, LUFS, list of issues with scene numbers.
