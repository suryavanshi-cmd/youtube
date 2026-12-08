# Content factory architecture
Research -> cited editorial brief -> original script -> licensed narration and visuals -> FFmpeg render -> QC -> review -> persistent queue -> platform adapter -> verification. Shared source asset may be adapted for a brand's two platforms; do not duplicate across unrelated brands. Default limit is five platform publications total per IST day, not five per account. Every channel disabled and global publishing disabled. Existing upload.py remains a separate manual utility; do not invoke it during development.

Planned production work: durable cloud queue with transactional reservations, account identity verification, per-account OAuth refresh, Instagram container creation/status polling/publish, remote asset storage, analytics, provider-based research and generation, rights/disclosure checks, idempotency reconciliation, tests and CI. No real publishing adapter in scaffold. GitHub hosted runners have ephemeral disk; local SQLite alone is not enough for distributed cap enforcement.

## Explainer video pipeline (`explainer/`)
`explainers/<id>/brief.json` → validate → voice (Sarvam / Google / Edge / ElevenLabs / own recording) → `timing.json`
→ scenes (headless Chrome canvas templates, Blender bpy templates) → ASS captions (libass) + procedural music
→ ffmpeg concat, burn, sidechain ducking, loudnorm −14 LUFS → `videos/<id>.mp4` + upload metadata → QA contact sheet.
Details: `docs/EXPLAINER.md` (usage), `docs/ALGORITHMS.md` (how), `docs/STRATEGY.md` (what and why).

## Claude Code project layout (agentic)
| Path | Purpose | Loaded |
|---|---|---|
| `CLAUDE.md` | project map, commands, non-negotiables (< 200 lines) | every session |
| `explainer/CLAUDE.md`, `factory/CLAUDE.md` | folder internals | when Claude touches files there |
| `.claude/rules/*.md` | path-scoped rules (`paths:` frontmatter); `publishing-safety.md` always | on matching files |
| `.claude/skills/<name>/SKILL.md` | workflows: `marathi-explainer`, `make-video`, `new-scene-template`, `pick-voice`, `publish-video` | on demand / `/name` |
| `.claude/agents/*.md` | role subagents with restricted tools, model, colour, memory | when delegated |
| `.claude/settings.json` | permission allow/ask/deny + hooks | every session |
| `.claude/hooks/*.sh` | `guard-upload` (PreToolUse: blocks public publishing, secret commits), `validate-brief` (PostToolUse) | on tool calls |
| `CLAUDE.local.md`, `.claude/settings.local.json` | personal overrides (gitignored) | every session |

Agentic flow (`/make-video`): the main session orchestrates (subagents don't spawn subagents):
researcher → scriptwriter → independent fact-checker (gate) → scene-director (+ blender-artist) → voice → render-qa (gate) → publisher.
Instructions guide; settings + hooks enforce.
