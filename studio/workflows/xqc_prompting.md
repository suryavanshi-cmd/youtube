# xQcow1 High-Velocity Studio Prompting Protocol

Codifies the viral **xQc ("xQcow1") vibe-coding & multi-agent swarm methodology** (`xqc-prompting`, `xqcstack`, `xqc-cook-mode`) into deterministic, production-safe studio rules for **Good Teacher**.

---

## 1. The Five Core Principles
1. **Talk First, Clean Up Second (Voice-First TinyASR):**
   Speak messy, high-energy creative direction straight into an audio memo (`memo.wav`). Run `TelegramMessenger/TinyASR` locally (`python -m explainer.tinyasr_align transcribe memo.wav --lang en`) and pipe the transcript into `studio/orchestrator.py xqc` to synthesize a structured spec.
2. **Outcome-Only Boundaries:**
   Describe the **visual feeling, retention rhythm, and observable artifact** (e.g., *"0–3s hook must smash the myth cube with a sub-bass thud and whip-zoom into Professor Nova"*) rather than micromanaging low-level lines of shader code.
3. **Multimodal Imitation ("Don't Tell It, Show It"):**
   Every visual edit ends with an actual rendered PNG still (`python -m explainer still ...`) or contact sheet (`python -m explainer qa ...`) inspected directly. Never declare a scene done from code alone.
4. **The Unthrottled-Yet-Scoped Swarm:**
   Activate only the required departments from `studio/agents/` in parallel with **disjoint file ownership** (never let two agents edit the same file concurrently).
5. **10x Ambition, Verified Increments:**
   Aim for Pixar/Arcane-level stylized craft upfront, then gate every step with deterministic tests, purity checks, and loudness/hook audits.

---

## 2. Production Guardrails (Non-Negotiable)
1. **Meta-Prompt Vocabulary Translation:**
   Colloquial direction automatically maps to exact studio parameters:
   - `"more punchy / hook harder"` → `whip: true`, `hook_punch: true`, scene 1 `<= 3.0s`, `sfx: "thud"` on first trigger word, `voice_override: {"rate": "+10%"}`.
   - `"looks flat / boring"` → enable Fresnel rim lighting, Solidify ink outlines, 3-point warm-key/cool-fill/gold-rim, shallow DoF `fstop <= 3.5`, `good_teacher_cinematic` FFmpeg grade + 35mm grain.
   - `"too slow / losing viewers"` → cut avg scene length `<= 4.8s`, inject curiosity bridge every 2nd scene (`"But wait..."`), add `whoosh`/`pop`/`ding` word-synced cues.
   - `"mouth out of sync"` → run `MX_ALIGNER=tinyasr python -m explainer voice explainers/<id>` to generate exact TinyASR word timestamps + visemes.
2. **Anchor + Delta + Scope Lock:**
   Every delegated department brief MUST state:
   - **Anchor:** Exact target file(s) or scene index (e.g., `explainers/good-teacher-compound-trap/brief.json` scene 3).
   - **Delta:** Exact observable change requested.
   - **Scope Lock (Negative Constraint):** Explicit untouched boundaries (e.g., *"Do NOT touch existing Marathi channels, upload.py, or other templates"*).
3. **Pre-Flight Git Checkpoints:**
   Before any multi-department swarm write, capture `git status --short` (and optional `git stash create` snapshot hash) so rollback is instantaneous.
4. **Context-Rot Nukes:**
   If a department loop fails QA twice on the same defect, **kill the poisoned thread**, discard stale assumptions, re-read the canonical `specs/003-good-teacher-studio/spec.md` + `brief.json`, and respawn a clean specialist from the baseline.

---

## 3. Terse Studio Command Verbs
| Verb | Studio Pipeline Action |
|---|---|
| **`MEGACOOK <topic>`** | Full end-to-end Good Teacher episode: Research (02) → Hook Script (02/14) → 3D Scenes (03/05/08/16) → Voice+TinyASR (15) → Render (12) → Pro Grade (13/14) → QA (19) → Package (20). |
| **`SWARM IT <goal>`** | Split across 2–4 disjoint departments in parallel; integrate and verify. |
| **`HOOK IT <brief>`** | Activate Story (02) + Editing (14) + Audio (15) to sharpen 0–3s hook, re-hooks, and SFX cues to `retention_score >= 95`. |
| **`LOOKDEV IT <scene>`** | Activate Art Dir (03) + Lighting (10) + NPR (16) + QA (19); render still and visually inspect. |
| **`BOB IT <prop>`** | Activate 3D Modeling (05) to write/validate a `Bndrwe/bob` `.pipe` prop and export `.glb`. |
| **`SYNC IT <brief>`** | Activate Audio (15) + Animation (08) to align voiceover via `TelegramMessenger/TinyASR` and update visemes/captions. |
| **`QA IT <brief>`** | Activate Independent QA (19): purity check, contact sheet, LUFS −14 ± 2, unit tests. |
