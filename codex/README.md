# GPT / Codex engineering handoff — YouTube Automation

Date: 2026-12-08. Reviewed upstream main at [5bf319b](https://github.com/suryavanshi-cmd/youtube/commit/5bf319bb99db4ead1ede31cdd1b9292b3f8427b3), merge PR #3 (CI installs FFmpeg). This directory is documentation only, not a second application or a claim that Codex executed the code. It complements CLAUDE.md and .claude/. The owner requested clarity about GPT/Codex's role and exact Marathi audio-to-animation synchronization.

## Read in order
1. [CURRENT_STATE.md](CURRENT_STATE.md): repository evidence and boundaries.
2. [AUDIO_SYNC_ANALYSIS.md](AUDIO_SYNC_ANALYSIS.md): concrete gaps and target timing contract.
3. [AGENT_HANDOFF.md](AGENT_HANDOFF.md): Claude/GPT/Codex/human responsibilities and implementation prompt.
4. [ROADMAP_AND_QA.md](ROADMAP_AND_QA.md): tasks, tests, acceptance criteria and commands.

## Core decision
Preserve Python/Blender and deterministic HTML canvas visuals. Extend existing explainer/ modules instead of building a parallel pipeline. Audio-first scene timing already exists; solve measured word/phrase-level alignment, cache correctness and QA. No new AI video generation API is required. Never publish while implementing or testing. Existing manual upload utility remains available only with explicit owner authorization.

## Evidence vocabulary
Observed = read from pinned upstream source. Reported = owner supplied terminal evidence or publication claim. Proposed = design, not yet implemented. Verified runtime = actual test or render evidence; no runtime test was performed by this documentation review. No local pull was performed; the latest remote was read through GitHub. Use git pull --ff-only origin main locally after checking git status.
