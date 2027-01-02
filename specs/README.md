# Specs

One folder per change: `specs/<NNN-short-name>/`.
- `spec.md` — problem, scope, out of scope, numbered acceptance criteria **AC-n** in Given/When/Then.
- `design.md` (optional) — how; `tasks.md` (optional) — ordered steps, each naming the ACs it satisfies.

Tests and QA checks name the AC they prove (e.g. `test_ac3_same_count_edit_invalidates_timing`).
Agents read the spec by path; it is never `@import`ed. Copy `000-template/` to start.

| Spec | Status |
|---|---|
| `001-audio-sync` | proposed — from `codex/ROADMAP_AND_QA.md` (MS-01…MS-10) |
| `002-video-done` | active — definition of done for every published video |
| `003-growth-engine` | active — growth & profit engine: ledger, unit economics, policy gate, review, topic ranking |
| `004-packaging-and-outliers` | active — hook/title/thumbnail checks, competitor outliers, search phrases, next-part polls |
| `005-longform-lesson` | active — long-form lesson brief rules, pause_question / recap_quiz, claim-safety check |
| `006-scheduled-publish` | active — scheduled public uploads with a 24 h cancel window, gated by QA + policy gate |
| `008-channel-tokens` | active — token health check and automatic refresh for every channel |
