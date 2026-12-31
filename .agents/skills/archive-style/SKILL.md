---
name: archive-style
description: Make or restyle a Marathi Short/Reel in the hand-made "archive" look (paper + ink + one red, 12fps boil, marker annotations, pixel sprites, thermal silhouette, two-mascot metaphors, lofi foley). Use when asked for "Jordan style", "archive style", "hand-drawn style", or to analyse a reference reel's technique with reel_lab.
---

# Archive style videos

Read first: `docs/styles/ARCHIVE_STYLE.md` (rules, scene grammar, technique map). Example brief:
`explainers/archive-learning-rules/brief.json`. All normal pipeline rules from `marathi-explainer` still apply
(fact-check, sources, private uploads, ask before paid TTS).

## Make one
1. Topic → script as usual (`marathi-scriptwriter`), but cut every scene's voiceover to 1–2 short sentences.
2. Copy the `theme`, `music`, `host`, `captions` blocks from the example brief.
3. Lay out scenes with the grammar table (hook strike → thermal turn → sketch rules → pixel list → duo → close).
   Alternate `params.canvas`: paper / void / red. One annotation per scene.
4. Add `cues` with archive SFX on the words that trigger a drawing: `scribble`, `paper`, `shutter`, `thud`.
   `archive_sketch` circles its `mark` item on the cue with id `mark`.
5. `python -m explainer validate explainers/<id>` → `still` each scene near its end → Read the PNGs.
6. Draft: `MX_VOICE_PROVIDER=none python -m explainer build explainers/<id> --draft`.
7. Check the look objectively: `python -m tools.reel_lab.analyze videos/<id>.mp4` → expect mostly "on 2s",
   canvases alternating, cut↔sound sync ≥ 0.8. Then a real voice build (ask first if it costs money).

## Templates
`python -m explainer templates | grep archive_` — `archive_type`, `archive_sketch`, `archive_thermal`,
`archive_pixels`, `archive_duo`. `archive_thermal` with `src` needs the owner's own photo in `explainers/<id>/assets/`.

## Analyse a reference reel
`python -m tools.reel_lab.analyze <file.mp4|url> [more…] [--llm]` → `build/reel_lab/<name>/report.md`,
`contact_sheet.jpg`, `timeline.png`, `style_fingerprint.json`, and `compare.md` for several inputs.
URLs need `yt-dlp`; only download what the owner may download. `--llm` calls the Anthropic API (costs credits: ask first).
Without the file, the vidIQ connector's "watch short-form content" tool gives a scene-by-scene walkthrough.

## Don'ts
No copying a reference creator's characters, drawings, sounds or captions. No fades between scenes. No more than one
accent colour per scene. Never put Marathi text in Blender params.
