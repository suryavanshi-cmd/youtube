# 0013 — Factory videos go live as scheduled public with a 24-hour cancel window

- Status: accepted (Gaurav, decision card 2026-12-14)
- Refines: 0004 (uploads are private; a human publishes)

## Context
Gaurav wants finished videos to go live without pressing publish on each one, but a bad render or wrong fact must
still be stoppable.

## Decision
The scheduled factory (`factory/cloud_scheduler.py`) uploads each video that passed QA **and** the growth policy gate
(ADR 0009, no BLOCK) as private with `publishAt` = the first 18:00 IST at least 24 h later, and declares
altered/synthetic content (`containsSyntheticMedia`). YouTube makes it public at that time unless the owner cancels
in Studio. A BLOCK, a silent build, or `publish.mode: "private"` keeps the old private-draft behaviour. Agents working
interactively still may not publish (guard-upload hook); this standing approval covers only the scheduled runner.

## Consequences
The owner gets one day to watch each video. Turning it off is one line in `factory/schedule.json`
(`"publish": {"mode": "private"}`). Spec: `specs/006-scheduled-publish`.

## Confirmation
`tests/test_cloud_scheduler.py` (spec 006 AC-1…AC-6): publish time, gate → private on BLOCK, silent builds stay private,
`--publish-at --approve-publish --synthetic-media` only for scheduled uploads, `containsSyntheticMedia` set by upload.py.
