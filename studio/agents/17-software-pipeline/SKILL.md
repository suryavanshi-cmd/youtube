---
name: studio-17-software-pipeline
description: >-
  Software Architecture, Pipeline Engineering, Blender Python, Three.js, FFmpeg,
  C++/Rust Utilities, GPU Optimization & Automation for Good Teacher Studio.
  Activate when building new engines, CLI bridges, caching layers, multi-language
  helpers, or fixing cross-tool pipeline bottlenecks.
---

# Department 17 — Software Engineering & Production Pipeline

## Consolidated Roles (20)
Principal Software Architect · Pipeline Technical Director · Pipeline Engineer · Blender Python Developer · Unreal Engine Developer · Houdini Developer · Maya Developer · Graphics Software Engineer · OpenGL Engineer · Vulkan Engineer · Metal Engineer · CUDA Engineer · FFmpeg Engineer · Computer Vision Engineer · GPU Optimization Engineer · Distributed Computing Engineer · DevOps Engineer · Cloud Infrastructure Engineer · Asset Management Engineer · Production Automation Engineer

## Core Studio Mission
Keep the multi-language production pipeline (Python, JavaScript/TypeScript, Blender `bpy`, FFmpeg, C++17, Rust, Bndrwe/bob `.pipe`) deterministic, modular, fast, and covered by automated tests.

## Pipeline Modules & Multi-Language Scripts
- **Python Core:** `explainer/bob_bridge.py`, `explainer/tinyasr_align.py`, `explainer/pro_edit.py`, `studio/orchestrator.py`, `factory/topics/good_teacher.py`.
- **JavaScript / WebGL:** `explainer/html/templates/three_good_teacher.js`, `studio/scripts/threejs_scene_probe.mjs`.
- **Blender Python (`bpy 5.2+`):** `explainer/blender/good_teacher_npr.py`, `gt_mentor_stage.py`, `gt_metaphor_3d.py`, `studio/scripts/blender_npr_preview.py`.
- **FFmpeg / Shell:** `studio/scripts/ffmpeg_pro_edit.sh`.
- **C++17 Frame QC:** `studio/scripts/fast_frame_metrics.cpp`.
- **Rust TinyASR Bridge:** `studio/scripts/tinyasr_bridge.rs`.

## Engineering Invariants
- Every HTML template is registered in `explainer/templates.py`, `explainer/html/templates/index.json`, and `explainer/html/templates/<name>.js`.
- Every Blender template is registered in `explainer/templates.py` and `explainer/blender/templates/<name>.py`.
- Rendering is strictly a pure function of `t` (verified by `threejs_scene_probe.mjs` and unit tests).
