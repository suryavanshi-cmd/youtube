---
name: fix-daily-run
description: Diagnose and fix a failed or skipped run of the twice-daily cloud video workflow (GitHub Actions daily-video.yml → Chirp TTS → R2 → private YouTube). Use when the owner says today's video didn't come, a run is red, or R2/YouTube didn't get the file.
argument-hint: "[run id or url]"
---

# /fix-daily-run

Run: $ARGUMENTS (default: the latest `daily-video.yml` run).

1. Find the run and the failing step (REST only):
   `gh api "repos/{owner}/{repo}/actions/workflows/daily-video.yml/runs?per_page=5" --jq '.workflow_runs[] | "\(.id) \(.event) \(.conclusion) \(.created_at)"'`
   then `.../actions/runs/<id>/jobs` → the step with `conclusion: failure`, and its log
   `gh api .../actions/jobs/<job_id>/logs | tail -120`.
2. Match the step to the usual cause:
   | Step | Usual cause | Fix |
   |---|---|---|
   | Owner's standing yes | repo variable `AUTO_FLAGS` not `yes` | owner sets it (Settings → Variables); never set it yourself |
   | Pick next topic | queue empty / bad JSON | add topics (`series-episode` skill), `python -m unittest tests.test_daily` |
   | Claude writes the brief | missing `CLAUDE_CODE_OAUTH_TOKEN`, max-turns hit, validate never passed | see the Claude log; reproduce locally with `/series-episode <id>` |
   | Check the brief | `factcheck.md` line 1 FAIL, a blender scene, invalid brief | fix the brief, re-run fact-checker |
   | Build | `GOOGLE_TTS_API_KEY` missing/quota, Chromium/fonts, `max_seconds` exceeded | shorten VO or fix env; silent repro `MX_VOICE_PROVIDER=none python -m explainer build ... --draft` |
   | Store in R2 | `MX_R2_*` secrets missing or wrong bucket | owner re-runs `scripts/setup-daily-secrets.sh` |
   | Upload to YouTube | `YOUTUBE_TOKEN_JSON` expired/revoked, quota | owner refreshes `token.json` on the Mac and updates the secret |
3. Check the queue state: `python -m factory.daily status`. A half-done item (`scripted`, `built`) is resumed by the
   next run; don't reset it to `todo` unless its brief is wrong.
4. Fix in a branch + PR (scheduled runs only use `main`). Re-run only with the owner's go-ahead:
   `gh api -X POST repos/{owner}/{repo}/actions/workflows/daily-video.yml/dispatches -f ref=main`.
Never print, paste or commit secret values; name the secret and where the owner sets it (`docs/SECRETS.md`).
Uploads stay **private**; nothing here may publish.
