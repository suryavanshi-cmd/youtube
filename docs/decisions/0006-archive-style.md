# 0006 — "archive" visual style: a third theme, not a fork of cartoon

Status: accepted · Date: 2026-12-10

## Context and problem
We want a hand-made, editorial look (paper/void canvases, 3 colours, 12 fps boil, hard cuts, tactile foley) studied
from top Instagram motion designers, for मराठी सेन्स. It must not change existing neon or cartoon videos.

## Options
1. New templates only, each drawing its own background → no shared grime, inconsistent cuts.
2. **`theme.style = "archive"`**: runtime draws paper/void background, grain, scanlines, dust and hard-cut transitions;
   templates `archive_*` draw content. Captions get an archive style (paper sticker box). Music gets `mood: "lofi"` and
   new cue SFX (`scribble`, `paper`, `shutter`, `thud`).
3. Render in After Effects → breaks the code-generated pipeline (ADR 0001).

## Decision outcome
Option 2. `ARCHIVE` implies `CARTOON` in the runtime so all hand-drawn helpers and no-glow rules apply; boil runs at 12/s
instead of 8/s only when ARCHIVE is set. All new brief fields are optional literals, so every existing brief validates.

## Consequences
+ Any existing template can be used inside an archive video (it inherits the paper/ink look).
− `archive_thermal` with a photo does a one-time pixel pass at scene init (≈20 ms).

## Confirmation
`tests/test_archive_style.py`: templates registered, example brief validates, archive captions use the box style,
lofi music + new SFX render. Neon (`zero-to-ai` scene 2) and cartoon (`fastest-cpu-gpu-2026` scene 3) stills were
pixel-identical before/after the runtime change (2026-12-10).
