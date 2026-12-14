# 006 — Scheduled public publishing with a 24-hour cancel window

Owner decision (Gaurav, 2026-12-14, decision card): "Schedule public, 24 h to cancel". Finished factory videos
that pass QA and the growth policy gate are uploaded as **scheduled public**; the owner can cancel in YouTube Studio
before they go live. Everything else stays a private draft. ADR 0013.

## Scope
`factory/cloud_scheduler.py` (Mac launchd runner and the manual cloud workflow), `upload.py`, `factory/schedule.json`.
Manual uploads by agents are unchanged: the `guard-upload` hook still blocks `--publish-at` / public from a Claude shell.

## Acceptance criteria
- **AC-1** Given `schedule.json` `publish.mode` = `"scheduled_public"`, when the policy gate returns PASS or WARN for the
  brief, then the upload passes `--publish-at <t> --approve-publish --synthetic-media` and the ledger status is
  `scheduled_public` with `publish_at` recorded.
- **AC-2** `t` is the first `publish.time_ist` (default 18:00 IST) that is at least `publish.cancel_window_hours`
  (default 24) after the upload time.
- **AC-3** Given the gate returns BLOCK (or cannot run), then the upload is private (`uploaded_private`) and the
  ledger records the gate status and its block reasons.
- **AC-4** Given `publish.mode` is missing or `"private"`, or the build voice provider is `none` (silent preview),
  then the upload is private exactly as before.
- **AC-5** `upload.py --synthetic-media` sets `status.containsSyntheticMedia = true`; scheduled uploads still need
  `--approve-publish`.
- **AC-6** `scheduled_public` entries count as built for dedupe, the weekly cadence and the one-build-a-day rule.
