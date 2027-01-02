---
name: schedule-keeper
description: Keep each channel on its weekly rhythm — Marathi Sense 1 lesson + 3 Shorts, Fakt 60 Seconds 2 Shorts — report hit/missed weeks and the 8-week streak, list slots due this week, and keep at least 2 weeks of briefs queued. Use weekly (Monday), when a run fails, or when asked "are we on schedule".
argument-hint: "[channel id]"
---

# /schedule-keeper — same days, same time, at least 8 weeks

Channel: $ARGUMENTS (default both).

Targets live in `factory/schedule.json` `cadence` (Marathi Sense: lesson Sun, Shorts Tue/Thu/Sat; publish 18:00 IST)
and `factory/channels.json` `cadence` per channel (Fakt 60 Seconds: 2 Shorts, Mon/Fri). Change them only on
Gaurav's word, and keep both files in step.

1. `python -m growth cadence` → per channel: last 8 IST weeks (Mon–Sun) with lessons/Shorts published vs target,
   `streak_weeks`, `missed_weeks`, `due_this_week`, `queue_buffer` (enabled, not yet published) and `buffer_weeks`.
   Published = registered in the growth ledger. An upload that is not registered counts as missing: register it
   (`python -m growth register <id> <channel> --format shorts|longform --published YYYY-MM-DD --youtube-id X`).
2. Buffer < 2 weeks: write the next briefs now (`/series-episode` for शून्य ते AI parts, `/make-video` for others,
   Fakt 60 Seconds topics from its lane), each through fact-check, hook-pacing, repeat-guard and channel-separation,
   then add them to `factory/schedule.json` queue with the right `channel`.
3. A missed slot: find why (`/fix-daily-run` for a failed runner, gate BLOCK, QA failure) and fix the cause; do not
   double-publish later to "catch up" (volume limit 2 public/day in the gate).
4. Results are judged only after 8 consistent weeks: say how many weeks are left (`judge_after_weeks`).
5. Report in one short message: on track / behind, slots due this week, buffer, and the one thing that would fix it.

Never change publish mode, privacy or times on your own; never upload outside the runner's standing approval.
