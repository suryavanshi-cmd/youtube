# Content factory architecture
Research -> cited editorial brief -> original script -> licensed narration and visuals -> FFmpeg render -> QC -> review -> persistent queue -> platform adapter -> verification. Shared source asset may be adapted for a brand's two platforms; do not duplicate across unrelated brands. Default limit is five platform publications total per IST day, not five per account. Every channel disabled and global publishing disabled. Existing upload.py remains a separate manual utility; do not invoke it during development.

Planned production work: durable cloud queue with transactional reservations, account identity verification, per-account OAuth refresh, Instagram container creation/status polling/publish, remote asset storage, analytics, provider-based research and generation, rights/disclosure checks, idempotency reconciliation, tests and CI. No real publishing adapter in scaffold. GitHub hosted runners have ephemeral disk; local SQLite alone is not enough for distributed cap enforcement.

## Explainer video pipeline (`explainer/`)
`explainers/<id>/brief.json` → validate → voice (Sarvam / Google / Edge / ElevenLabs / own recording) → `timing.json`
→ scenes (headless Chrome canvas templates, Blender bpy templates) → ASS captions (libass) + procedural music
→ ffmpeg concat, burn, sidechain ducking, loudnorm −14 LUFS → `videos/<id>.mp4` + upload metadata → QA contact sheet.
Details: `docs/EXPLAINER.md` (usage), `docs/ALGORITHMS.md` (how), `docs/STRATEGY.md` (what and why).

## Claude Code / agent layout
Each piece of guidance goes to the cheapest mechanism that still enforces it.

| Path | Job | Loads |
|---|---|---|
| `AGENTS.md` | shared rules for every coding agent: commands, codebase map, gotchas, safety, done | via `@AGENTS.md` in CLAUDE.md; Codex natively |
| `CLAUDE.md` | `@AGENTS.md` + Claude-only workflow (skills, subagents, hooks) | every session |
| `explainer/CLAUDE.md`, `factory/CLAUDE.md` | folder gotchas and fast loops | first touch of a file there |
| `CLAUDE.local.md` | personal notes (gitignored) | every session |
| `.claude/settings.json` | permissions deny → ask → allow, hooks | every session |
| `.claude/hooks/` | `guard-upload` (PreToolUse), `validate-brief` (PostToolUse), `stop-gate` (Stop: tests must pass) | on events, wired in settings.json |
| `.claude/rules/` | path-scoped conventions (`paths:`); `publishing-safety.md` always | on matching files |
| `.claude/skills/<name>/` | procedures: `marathi-explainer`, `make-video`, `write-spec`, `new-scene-template`, `pick-voice`, `publish-video` | description always, body on demand |
| `.claude/agents/` | role subagents incl. `spec-reviewer` | when delegated |
| `.mcp.json` | team MCP servers (Sarvam docs) | after approval prompt |
| `.worktreeinclude` | gitignored files copied into new worktrees | worktree creation |
| `specs/<NNN>/spec.md` | requirements with AC-n | by path, never imported |
| `docs/decisions/` | ADRs (MADR) | by path |
| `codex/` | GPT/Codex handoff and roadmap | by path |

Agentic flow for videos (`/make-video`): researcher → scriptwriter → fact-checker (gate) → scene-director (+ blender-artist)
→ voice → render-qa (gate, spec 002) → publisher. For pipeline code: `/write-spec` → fresh session builds → `spec-reviewer`.
