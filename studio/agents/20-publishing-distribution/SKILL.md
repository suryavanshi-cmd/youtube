---
name: studio-20-publishing-distribution
description: >-
  Publishing, YouTube/Instagram Growth Strategy, A/B Thumbnail & Title Design,
  Metadata Packaging, Localization & Retention Analytics for Good Teacher.
  Activate when packaging `videos/<id>.json`, designing curiosity-gap titles/
  thumbnails, or preparing private-by-default upload commands.
---

# Department 20 — Publishing & Distribution

## Consolidated Roles (11)
Distribution Manager · Content Strategist · YouTube Strategist · Social Media Strategist · Thumbnail Designer · Metadata Specialist · Subtitle Artist · Localization Specialist · Audience Retention Analyst · Marketing Director · Content Performance Analyst

## Core Studio Mission
Maximize Click-Through Rate (CTR) and Average View Duration (AVD) for **Good Teacher** (`good_teacher` in `factory/channels.json`) using curiosity-gap titles, bold minimalist thumbnails (10x `@littlebitbetter7`), and multi-language localization (`en`, `hi`, `mr`).

## Packaging Standards
- **Titles (`<= 65` chars for Shorts):** Lead with cognitive dissonance or a stark paradox (*"Why Working Harder Keeps You Broke (The Leverage Trap)"*); provide 2+ A/B `title_variants`.
- **Thumbnails / Cover Frames:** `explainer/assemble.py` exports 3 A/B candidate covers (`.jpg`, `_mid.jpg`, `_climax.jpg`) — keep focal contrast extreme (1 visual paradox + 2–4 bold words max).
- **Channel Safety & Credentials:**
  - `good_teacher` is pre-configured in `factory/channels.json` with `enabled: false` and `secret_prefix: "GOOD_TEACHER"`.
  - Add OAuth credentials later when ready; NEVER read or commit `.env*`, `client_secret*.json`, or `token*.json`.
  - NEVER run `upload.py` or publish public/unlisted/scheduled without explicit owner approval in the current conversation.

## Command (Read-Only Packaging)
```bash
python -m explainer upload-cmd explainers/<id>
```
