# 05 Studio dashboard (always-on server on the Mac)

Code: `dashboard/` (stdlib HTTP server + SQLite, no extra deps). Docs: `docs/DASHBOARD.md`. ADR: `docs/decisions/0007`.

- URL: http://127.0.0.1:8790 (port 8787 is taken by another app on the Mac that serves an OpenAI-style API).
- Service: `bash deploy/macos/install.sh` (launchd, KeepAlive, starts at login; picks next free port if busy),
  stop: `bash deploy/macos/install.sh stop`. Log: `logs/dashboard.log`. Health: `curl -s http://127.0.0.1:8790/healthz`.
- Foreground debug: `python -m dashboard serve --port 8790`.
- Connect a channel once: `python -m dashboard auth marathi_sense` (token → `secrets/youtube/<channel>.json`).
- CLI: `python -m dashboard status | scan | sync | upload <key>`.

Flow: new `videos/<id>.mp4` → within 30 s copied to `library/<channel>/<YYYY-MM-DD_HH-MM-SS_IST>__<id>/`
(video.mp4, thumbnail.jpg, youtube.json, metadata.json, audio/final_mix.m4a, audio/voice/*.wav, music, brief, factcheck,
captions, timing, qa) → auto upload as **private** draft (containsSyntheticMedia=true) → Approvals tab → Approve…
(Public / Unlisted / Schedule, type APPROVE) or publish in YouTube Studio.
Silent previews are `skipped`; videos without channel metadata are `unassigned` (listed, never uploaded).

Tabs: Overview (totals, channels table), Approvals, Videos, Channels (subs, views, 28-day views, watch hours,
avg view duration, daily chart, top videos), Costs (per month with free tier, rates), System (uptime, disk, settings, log).

Google Cloud setup: enable YouTube Data API v3 + YouTube Analytics API; OAuth consent screen "In production"
(Testing = refresh token expires in 7 days); unaudited projects keep API uploads private → publish in Studio.
LAN/phone access: set `DASHBOARD_PASSWORD` and `DASHBOARD_HOST=0.0.0.0` in `.env`, reinstall.
