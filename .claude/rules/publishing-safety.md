# Publishing and secrets (always loaded)

- `upload.py` uploads **private** by default. Public, unlisted or scheduled publishing only after the user explicitly
  approves that specific video in the conversation (the `guard-upload` hook blocks it otherwise).
- Never read or commit `.env*` (except `.env.example`), `client_secret*.json`, `token*.json`.
- API keys only via environment variables; never paste them into briefs, code, logs or commit messages.
- YouTube Studio checks before publishing: altered/synthetic content disclosure, made-for-kids answer, sources in description.
