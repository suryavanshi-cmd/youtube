# Content studio: notes for Claude

- Python package `agents/`; one folder per agent, shared code in `agents/core/`. CLI: `python -m agents --help`.
- Tests: `python -m unittest discover -s tests -v` (stdlib only; pipeline tests need ffmpeg).
- Agents use the standard library + FFmpeg only. Only `agents/publisher/youtube.py` imports Google libs, lazily.
- Safety rails are product requirements, not bugs: keep `publishing_enabled` false and channels
  disabled in commits, never auto-approve reviews, never set rights/disclosure flags for the person,
  official APIs only, no copyright-evasion features.
- Never run `upload.py` or `python -m agents publish` without an explicit request naming the job.
- Secrets (`.env`, `token.json`, `client_secrets.json`) and outputs (`videos/`, `logs/`) are git-ignored; keep them that way.
- Sub-agents for each stage live in `.claude/agents/`. When you add an agent, follow "Adding an agent" in `docs/AGENTS.md`.
