---
name: hook-pacing
description: Check and fix a brief's hook and retention pacing — hook spoken within 3 s with on-screen text from frame 1, and a new scene or question at least every 25–40 s. Use before voicing/rendering any Short or lesson, after a script edit, or when analytics show an early drop.
argument-hint: "<explainers/id> [more ids]"
---

# /hook-pacing — hook in 3 s, a new beat every 25–40 s

Targets: $ARGUMENTS (default: every enabled entry of `factory/schedule.json` not yet built).

1. Run `python -m growth pacing explainers/<id>`. It reads `build/<id>/timing.json` when the scene count matches
   (real voice length) and otherwise estimates from the voiceover, so it is free to run before any TTS is paid for.
   `source: estimate` means ±20 %: re-check after `voice`.
2. Hook (`hook_ends_at` > 3 s, or no on-screen text in scene 1): rewrite sentence 1 of scene 1 as ONE short sentence
   (≤ 8 words) using a formula from `docs/HOOKS.md` (paradox, number, their_question, mistake…). No greeting, no
   channel name, no subscribe ask before it. Put the promise on screen from frame 1 (`ost`, or the template's
   `lines` / `label` / `title`). Keep `spoken_voiceover` in step with `voiceover`.
3. Long gaps (`long_gaps`): at that timestamp add a re-hook — a new question in the voiceover ("पण मग …कसं?"), a
   new scene with a fresh picture, or rising stakes ("आणि इथेच खरी गंमत आहे"). Lessons aim for one every 25–40 s
   (`docs/STRATEGY.md`, retention-architect). Never pad: split a long scene in two rather than add filler.
4. If `growth review <id>` (synced analytics) names a drop at scene N, fix that scene first, whatever this check says.
5. Changing a voiceover invalidates its voice clip: run `voice` again before `render` (AGENTS.md). Facts in the new
   lines must already be in `research.md`; otherwise the fact-checker re-checks before the final render.
6. Re-run `pacing` and `python -m growth package explainers/<id>` until both have no hook warnings.

Report per video: hook time before → after, gaps fixed, and any warning you chose to leave (with the reason).
Stay in simple Marathi with English technical words; no presenter character; edits are to the brief only.
