# Antigravity Agentic Analysis — `youtube-automation`

**Date:** 2026-12-08  
**Git Baseline:** `origin/main` at `f8f9174` (*"Adopt lean Claude Code layout: AGENTS.md, specs, ADRs, stop-gate hook"*, built on `60aa4ed` `codex/` handoff and `5bf319b` PR #3).  
**Purpose:** Documentation and verified runtime record for the `youtube-automation` repository. Complements [AGENTS.md](../AGENTS.md), [CLAUDE.md](../CLAUDE.md), [codex/](../codex/README.md), [specs/](../specs/README.md), and [docs/decisions/](../docs/decisions/README.md) so anyone opening the repo immediately understands:
- **What Antigravity contributed** (with verified runtime outputs in `videos/` and live Marathi TTS/HTML bundle findings)
- **What GPT / Codex contributed** (`codex/` architecture review, `specs/001-audio-sync`, timing & QA roadmap `MS-01`–`MS-10`)
- **What Claude Code / repo agents handle** (`AGENTS.md`, `CLAUDE.md`, `.claude/`, `specs/`, `docs/decisions/`, `explainer/`, `agents/`)
- **What the human owner needs to provide** for studio-grade Marathi audio and 4K/60fps video on the next run.

---

## Read in Order

1. **[AGENT_ROLES_AND_INPUTS.md](AGENT_ROLES_AND_INPUTS.md)** — Responsibility, authority, and input/output matrix comparing **Antigravity**, **GPT**, **Codex**, **Claude Code**, and the **Human Owner** under `AGENTS.md`.
2. **[ANTIGRAVITY_CONTRIBUTIONS.md](ANTIGRAVITY_CONTRIBUTIONS.md)** — Exact verified runtime artifacts produced by Antigravity (`videos/*.mp3`, `videos/*.mp4`), empirical TTS/FFmpeg bugs caught and fixed, and HTML-bundle rendering mechanics.
3. **[AUDIO_AND_VIDEO_ANALYSIS.md](AUDIO_AND_VIDEO_ANALYSIS.md)** — Technical comparison of the repo's `explainer/` pipeline vs. the standalone `Zero to AI.html` bundle renderer, Marathi voice benchmarks, and mapping to `specs/001-audio-sync`, `specs/002-video-done`, and ADRs `0001`–`0005`.
4. **[NEXT_VIDEO_PLAYBOOK.md](NEXT_VIDEO_PLAYBOOK.md)** — Exact checklist of what to provide for the next video (API keys/recordings, music stems, audio-first timing, `1080×1920` vs. `2160×3840` 4K) aligned with ADR `0003` and `specs/002-video-done`.

---

## Evidence Vocabulary (Matching `codex/`)

- **Observed:** Directly read from upstream `origin/main` (`f8f9174`) or inspected locally.
- **Verified Runtime:** Executed locally (`ffprobe`, headless Chrome/Playwright, end-to-end audio/frame inspection, and `.venv/bin/python -m unittest discover -s tests -v`: **16 tests OK**).
- **Proposed:** Design requirements in `codex/` and `specs/001-audio-sync` not yet implemented in `explainer/` Python code.
