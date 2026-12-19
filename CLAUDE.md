@AGENTS.md

# Claude Code specifics

## Workflows
- Make, script, render or fix an explainer video: use the `marathi-explainer` skill. A whole new video from a topic: `/make-video <topic>`.
- Next शून्य ते AI part (same steps as the unattended factory run): `/series-episode`. 60 s cut of a long video: `/cut-short`.
  Cloud run failed or no video today: `/fix-daily-run`. What to make next from analytics: `channel-analyst` agent.
- Channel growth (spec 007, docs/GROWTH.md): `/hook-pacing`, `/series-funnel`, `/repeat-guard`, `/analytics-review`,
  `/comment-replies`, `/share-kit`, `/schedule-keeper`, `/title-thumbnail-review`, `/channel-separation`.
- Hand-made "archive" look (Jordan-style) or analysing a reference reel: `archive-style` skill.
- Code on screen or a step-by-step process (technical episodes): `code-animation` skill (Manim scenes).
- Roles live in `.claude/agents/`: topic-researcher → marathi-scriptwriter → fact-checker → scene-director →
  blender-artist (only for new 3D) → render-qa → publisher. Side roles: retention-architect (long-form outline),
  channel-analyst (analytics → next topics), spec-reviewer (code vs spec). You orchestrate; subagents don't start other subagents.
- The fact-checker gets only the brief path. Its PASS is needed before a final render.
- Pipeline code changes: write or pick a spec first (`/write-spec`), build from it in a fresh session,
  then have `spec-reviewer` check the diff against every AC.
- Try visuals with `still` (seconds) before `render` (minutes), and Read the PNG.
- One-line or one-scene edits: do them directly.

## Before you write
- Scripts: `docs/STRATEGY.md` (story structure, analogies). Pipeline code: `docs/ALGORITHMS.md`.

## Enforced for you (don't fight it)
- `guard-upload` hook blocks public/scheduled uploads and committing secrets.
- `validate-brief` hook re-validates a brief after each edit. Fix what it reports.
- `stop-gate` hook runs the test suite before you finish when code, tests or briefs changed. Fix failures, don't skip tests.

Personal, uncommitted notes go in `CLAUDE.local.md`.
