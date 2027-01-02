---
name: analytics-review
description: Weekly YouTube Analytics review for Marathi Sense and Fakt 60 Seconds — CTR, average view %, retention drop points, subscribers per 1k views, lift vs our own median — turned into concrete fixes and next topics. Use weekly, 48 h after an upload, or when asked "what is working".
argument-hint: "[channel id, default marathi_sense]"
---

# /analytics-review — click-through and retention, then decisions

Channel: $ARGUMENTS (default `marathi_sense`; also `fakt_60_seconds`).

0. Needs the channel's analytics OAuth on the Mac. If `python -m growth sync <channel>` says there is no token, stop
   and tell Gaurav the one step: `cd ~/youtube-automation && python -m dashboard auth <channel>` and click Allow.
   Never invent metrics; without data say "no data yet" and list what is missing.
1. Sync (Mac): `python -m growth sync <channel>` (90 days). Then `python -m growth report`, `python -m growth lift`.
2. Per video ≥ 48 h old, `python -m growth review <id>`: it flags low thumbnail CTR, weak first-30-s retention,
   the steepest retention drop (mapped to the scene playing then) and low subscriber conversion.
3. Read results against our own median (lift), not raw views. Rules of thumb (docs/GROWTH.md): CTR problem →
   title-thumbnail-review; early drop → hook-pacing on that brief; mid-video drop at scene N → tighten / re-hook
   scene N; good retention but few subs → stronger series tease and CTA (series-funnel).
4. Hand the numbers to the `channel-analyst` agent for queue changes and to the `growth-strategist` agent for next
   topics (`growth/data/topics.json`, `growth rank`). Topics must respect channel-separation lanes.
5. Write `growth/data/review-YYYY-MM-DD.md`: top 3 and bottom 3 by lift with the one reason each, the 3 fixes to
   make this week (video, change, expected effect), and 3 next topics. Judge the format only after 8 consistent
   weeks (schedule-keeper).

Read-only on YouTube. Fixes to already-public videos (title/thumbnail swaps) are proposals for Gaurav, not actions.
