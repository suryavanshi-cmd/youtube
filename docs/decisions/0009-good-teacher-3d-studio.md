# ADR 0009 — Good Teacher 3D Studio, BOB, TinyASR & 20-Department Agent Architecture

## Context
The new **Good Teacher** YouTube channel adapts high-retention educational visual storytelling (counter-intuitive hooks, visual metaphors, clear mental models — inspired by `@littlebitbetter7`) into a 10x stylized 3D NPR cinematic pipeline using both Three.js WebGL and Blender `bpy`, augmented by `Bndrwe/bob` (`.pipe` 3D prop DSL), `TelegramMessenger/TinyASR` (local INT4 Zipformer ASR with word timestamps), xQcow1-style high-velocity prompting, and a consolidated 20-department agent/skill hierarchy.

## Decision
1. **Strictly additive architecture:** Keep all existing `explainer/` channels, templates, hooks, and tests untouched.
2. **Dual 3D engines + BOB asset bridge:**
   - Real-time stylized 3D WebGL (`html:three_good_teacher`) for fast 30/60fps expressive characters + kinetic metaphors.
   - Stylized Blender NPR (`blender:gt_mentor_stage`, `blender:gt_metaphor_3d` + `explainer/blender/good_teacher_npr.py`) for cinematic depth-of-field hero shots with Fresnel rim highlights and Solidify ink outlines.
   - `Bndrwe/bob` bridge (`explainer/bob_bridge.py`) + `.pipe` prop scripts (`studio/assets/bob_pipes/`) for ~1ms topology-verified `.glb` prop generation.
3. **Local word-level alignment via TinyASR:** Add `explainer/tinyasr_align.py` hooked into `explainer/tts.py` (`forced_align`) so any TTS provider (Sarvam, Google Chirp 3 HD, Edge, ElevenLabs, local recording) can obtain exact word timestamps locally (~38 MiB INT4 Zipformer, no GPU).
4. **Unified 20-department studio folder (`studio/`):** Store all 20 department skills under `studio/agents/<NN-dept>/SKILL.md`, register `studio/agents` in `.agents/skills.json` for automatic progressive discovery, and route tasks dynamically via `studio/orchestrator.py` using xQcow1-style scope-locked briefs.
5. **Safety unchanged:** Channel `good_teacher` is disabled by default; credentials are supplied later by the owner; `upload.py` is never called automatically.

## Consequences
- Every new episode can seamlessly mix fast 3D Three.js scenes and cinematic Blender 3D NPR shots in one brief.
- Progressive disclosure loads only the department skills required for a task instead of running 200 concurrent agents.
- External binaries (`bob`, `tinyasr`) degrade cleanly when absent so offline builds and CI unit tests remain 100% deterministic.

## Confirmation
Verified by `python -m unittest tests.test_good_teacher_studio -v`, `python -m explainer validate explainers/good-teacher-compound-trap`, visual inspection of rendered Three.js and Blender stills, and full `unittest discover -s tests`.
