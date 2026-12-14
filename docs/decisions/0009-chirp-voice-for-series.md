# 0009 — Google Chirp 3 HD as the voice for the शून्य ते AI series and daily cloud videos

Status: accepted · Date: 2026-12-10 · Refines: 0003

## Context and problem
The owner chose Google Chirp 3 HD (`mr-IN-Chirp3-HD-Charon`) for the series (commit 5e1d072) and the twice-daily
cloud workflow (PR 5) uses `GOOGLE_TTS_API_KEY`. ADR 0003 still named Sarvam as the default, so agents recommended
the wrong provider first.

## Considered options
1. Keep Sarvam first everywhere. 2. Chirp for series/daily videos, Sarvam still an option for one-off videos. 3. Chirp everywhere.

## Decision outcome
Option 2. Series and daily cloud briefs copy the voice block of `explainers/zero-to-ai-06-chatgpt` (google, Charon).
`pick-voice` recommends Chirp first, then Sarvam, then the owner's own recording; Edge for free drafts.

## Consequences
+ One consistent series voice; one API key in CI. − Chirp returns no word timings, so caption/lip timing stay estimated
(AGENTS.md "Non-obvious", spec 001).

## Confirmation
`explainers/zero-to-ai-0*/brief.json` voice blocks; the `series-episode` skill and `daily-video.yml` prompt name the same voice.
