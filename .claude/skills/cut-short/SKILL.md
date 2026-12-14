---
name: cut-short
description: Make a ≤60-second YouTube Shorts / Reels cut from an existing long explainer by reusing a subset of its scenes, voice and renders — no new script, no new TTS cost. Use when the owner asks for a 60s / short / teaser version of a video.
argument-hint: "<explainers/source-id> [target seconds, default 60]"
---

# /cut-short — 60-second cut from a deep video

Source and target: $ARGUMENTS

1. Read `explainers/<src>/brief.json` and `build/<src>/timing.json` (real per-scene durations, lead included).
   No timing.json → the source was never voiced; say so and stop (a cut must not trigger new paid TTS silently).
2. Pick scenes: hook first, then the 3–5 scenes that carry the core idea with the strongest visuals, a recap/list
   scene if it fits, and the outro. Sum real durations; aim 55–60 s (`max_seconds: 65`). Never reorder lines
   so that a sentence refers to something cut ("वर पाहिलं तसं…") — drop or pick another scene instead.
3. Create `explainers/<src>-60s/brief.json`: copy the source brief, keep only the chosen scenes **unchanged**
   (voiceover, spoken_voiceover, template, params), `id: <src>-60s`, `format.max_seconds: 65`.
   Pin `voice` to what the source was **actually built with** (check `build/<src>/timing.json` / its voice clips),
   otherwise the cached clips won't be reused.
4. Packaging: new `title` (curiosity hook in first 50 chars, "६० सेकंदात", ends with `#Shorts`), shorter
   `description` with a pointer to the full video, same `sources` minus any no longer used. Copy `factcheck.md`
   rows for the kept claims into the cut's `factcheck.md` (line 1 `PASS`).
5. `python -m explainer validate explainers/<src>-60s`, then build reusing caches (`render-qa` agent).
   Check length ≤ 60 s for Shorts and that the hook starts moving in the first 0.3 s.
6. Flags `rights_confirmed` / `synthetic_media_reviewed` only on the owner's yes (or `AUTO_FLAGS` standing yes for series videos).
Hand over: path, length, kept scenes, and the private upload command (`publisher`).
