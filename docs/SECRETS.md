# Secrets
Keep local .env untracked. For each channel prefix in factory/channels.json, reserve PREFIX_YOUTUBE_TOKEN_JSON, PREFIX_YOUTUBE_CLIENT_SECRETS_JSON (local bootstrap only), PREFIX_INSTAGRAM_ACCESS_TOKEN, PREFIX_INSTAGRAM_USER_ID. Optional future provider credentials: LLM_API_KEY, TTS_API_KEY, ASSET_STORAGE credentials. Do not paste secrets into chat or commit them. Existing Marathi Sense YOUTUBE_TOKEN_JSON is still used by legacy upload.py. Per-account variables are reserved interfaces, not yet consumed by publishing adapters. Instagram requires a professional account and the permissions appropriate to the selected Meta login/API flow. Do not enable legacy manual upload workflow when testing factory.

## Running the factory on the Mac instead of the cloud
`bash deploy/macos/install-factory.sh` schedules `scripts/local-factory.sh` daily at 09:00 (launchd). It reads keys from
`~/youtube-automation/.env` and `token.json` (never committed), builds in its own worktree `~/youtube-factory-runner`,
uploads to YouTube **private** only, and uses your local `claude` login to write a new series episode when the queue is empty.
`bash deploy/macos/install-factory.sh run-now` runs once now; `... stop` removes it. Keep the cloud cron off when this runs.
