# 004 — Packaging checks, outlier research, search phrases and next-part polls

Status: active   ·   Owner: Gaurav   ·   Related: spec 003 (growth engine), ADR 0009, `docs/HOOKS.md`
Source of the ideas: github.com/chaitanya7517/yt-agents (no licence file → ideas only, all code and text our own;
credited in each module docstring and in `docs/GROWTH.md`).

## Problem
Spec 003 ranks topics from hand-entered demand numbers and reviews videos only after they are public. We have no
measured way to find which competitor ideas over-perform, which words students actually search, whether a brief's
hook / title / thumbnail follow our own rules before render, or what the audience wants as the next part.

## Scope
- `growth/outliers.py`: lift = views ÷ the channel's own median views per format (Shorts ≤ 180 s vs long), videos
  ≥ 3 days old, ≥ 4 videos per format; competitor search via the dashboard OAuth; topic stubs for topics.json;
  our own videos' lift in `growth report`.
- `growth/keywords.py`: YouTube search-suggestion expansion with Marathi/English question words; score = Σ(10 − rank).
- `growth/packaging.py` + `docs/HOOKS.md`: WARN-only check of title length, greeting opener, 5 scored hooks, 10 titles
  over 5 angles, keyword position, 2 thumbnail ideas, from an optional `explainers/<id>/packaging.json`.
- `growth/poll.py`: read-only count of next-part votes in comments (one vote per commenter, latest wins).
- `explainer/qa.py`: a 360 px "phone test" sheet next to the contact sheet.

## Out of scope
Posting or pinning comments, any upload or publish change, Instagram, image generation, a second channel.

## Acceptance criteria
- **AC-1** Given videos of one channel, when scored, then lift = views / median of that format's videos ≥ 3 days old, and a
  format with < 4 such videos is skipped.
- **AC-2** Given lifts 5, 2, 1.5 and 1.2, then labels are huge, strong, mild and empty.
- **AC-3** Given outlier rows, when turned into topic stubs, then each has demand_views = views, a source link and fit/competitors left
  empty for the strategist (never invented).
- **AC-4** Given synced metrics and registered videos, when `growth report` runs, then it contains `lift.top`/`lift.bottom`
  and still returns with no data.
- **AC-5** Given seeds and a suggestion source, when ranked, then a phrase's score is Σ(10 − rank) over all expanded queries
  and `queries` counts the distinct queries that returned it.
- **AC-6** Given a brief with no packaging.json, when checked, then status is WARN and says what to write; a title over 60
  chars (without #Shorts) and a greeting opener each WARN.
- **AC-7** Given packaging.json with 5 hooks, 10 titles over all 5 angles, keyword in the first 40 chars, 2 thumbnail ideas
  with ≤ 4 words, emotion, not repeating the title, and scene 1 starting with the best hook ≥ 7/10, then status is PASS.
- **AC-8** Given comments, when counted, then "1", "२", "option 2" or a comment naming exactly one option is a vote; each
  author counts once (latest comment); a tie has no winner.
- **AC-9** Given a finished video, when `explainer qa` runs, then `report.json` has `phone_sheet` pointing to qa/phone.jpg.
- **AC-10** No new command writes to YouTube; packaging never BLOCKs (the policy gate still owns blocking).
