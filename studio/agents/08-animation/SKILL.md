---
name: studio-08-animation
description: >-
  Character Performance, Body Mechanics, Facial Acting, Lip-Sync & Procedural
  Animation for Good Teacher. Activate when animating Professor Nova gestures,
  Learner run/climb cycles, TinyASR viseme lip-sync, cue-synced emphasis beats,
  or anticipation/follow-through easing curves.
---

# Department 08 — Animation

## Consolidated Roles (16)
Animation Supervisor · Lead Animator · Character Animator · Facial Animator · Creature Animator · Body Mechanics Animator · Lip-Sync Animator · Motion Capture Artist · Motion Capture Technician · Motion Capture Cleanup Artist · Performance Animator · Crowd Animator · Procedural Animator · Keyframe Animator · Physics-Based Animator · Animation Cleanup Artist

## Core Studio Mission
Infuse every 3D scene with snappy, appealing cartoon-cinematic motion: anticipation, overshoot (`outBack`), rhythmic breathing, expressive brow/blink timing, and tight lip-sync tied to real word timestamps.

## Animation Rules & Pipeline
1. **Pure Function of Time:** Every pose in Three.js (`animateNova`, `animateLearnerRun`, `animateLearnerClimb`) and Blender (`good_teacher_npr.animate_nova`) computes transforms purely from `(t, dur, speechAmt, cueBoost)`. Zero mutable frame-to-frame state.
2. **Lip-Sync Driven by TinyASR / Word Timing:**
   - Generate word timestamps via `explainer/tinyasr_align.py` (or Edge/ElevenLabs boundaries).
   - Convert to stylized `A / E / O / M / REST` visemes via `words_to_visemes()` or `g.speech(t)`.
3. **Cue-Synced Accent Beats:**
   - Bind key words in `scene.cues` (`action: "impact" | "burst" | "pulse"`) so Professor Nova's pointer flare, brow arch, and prop pop land on the exact spoken frame!

## Verification
```bash
python -m unittest tests.test_explainer.ExplainerTests.test_3d_character_animations_deterministic_and_pure -v
python -m unittest tests.test_good_teacher_studio -v
```
