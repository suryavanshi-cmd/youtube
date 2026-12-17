# Zero-Mac Cloud Video Factory Scheduler

Runs **once a day** (`09:00 IST`) on the **Mac mini via launchd** (PR 7); the GitHub workflow below is manual-only (`workflow_dispatch`) and the Cloudflare worker cron is off, so the two never build on the same day, under a **weekly cadence** (ADR 0009: 1 long-form lesson on Sunday + 3 Shorts on Tue/Thu/Sat; set in `factory/schedule.json` → `cadence`) in **GitHub Actions (`ubuntu-latest`)**, archives every rendered MP4 + cover + QA contact sheet to **Cloudflare R2**, and uploads to **YouTube as scheduled public** when QA and the growth policy gate pass (goes live at the first 18:00 IST at least 24 h later; cancel in YouTube Studio before then — ADR 0013, spec 006). A gate BLOCK (e.g. no PASS fact-check), a silent build or `publish.mode: "private"` uploads a `PRIVATE` draft instead.

## Architecture
1. **Trigger:** `.github/workflows/daily-factory.yml` manual `workflow_dispatch` only (no cron since 2026-12-14; rest days and quotas come from `cadence`, at most one build per day) + optional exact-minute Cloudflare Worker Cron (`cloudflare/scheduler-worker/`).
2. **Queue & Deduplication:** `factory/schedule.json` lists upcoming briefs/generators; `factory/published_ledger.json` records completed runs (committed back to GitHub automatically) so no video is duplicated.
3. **Pipeline (`python -m factory.cloud_scheduler run`):**
   - `validate` + `audit`
   - `build` (Google Cloud Chirp 3 HD `mr-IN-Chirp3-HD-Charon` + Playwright Chromium + ffmpeg/libass + procedural music + karaoke captions)
   - `qa` gate (aborts upload if `qa/report.json` is not `ok: true`)
   - **Cloudflare R2** archive via `explainer/storage.py` (`<channel>/<YYYY-MM-DD>/<id>.mp4`, `.jpg`, `_contact.jpg`)
   - **YouTube Private Draft Upload** via `upload.py --privacy private` (never `public`, `unlisted`, or `publish_at`)
   - GitHub Actions Job Summary with direct **YouTube Studio** review link + **R2** URL.

## Required GitHub Secrets (`Settings -> Secrets and variables -> Actions`)
| Secret | Purpose |
|---|---|
| `YOUTUBE_TOKEN_JSON` | OAuth token for `marathi_sense` YouTube private draft upload |
| `FAKT_60_SECONDS_YOUTUBE_TOKEN_JSON` | Optional per-channel OAuth token for `fakt_60_seconds` |
| `GOOGLE_TTS_API_KEY` | Google Cloud Text-to-Speech (`mr-IN-Chirp3-HD-Charon`) |
| `MX_R2_ACCOUNT_ID` | Cloudflare R2 Account ID |
| `MX_R2_ACCESS_KEY_ID` | Cloudflare R2 S3 Access Key ID |
| `MX_R2_SECRET_ACCESS_KEY` | Cloudflare R2 S3 Secret Access Key |
| `MX_R2_BUCKET` | Cloudflare R2 bucket name (e.g. `marathi-sense-videos`) |
| `MX_R2_PUBLIC_BASE_URL` | Optional custom R2 public domain |

Set secrets directly from your terminal (never paste values into chat):
```bash
gh secret set GOOGLE_TTS_API_KEY -R suryavanshi-cmd/youtube
gh secret set MX_R2_ACCOUNT_ID -R suryavanshi-cmd/youtube
gh secret set MX_R2_ACCESS_KEY_ID -R suryavanshi-cmd/youtube
gh secret set MX_R2_SECRET_ACCESS_KEY -R suryavanshi-cmd/youtube
gh secret set MX_R2_BUCKET -R suryavanshi-cmd/youtube
```

## Managing the Queue
```bash
python -m factory.cloud_scheduler status
python -m factory.cloud_scheduler add <brief_id> --channel marathi_sense
python -m factory.cloud_scheduler run --dry-run
```

### Per-channel cadence
`factory/schedule.json` → `channel_cadence.<channel>` gives one channel its own weekly cadence (same keys as `cadence`).
Each queue channel is then judged on its own ledger entries: at most one build per channel per day, and it only picks
its own queue items. Channels without an entry (Marathi Sense) use the global `cadence`. Without any `channel_cadence`
block the runner behaves exactly as before (one build a day in total).

Fakt 60 Seconds (Gaurav, 2026-12-15): 2 Shorts a week on **Mon and Fri**, chosen so they never fall on a Marathi Sense
day (Tue/Thu/Sat/Sun) and the Mac still builds one video a day. Its YouTube OAuth is `secrets/youtube/fakt_60_seconds.json`
in the main checkout; `scripts/local-factory.sh` links `secrets/` into the runner worktree so uploads find it.
`status` shows today's builds per channel under `today_builds`.

## Optional Cloudflare Worker Exact-Minute Trigger
```bash
cd cloudflare/scheduler-worker
npx wrangler secret put GITHUB_PAT
npx wrangler deploy
```
