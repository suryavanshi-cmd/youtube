# Studio dashboard

One always-on local server: video library, private YouTube drafts, owner approval, per-channel analytics, cost estimates.

```
python -m dashboard serve            # http://127.0.0.1:8790  (worker + UI)
bash deploy/macos/install.sh         # install as always-on macOS service (launchd, KeepAlive, starts at login)
bash deploy/macos/install.sh stop    # stop + remove the service
python -m dashboard auth marathi_sense   # once per channel: pick that channel's Google account in the browser
python -m dashboard status | scan | sync | upload <key>
```

## Flow
1. `python -m explainer build explainers/<id>` writes `videos/<id>.mp4` + `.json` + `.jpg`.
2. Within 30 s the worker copies everything into
   `library/<channel>/<YYYY-MM-DD_HH-MM-SS_IST>__<id>/`:
   `video.mp4`, `thumbnail.jpg`, `youtube.json`, `metadata.json` (channel, exact IST time, voice, characters, cost),
   `audio/final_mix.m4a`, `audio/voice/*.wav`, `audio/music.wav`, `brief.json`, `factcheck.md`, `captions*.ass`,
   `timing.json`, `qa_contact.jpg`. A rebuild gets a new timestamped folder; nothing is overwritten or deleted.
3. If the channel is authorized and auto-draft is on, it is uploaded to YouTube as **private** with
   `containsSyntheticMedia` set and the made-for-kids answer from the brief. Silent previews are never uploaded.
4. You approve in the dashboard (Approvals → Approve… → Public / Unlisted / Schedule, type `APPROVE`), or publish in Studio.
   Unaudited Google Cloud projects: YouTube keeps API uploads private — publish those in Studio.

## Analytics
Every 6 h (Refresh stats for now): subscribers, total views, video count, last-28-day views, watch hours,
average view duration, net subscribers, top videos, per-video views/likes/comments. Quota: ~5–10 units per channel per refresh
(of 10,000/day).

## Costs
`dashboard/pricing.json` (as of 2026-12-10): Google Chirp 3 HD $30 / 1M chars after 1M free per month;
Sarvam Bulbul v3 ₹30 / 10K chars; YouTube API free. A 2.5-min video ≈ 2,200 chars ≈ ₹6 at list price; on Google it stays
inside the free 1M chars/month (~450 videos). Edit `usd_to_inr` and rates there.

## Security
Binds 127.0.0.1. To open it on your LAN/phone set `DASHBOARD_PASSWORD` in `.env` and `DASHBOARD_HOST=0.0.0.0`
(Basic auth; POSTs need the `X-Studio` header). Tokens: `secrets/youtube/<channel>.json` (gitignored, chmod 600).
