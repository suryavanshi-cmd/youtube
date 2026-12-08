# Agent Roles, Inputs & Collaboration Map

As of commit `f8f9174`, shared repository rules live in [AGENTS.md](../AGENTS.md), while architecture decisions live in [docs/decisions/](../docs/decisions/README.md) and feature acceptance criteria live in [specs/](../specs/README.md). This document clarifies **what each AI system and the human owner contribute** across `youtube-automation`.

---

## 1. Responsibility & Boundary Matrix

| Actor | Role in `youtube-automation` | Primary Workspace / Docs | Does **Not** Do |
| :--- | :--- | :--- | :--- |
| **Human Owner (Gaurav)** | Chooses topic, approves sources/facts/rights, reviews Marathi pronunciation by ear, supplies API keys or voice recordings, explicitly authorizes uploads (`ADR 0004`) | `.env`, `client_secrets.json`, `token.json`, final Studio publish step | Manual frame compositing or FFmpeg wiring |
| **Antigravity** | End-to-end media execution & runtime verification: Marathi transcript authoring, dual-voice neural TTS + timing fit, custom DSP music/SFX mixing, deterministic 6-worker Playwright HTML-to-MP4 rendering (`1080×1920` 60 FPS), audio/frame/FFprobe verification, and runtime gap analysis | `videos/*.mp3`, `videos/*.mp4`, `antigravity/` | Does not run `upload.py` or publish; does not bypass `AGENTS.md` or replace `explainer/` |
| **GPT** | Static engineering audit of `explainer/`, failure-mode analysis, integer frame/sample timing contract, and QA criteria | `codex/CURRENT_STATE.md`, `codex/AUDIO_SYNC_ANALYSIS.md`, `codex/ROADMAP_AND_QA.md` | Did not run local renders, TTS calls, or test suites in `codex/` |
| **Codex** | Proposed implementation executor for `codex/ROADMAP_AND_QA.md` (`MS-01`–`MS-10`) / `specs/001-audio-sync` (`AC-1`–`AC-9`) inside existing `explainer/` modules | Proposed edits to `explainer/tts.py`, `explainer/captions.py`, `explainer/assemble.py`, `explainer/qa.py`, `tests/` | Should not create a parallel renderer or upload videos during coding |
| **Claude Code** | Built the `explainer/` factory, `.claude/` multi-agent pipeline (`research → script → fact-check → scenes → blender → render-qa → publisher`), `AGENTS.md`, ADRs `0001`–`0005`, `specs/001`–`002`, hooks (`guard-upload.sh`, `validate-brief.sh`, `stop-gate.sh`), and `sarvam-docs` MCP config (`.mcp.json`) | `AGENTS.md`, `CLAUDE.md`, `.claude/`, `specs/`, `docs/decisions/`, `explainer/` | Guarded by `guard-upload.sh` (blocks public/scheduled uploads) and `stop-gate.sh` (runs tests before stopping) |

---

## 2. Exact Input → Output Flow by Agent

### A. **Antigravity** (Interactive Media Execution & Verification)
- **Inputs consumed:**
  1. Topic/script constraints (e.g., 60s Marathi Shorts/Reels brief, visual pacing rules, color palette).
  2. Standalone bundled HTML animation (e.g., `/Users/gaurav/Desktop/Zero to AI.html`) **or** `explainers/<id>/brief.json`.
  3. Optional voice/music inputs: `SARVAM_API_KEY`, `GOOGLE_TTS_API_KEY`, `ELEVENLABS_API_KEY`, recorded human `.wav`/`.m4a`, or royalty-free music track (falls back to free `edge-tts` + procedural/extracted WebAudio music if omitted).
  4. Quality settings: `1080×1920` vs. `2160×3840` 4K, `30`/`60` FPS, voice choice (`Aarohi` / `Manohar` / custom), timing mode (audio-first vs. fixed-duration).
- **Outputs produced (verified at runtime):**
  - Clean Marathi voiceover transcript + timecoded visual production script.
  - Studio-mastered (`-14 LUFS`) voiceover stems and sidechain-ducked audio mixes (`videos/*.mp3`).
  - Verified H.264 High@L4.2 + `48 kHz` AAC MP4 deliverables (`videos/*.mp4`) checked via `ffprobe`, frame extraction, and full audio transcription.

### B. **GPT / Codex** (Architecture Audit & `specs/001-audio-sync` Implementation)
- **Inputs consumed:**
  1. [AGENTS.md](../AGENTS.md), `explainer/`, `tests/`, `explainers/gpu-deep-dive/brief.json` (`19` scenes, `1080×1920`, `30 FPS`).
  2. [specs/001-audio-sync/spec.md](../specs/001-audio-sync/spec.md) (`AC-1`–`AC-9`, restating `codex/ROADMAP_AND_QA.md` `MS-01`–`MS-09`).
- **Outputs produced:**
  - `codex/` engineering analysis and task roadmap (`MS-01`–`MS-10`).
  - Target code changes (proposed): content-hashed `timing.json` cache invalidation, measured vs. estimated word-timing provenance, cross-engine HTML+Blender semantic cues, and automated A/V sync QA checks.

### C. **Claude Code** (Repo Pipeline & Spec-Driven Workflow)
- **Inputs consumed:** Topic prompt (`/make-video <topic>`, `/write-spec`), `AGENTS.md`, `CLAUDE.md`, `docs/STRATEGY.md`, `docs/ALGORITHMS.md`, `specs/002-video-done/spec.md`.
- **Outputs produced:** Validated `explainers/<id>/brief.json`, `factcheck.md` (required `PASS` before final render), canvas templates (`explainer/html/templates/` — 30 `.js` templates observed), Blender `bpy` templates (`explainer/blender/`), and `python -m explainer build` outputs checked against `specs/002-video-done`.

---

## 3. Git History Summary (Verified at `f8f9174`)

1. **Initial / Early commits:** `upload.py`, `.env.example`, `.github/workflows/upload.yml`, `factory/`, `agents/`, initial docs.
2. **PR #2 (`b16ed00`, `a18d64b`, `1535ba8`, `96cbf56`, `1f72641`):** `explainer/` Marathi factory, 30 HTML templates, Blender `bpy` scenes, cartoon presenter ("Gappu") lip-sync, `Sarvam` & `Google Chirp 3 HD` TTS, and `.claude/` workflow.
3. **PR #3 (`5bf319b`):** CI installs `ffmpeg` for `tests/test_explainer.py`.
4. **GPT/Codex handoff (`57bce37`..`60aa4ed`):** `codex/` documentation suite (`README.md`, `CURRENT_STATE.md`, `AUDIO_SYNC_ANALYSIS.md`, `AGENT_HANDOFF.md`, `ROADMAP_AND_QA.md`).
5. **Lean Claude Code layout (`f8f9174`):** Shared `AGENTS.md`, `specs/` (`000-template`, `001-audio-sync`, `002-video-done`), MADR ADRs `0001`–`0005`, `stop-gate.sh`, `spec-reviewer`, `write-spec`, `.mcp.json` (`sarvam-docs`).
6. **Antigravity runtime & docs (`antigravity/` + `videos/`):** Dual-voice Marathi audio pipeline, `Zero to AI.html` 60 FPS deterministic MP4 conversion, runtime verification, and this analysis suite.
