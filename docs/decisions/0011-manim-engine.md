# 0011 — Manim as a third scene engine for code and process animation

Status: accepted · Date: 2026-12-14

## Context and problem
Technical episodes (शून्य ते AI) explain processes: formulas, loops, memory layouts, schedulers. The owner asked
to integrate "code and animation software" so each part shows the mechanism clearly. Canvas templates are
hand-positioned and slow to write for precise diagrams; Blender cannot shape Devanagari (ADR 0002).

## Options
1. More canvas (`html`) templates → every diagram written by hand in JS; no code highlighting.
2. **Manim Community as `engine: "manim"`, run in its own venv as a subprocess**, sharing the cartoon theme.
3. Motion Canvas (TypeScript) → a second Node renderer and toolchain, no Python reuse.

## Decision outcome
Option 2. Manim has Pygments code rendering, exact geometry and Pango text (Devanagari shapes correctly).
It runs isolated (`.venv-manim`, `$MX_MANIM_PYTHON`) so the main venv stays small. Scenes get the same
timing contract (seconds, words, cues) as html/Blender, are content-addressed (`manim_engine.scene_key`) and
normalised to the brief's size, fps, exact frame count and full-range yuvj420p before assembly.

## Consequences
+ Real code can run on screen step by step (`code_trace`), synced to spoken words.
+ Mixed with html and Blender scenes in one brief; captions and music unchanged.
− Needs cairo/pango system libraries; the cloud daily workflow does not install them yet.
− About 1–3 minutes per 15 s scene at full size on the M4 Mac mini; `--draft` renders at half size.

## Confirmation
`tests/test_manim_engine.py` (registry, no randomness, brief validation, batching plan maths, normalisation to
the exact frame count, cache reuse, a real still when Manim is installed). First use:
`explainers/zero-to-ai-12-inference-engines` (6 Manim scenes).
