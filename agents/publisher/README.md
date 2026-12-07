# Publisher agent (official APIs only)

**Job:** upload approved, scheduled jobs. Private by default.

Gates (all required): `publishing_enabled: true` in config, channel `enabled: true`,
a recorded human approval, reserved slots, and `--approve-publish` for anything not private.

| Platform | Status |
|---|---|
| YouTube | Data API v3 resumable upload (`youtube.py`). Token per channel from `<SECRET_PREFIX>_YOUTUBE_TOKEN_JSON`; a channel with `"legacy_token": true` may use the root `token.json`. |
| Instagram | Not built. Needs a professional account, a public video URL and the Graph API container → status → publish flow. |

```bash
python -m agents publish --job <id> --dry-run
python -m agents publish --job <id>                                  # private upload
python -m agents publish --job <id> --privacy public --approve-publish
```

Uploads are recorded per platform as they finish, so a re-run after a crash skips
platforms already done. If an upload result is uncertain, check YouTube Studio
before re-running.

`upload.py` at the repo root still works as a manual one-off uploader.
