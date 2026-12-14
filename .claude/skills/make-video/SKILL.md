---
name: make-video
description: End-to-end Marathi explainer video from a topic — research, script, independent fact-check, scenes, render, QA, upload metadata. Use when the user gives a topic and wants a finished video.
argument-hint: "<topic in Marathi or English> [--style cartoon|neon] [--length short|deep]"
---

# /make-video — orchestrate the pipeline

Topic and options: $ARGUMENTS

You are the orchestrator. Subagents cannot start other subagents, so YOU run each stage, pass the outputs on,
and check gates. Keep the user posted in one line per stage. Read `docs/STRATEGY.md` once at the start.

## 0. Plan (no tools that cost money yet)
- Pick `id` (kebab-case English), style (default cartoon + `host.mode: half`), length (short ≤ 60 s, deep ≤ 180 s),
  channel (`marathi_sense` unless told). Create the folder: `python -m explainer new <id> --channel <ch>`.
- If the topic is time-sensitive ("latest", prices, rankings), note today's date for the researcher.

## 1. Research → `topic-researcher`
Gate: `explainers/<id>/research.md` has ≥ 5 sourced facts and 3 hooks. Otherwise re-run with the gaps listed.

## 2. Script → `marathi-scriptwriter`
Gate: `python -m explainer validate explainers/<id>` passes; `python -m explainer audit explainers/<id>` has no errors;
scenes 8–20; every scene has an analogy or a number; every process has a flow/diagram scene.

## 3. Fact-check → `fact-checker` (independent; give it only the brief path)
Gate: verdict PASS. On FAIL, send the fixes to `marathi-scriptwriter`, then fact-check again (max 2 loops).

## 4. Scenes → `scene-director` (+ `blender-artist` only if a new 3D template is needed)
Gate: validate passes; the director looked at a `still` of every scene; no template repeats back-to-back.

## 5. Voice
Default: the series voice (Google Chirp 3 HD Charon, ADR 0010). If its key is missing or the user wants another voice,
run the `pick-voice` skill; never guess API keys. A real voice run is paid: confirm once with the user.
Then `python -m explainer voice explainers/<id>`; if total > `max_seconds`, send the longest lines back to the scriptwriter.

## 6. Build + QA → `render-qa`
Gate: `build/<id>/qa/report.json` ok, contact sheet reviewed, LUFS −14 ± 2.

## 7. Package → `publisher`
Output: `videos/<id>.mp4`, `videos/<id>.json`, and the private upload command. Do not upload.

## 8. Definition of done
Check `specs/002-video-done/spec.md` AC-1…AC-7 and list each with its evidence.

## Finish
Tell the user: video path, length, voice used, 1-line summary of what's in it, sources count, and the upload command.
If anything was skipped (no TTS key, Blender missing), say so plainly.
