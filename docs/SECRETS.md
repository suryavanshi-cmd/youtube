# Secrets
Keep local `.env` untracked. Never paste a secret into chat or commit it. Names per channel (`PREFIX` = `secret_prefix` in
`factory/channels.json`; the rule lives in `factory/tokens.py`):

| Secret | What |
|---|---|
| `PREFIX_YOUTUBE_TOKEN_JSON` | Google sign-in for that channel. Marathi Sense uses plain `YOUTUBE_TOKEN_JSON` |
| `PREFIX_IG_ACCESS_TOKEN` | Long-lived Instagram token |
| `PREFIX_IG_USER_ID` | Only for Facebook Login tokens (not starting with `IG`): the professional account id |
| `SECRETS_ADMIN_TOKEN` | Fine-grained GitHub token, this repository only, Secrets: read and write. Lets the weekly run save renewed Instagram tokens |

- **Add or replace a channel:** `bash scripts/setup-channel-secrets.sh <channel_id>` on the Mac.
- **Check all:** GitHub > Actions > Channel token health > Run workflow. It also runs every Monday 09:00 IST and turns red
  when a saved token has died. Locally: `python -m factory.tokens check`.
- **Post a Reel:** GitHub > Actions > Post Instagram Reel. The video must be in R2 (any factory build archives it there).
- **Google:** sign-ins made while the OAuth app is in "Testing" end after 7 days. Set Google Cloud > Google Auth Platform >
  Audience to "In production", then sign in again. After that they last until revoked or unused for six months.
- **Instagram:** use Instagram Login tokens (they start with `IG`); they last 60 days and the weekly run renews them.
  Facebook Login user tokens cannot be renewed without a new login.
- Adding a channel to `channels.json` means adding its names to the workflows; `tests/test_tokens.py` fails until you do.

## Running the factory on the Mac instead of the cloud
`bash deploy/macos/install-factory.sh` schedules `scripts/local-factory.sh` daily at 09:00 (launchd). It reads keys from
`~/youtube-automation/.env` and `token.json` (never committed), builds in its own worktree `~/youtube-factory-runner`,
uploads to YouTube **private** only, and uses your local `claude` login to write a new series episode when the queue is empty.
`bash deploy/macos/install-factory.sh run-now` runs once now; `... stop` removes it. Keep the cloud cron off when this runs.
