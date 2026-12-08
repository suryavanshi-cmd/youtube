# 0002 — Burn Marathi text with libass

Status: accepted · Date: 2026-12-07

## Context and problem
Blender text objects do not shape Devanagari conjuncts; captions must look identical across engines.

## Considered options
1. ASS subtitles burned by ffmpeg/libass (HarfBuzz shaping). 2. Pre-rendered PNG text in Blender. 3. Canvas-only captions.

## Decision outcome
Option 1 for headlines and karaoke captions. Canvas templates may draw Marathi labels (Chrome shapes them). Blender params stay Latin/digits.

## Consequences
+ Correct Marathi everywhere, karaoke via `\kf`. − ffmpeg must be built with libass (`python -m explainer setup` checks).

## Confirmation
`explainer/brief.py` rejects Devanagari in Blender params; `setup` reports libass.
