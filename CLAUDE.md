# Repo guide for Claude

- `upload.py` — manual YouTube uploader (private by default). Never run it unless the user explicitly asks; never publish publicly without explicit approval.
- `factory/` — offline draft factory (channels.json is the channel registry; publishing disabled).
- `explainer/` — Marathi informational video pipeline. For any request to make/script/render an explainer
  or informational video, use the `marathi-explainer` skill (`.claude/skills/marathi-explainer/SKILL.md`)
  and its agents in `.claude/agents/`. Docs: `docs/EXPLAINER.md`.
- Tests: `python -m unittest discover -s tests -v`.
