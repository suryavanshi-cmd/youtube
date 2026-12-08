# 001 — Measured Marathi audio ↔ animation synchronisation

Status: proposed · Owner: Gaurav · Source: `codex/AUDIO_SYNC_ANALYSIS.md`, `codex/ROADMAP_AND_QA.md` (tasks MS-01…MS-10).
This spec restates that plan as acceptance criteria; the plan itself is unchanged and stays in `codex/`.

## Problem
Scene-level timing is audio-first, but word timing is estimated for Sarvam/Google, timing can go stale when a brief
changes with the same scene count, and QA cannot prove narration is present and aligned.

## Out of scope
New renderers, AI video generation, publishing automation (MS-10 is separate authorised work).

## Acceptance criteria
- **AC-1 (MS-01)** Given the GPU deep-dive brief, when the baseline is captured, then timing.json, WAVs, final media and errors are kept untouched for comparison.
- **AC-2 (MS-02)** Given an existing build, when voiceover text, voice, model or fps changes with the same scene count, then stale timing is rejected and only changed scenes are re-synthesised.
- **AC-3 (MS-03)** Given measured word timings, when any are non-monotonic, out of range, overlapping or low-confidence, then validation fails; estimated timings are allowed for previews only and labelled as such.
- **AC-4 (MS-04)** Given candidate Marathi voices, when a native speaker compares samples, then the chosen provider/aligner is recorded in a decision before it is added.
- **AC-5 (MS-05)** Given a repeated word in one scene, when a semantic cue targets it, then the cue has a unique ID and HTML and Blender resolve it to the same scene-local frame.
- **AC-6 (MS-06)** Given a final video, when QA runs, then it checks no missing speech, no unexpected overlap, stream durations via ffprobe, and caption/cue timing.
- **AC-7 (MS-07)** Given an interrupted build, when it reruns, then writes are atomic, unchanged scenes are reused and outputs are content-addressed.
- **AC-8 (MS-08)** Given CI, when it runs offline, then a synthetic WAV fixture regression suite passes with no secrets and no publishing.
- **AC-9 (MS-09)** Given the full 19-scene video, when verified, then median/p95/max cue error and native-speaker approval are recorded in the QA manifest.

## Unchanged behaviour
Code-generated visuals, existing CLI commands, private-by-default upload, all current briefs validating.

## Verification
Per-AC tests in `tests/` named `test_ac<n>_*`, plus the QA manifest for AC-6 and AC-9.
