# 007 — Growth skills: one agentic skill per channel-growth strategy

Status: active   ·   Owner: Gaurav   ·   Related: spec 003 (growth engine), spec 004 (packaging), ADR 0009, docs/GROWTH.md
Asked by Gaurav on 2026-12-15 ("make agentic skills for these… each") for the coordinator's growth advice:
win click-through and retention on every upload.

## Problem
The growth advice (3 s hook and re-hooks, Shorts → weekly lesson funnel, series + playlists, no near-repeats,
analytics review, first-hour comments, sharing, consistency, honest title/thumbnail review, two channels in
separate lanes) existed only as text. Nothing checked it per video, and nothing produced the drafts Gaurav needs.

## Scope
Nine Claude Code skills in `.claude/skills/`: hook-pacing, series-funnel, repeat-guard, analytics-review,
comment-replies, share-kit, schedule-keeper, title-thumbnail-review, channel-separation. They reuse the existing
`growth` commands (gate, package, review, sync, lift, report, rank, poll) and add small read-only helpers:
`growth pacing | funnel | repeats | cadence | comments | sharekit`, a `click_test` check in packaging.json, and
`lane` / `cadence` entries in `factory/channels.json`.

## Out of scope
Posting comments or replies, pinning, hearting, posting to WhatsApp / Instagram, changing playlists or end screens via
the API, changing upload privacy or publish times, lowering any policy-gate threshold.

## Acceptance criteria
- **AC-1** Given a brief whose sentence 1 of scene 1 ends after 3 s (or whose scene 1 shows no text), when `pacing`
  runs, then it WARNs; a hook ending by 3 s with text on screen passes.
- **AC-2** Given more than 40 s without a new scene or a question in the voiceover, then `pacing` lists that gap; a
  question sentence inside a scene counts as a beat.
- **AC-3** Given `build/<id>/timing.json` with the brief's scene count, then real timings are used (`source: timing`),
  otherwise estimates (`source: estimate`).
- **AC-4** Given two briefs of the same channel with policy similarity ≥ 0.80, then `repeats` reports BLOCK (exit 2);
  across channels the same pair is a WARN.
- **AC-5** Given a pair declared with publish.json `variant_of`, then it is reported as VARIANT, not flagged.
- **AC-6** Given a brief whose title/tags hit its channel's `lane.not` terms, then `separation` reports it off-lane;
  scope `queue` checks only enabled queue entries.
- **AC-7** Given titles on the two channels sharing a specific lane term, then `separation` reports the same topic;
  sharing only a generic term (AI, computer) does not.
- **AC-8** Given a series part, then `funnel` WARNs when the last scene has no next-part tease, the description does
  not name the series, or publish.json has no `playlist`.
- **AC-9** Given a standalone Short, then `funnel` WARNs without a full-lesson pointer in the description and a
  `long_video` in publish.json; a series Short is funnelled by its next part.
- **AC-10** `funnel --map` lists missing part numbers per series.
- **AC-11** `cadence` counts published videos per IST week (Mon–Sun) against each channel's target; weeks before the
  channel's first registered upload are not counted as missed.
- **AC-12** The streak counts consecutive weeks that hit the target; the unfinished current week does not break it.
- **AC-13** `cadence` lists the slots still due this week and WARNs when the queue holds < 2 weeks of videos.
- **AC-14** `comments` triage skips spam, comments already answered by the owner and our own; questions come first,
  then by likes.
- **AC-15** No code in comments / sharekit posts, edits, deletes or moderates anything.
- **AC-16** Marathi question words (कसं, का, किती…) are detected as questions.
- **AC-17** `sharekit` builds WhatsApp, Instagram and college-group messages only from brief text, with the link or
  `{{VIDEO_URL}}`.
- **AC-18** `sharekit` writes `explainers/<id>/share.md` marked as drafts that are never auto-posted.
- **AC-19** A packaging.json `click_test` WARNs when the best pair scores < 7/10, is not fully honest, or is not the
  brief's title; without `click_test` spec 004 behaviour is unchanged.
- **AC-20** Each of the nine skills exists with front matter whose `name` matches its folder.

## Verification
`python -m unittest tests.test_growth_ops -v` (one test per AC, named `test_acN_…`); full suite green.
