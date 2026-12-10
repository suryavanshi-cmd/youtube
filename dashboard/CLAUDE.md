# dashboard/ — always-on studio server

- Stdlib HTTP server + SQLite (`library/library.sqlite3`). No web framework; keep it dependency-free.
- `library/<channel>/<YYYY-MM-DD_HH-MM-SS_IST>__<id>/` is copied from `videos/` + `build/` + `explainers/`. Never move or delete sources.
- Uploads are **private drafts only** (`youtube.upload_private`). Public/unlisted/scheduled happens only through the owner's
  Approve dialog (`/api/approve`, typed `APPROVE`) or in YouTube Studio.
- Agents: never call `/api/upload`, `/api/approve` or `python -m dashboard upload` unless the owner asks in the current
  conversation. Never read `secrets/`, `client_secrets*.json`, `token*.json`.
- Silent previews (`voice.provider: none`) are marked `skipped` and are never uploaded.
- Tests: `python -m unittest tests.test_dashboard -v`.
