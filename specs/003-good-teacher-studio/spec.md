# Spec 003 — Good Teacher 10x 3D Animation Studio

## Context
Launch the **Good Teacher** YouTube channel (`good_teacher`, credentials to be added later, disabled by default) with a 10x stylized 3D NPR character & metaphor visual identity inspired by `@littlebitbetter7` ("Little Bit Better"), combining Three.js WebGL 3D, Blender 5.2 NPR 3D, `Bndrwe/bob` `.pipe` prop modeling, `TelegramMessenger/TinyASR` word-level alignment, xQcow1-style high-velocity prompting, pro-level hook editing, and a unified 20-department agent/skill studio.

## Acceptance Criteria

- **AC-1** Given `factory/channels.json`, when loaded by the factory and brief validator, then channel `good_teacher` exists with `enabled: false`, `secret_prefix: "GOOD_TEACHER"`, and `platforms: ["youtube", "instagram"]`.
- **AC-2** Given the new 3D JS template `html:three_good_teacher`, when registered in `explainer/templates.py` and `explainer/html/templates/index.json`, then it renders deterministic, pure-function-of-time 3D scenes with stylized Professor Nova & Learner characters and metaphor stages (no `Date.now()` or `Math.random()`).
- **AC-3** Given the new 3D Blender templates `blender:gt_mentor_stage` and `blender:gt_metaphor_3d`, when executed through `explainer/blender/render_scene.py` on `bpy` 5.2+, then each renders crisp stylized NPR frames with Latin-only params and deterministic animation.
- **AC-4** Given `explainer/bob_bridge.py` and `studio/assets/bob_pipes/*.pipe`, when checking/validating `.pipe` props, then the bridge exposes topology checks, GLB export, and path-traced rendering via `bndrwe/bob` with graceful degradation when the binary is not yet installed.
- **AC-5** Given `explainer/tinyasr_align.py` wired into `explainer/tts.py`, when aligning TTS WAVs or voice-first director memos with `TelegramMessenger/TinyASR`, then word-level timestamps map deterministically onto display tokens with fallback to HTTP aligner or grapheme estimation when offline.
- **AC-6** Given `explainer/pro_edit.py`, when auditing and finishing a Good Teacher brief, then 0–3s hooks, mid-video re-hooks, SFX cues, and FFmpeg color-grading/grain/vignette filtergraphs pass deterministic validation and achieve `retention_score >= 95`.
- **AC-7** Given the unified studio folder `studio/` and `.agents/skills.json`, when queried by `studio/orchestrator.py` or agent discovery, then all 20 department `SKILL.md` files (covering all 200+ studio roles) are auto-discoverable on demand and only required departments activate for any task.
