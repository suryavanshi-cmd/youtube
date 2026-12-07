# Secrets
Keep local .env untracked. For each channel prefix in config/channels.json, reserve PREFIX_YOUTUBE_TOKEN_JSON, PREFIX_YOUTUBE_CLIENT_SECRETS_JSON (local bootstrap only), PREFIX_INSTAGRAM_ACCESS_TOKEN, PREFIX_INSTAGRAM_USER_ID. Optional future provider credentials: LLM_API_KEY, TTS_API_KEY, ASSET_STORAGE credentials. Do not paste secrets into chat or commit them. The publisher agent reads PREFIX_YOUTUBE_TOKEN_JSON for each channel. Only channels with "legacy_token": true (Marathi Sense) may fall back to the root token.json / YOUTUBE_TOKEN_JSON that upload.py uses. Instagram variables are reserved; that adapter is not built yet. Instagram requires a professional account and the permissions appropriate to the selected Meta login/API flow. Do not enable the manual upload workflow when testing the agents.

## YouTube OAuth setup (one time)

1. Create a Google Cloud project and enable YouTube Data API v3: https://console.cloud.google.com/apis/library/youtube.googleapis.com
2. Configure Google Auth Platform, add your Google account as a test user if required, and create a Desktop OAuth client: https://console.cloud.google.com/auth/clients
3. Download the OAuth JSON as `client_secrets.json` in the repo root. Never commit it.
4. `python upload.py --authorize` opens the browser; pick the right channel. `token.json` is written with mode 600.

Copy `.env.example` to `.env` to use single-line JSON in `YOUTUBE_CLIENT_SECRETS_JSON` /
`YOUTUBE_TOKEN_JSON` instead of files. Environment variables win over `.env`. External
OAuth apps in "testing" status get refresh tokens that expire after about seven days.

## GitHub Actions upload workflow

Set repository secrets `YOUTUBE_TOKEN_JSON` (complete token.json) and `VIDEO_URL`
(direct HTTPS download URL), then run "Upload YouTube video" manually from Actions.
No client JSON is needed in CI. Never re-run an uncertain upload without checking
YouTube Studio first. The workflow is manual, not a daily queue.
