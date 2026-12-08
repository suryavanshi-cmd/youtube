# Agent responsibilities and implementation prompt

## Responsibility boundary
Owner: select topic, approve sources/voice/rights, review Marathi pronunciation, authorize any publication, provide secrets locally or in GitHub Secrets.
Claude existing agents: topic research, Marathi script, independent fact-check, scene direction, original Python/Blender or HTML template creation, visual review. Keep existing .claude skills, rules and guard hooks.
GPT: architecture analysis, failure modes, acceptance criteria, cross-module review and documentation; not the narrator or renderer.
Codex: inspect latest repo, implement changes to deterministic pipeline, run tests and sample renders, document measured results, preserve existing functionality. Do not recreate Claude agent system or generate a second renderer.
Python: orchestrate, validate, synthesize, align, cache, render, mix and report.
TTS provider: audio and optional raw timestamp metadata; not the authority for technical facts.
GitHub Actions: reproducible checks and authorized cloud jobs, not a persistent filesystem.

## Copyable coding-agent task
Read README.md, CLAUDE.md, docs/ALGORITHMS.md, docs/EXPLAINER.md, explainer/CLAUDE.md and all codex docs. Inspect git status, fetch and fast-forward main only when safe; preserve uncommitted files and secrets. Review current implementation before coding. Use GPU deep dive as the 19-scene regression case. Improve existing explainer/tts.py, timing contract, render engines, captions and QA in small milestones. Keep code-generated visuals and existing API upload behavior intact. No real uploads, public or private, during implementation.

Start with failing regression tests for stale timing, partial scene changes and invalid word bounds. Add versioned content hashes and atomic cache manifests. Implement measured versus estimated timing provenance. Introduce semantic cue IDs in the brief (backward compatible) and a common resolver for HTML and Blender. Add only a verified alignment/provider adapter after comparing representative Marathi samples. Require validated timing for final karaoke or semantic cues; preview can use estimates visibly labeled. Add final A/V and audible narration checks, track actual measured error, and produce QA reports. Keep local and cloud paths consistent. Use no hardcoded API secrets, no surprise paid calls, no destructive cleanup, no dependency changes without documenting why.

Before marking done, run unit tests and an offline render; then with owner-supplied credentials and approved budget, run a real Marathi voice sample and representative scene. Preserve checkpoints and record exact commands and pass/fail results. If live credentials or Blender are unavailable, report the blocker rather than marking verified. Commit only reviewed code. No publishing or enabling daily posting. Use existing uploader only after separate authorization.
