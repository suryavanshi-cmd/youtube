---
name: fix-daily-run
description: Diagnose and fix a failed or skipped run of the video factory (Mac launchd job or GitHub Actions daily-factory.yml → Chirp TTS → R2 → private YouTube). Use when the owner says today's video didn't come, a run is red, or R2/YouTube didn't get the file.
argument-hint: "[run id or url]"
---

# /fix-daily-run

Run: $ARGUMENTS (default: the latest run). On the Mac (launchd, `deploy/macos/install-factory.sh`) read
`~/youtube-automation/logs/factory-YYYY-MM.log` first; in the cloud, the latest `daily-factory.yml` run.

1. Find the run and the failing step (REST only):
   `gh api "repos/{owner}/{repo}/actions/workflows/daily-factory.yml/runs?per_page=5" --jq '.workflow_runs[] | "\(.id) \(.event) \(.conclusion) \(.created_at)"'`
   then `.../actions/runs/<id>/jobs` → the step with `conclusion: failure`, and its log
   `gh api .../actions/jobs/<job_id>/logs | tail -120`.
2. Match the step to the usual cause:
   | Step | Usual cause | Fix |
   |---|---|---|
   | Is there a brief / pick next topic | both `factory/schedule.json` and `factory/daily_queue.json` used up | add topics (`series-episode` skill), `python -m unittest tests.test_daily` |
   | Claude writes the episode | `CLAUDE_CODE_OAUTH_TOKEN` missing/expired (`is_error`, ~2 s, 0 cost), max-turns hit | owner runs `claude setup-token` and updates the secret; reproduce with `/series-episode <id>` |
   | Add the new episode | `factcheck.md` line 1 FAIL, a blender scene, invalid brief | fix the brief, re-run fact-checker |
   | Build | `GOOGLE_TTS_API_KEY` missing/quota, Chromium/fonts, `max_seconds` exceeded | shorten VO or fix env; silent repro `MX_VOICE_PROVIDER=none python -m explainer build ... --draft` |
   | Store in R2 | `MX_R2_*` secrets missing or wrong bucket | owner re-runs `scripts/setup-daily-secrets.sh` |
   | Run cloud video factory (YouTube) | `YOUTUBE_TOKEN_JSON` expired/revoked; quota | owner refreshes `token.json`; `[youtube] skipped: 6 uploads` is the daily cap working (`youtube_daily_cap` in schedule.json) |
3. Check the queue state: `python -m factory.cloud_scheduler status` and `python -m factory.daily status`. A half-done item (`scripted`, `built`) is resumed by the
   next run; don't reset it to `todo` unless its brief is wrong.
4. Fix in a branch + PR (scheduled runs only use `main`). Re-run only with the owner's go-ahead:
   `gh api -X POST repos/{owner}/{repo}/actions/workflows/daily-factory.yml/dispatches -f ref=main`.
Never print, paste or commit secret values; name the secret and where the owner sets it (`docs/SECRETS.md`).
Uploads stay **private**; nothing here may publish.
