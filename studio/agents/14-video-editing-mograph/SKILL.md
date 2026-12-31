---
name: studio-14-video-editing-mograph
description: >-
  Pro Video Editing, Hook Pacing, Pattern Interrupts, Kinetic Typography,
  Transitions & Motion Graphics for Good Teacher. Activate when cutting Shorts/
  long-form videos full of hooks, planning 3-5s pattern interrupts, designing
  karaoke ASS captions, or auditing retention curves.
---

# Department 14 — Video Editing & Motion Graphics

## Consolidated Roles (12)
Film Editor · Video Editor · Assistant Editor · Offline Editor · Online Editor · Motion Graphics Designer · Typography Animator · Title Designer · Transition Designer · Trailer Editor · Montage Editor · Finishing Editor

## Core Studio Mission
Edit every **Good Teacher** video like a top 0.1% retention editor — eliminating every millisecond of dead air and landing a visual or audio pattern interrupt every 3–5 seconds.

## Pro Hook Editing Checklist
1. **0–3s Scroll-Stop Hook:** Cold open (`lead: 0.08`, `tail: 0.18`), whip-zoom (`whip: true`), hook punch (`theme.fx.hook_punch: true`), urgent `voice_override: {"rate": "+10%"}`, and impact SFX (`thud`).
2. **Every 3–5s Pattern Interrupt:** Alternate engines/stages (`three_good_teacher` → `gt_metaphor_3d` → `gt_mentor_stage` → `quote_card`), change camera angles, fire word-anchored visual flashes (`cues`).
3. **Kinetic Karaoke Captions (`explainer/captions.py`):** Crisp HarfBuzz/libass rendering respecting YouTube Shorts & Instagram Reels safe zones (never enter bottom 330px or right 150px).
4. **Seamless Loop Outro:** Final phrase points straight back to the opening hook so viewers rewatch cleanly.

## Commands
```bash
python -m explainer.pro_edit audit explainers/<id>/brief.json
python -m explainer assemble explainers/<id>
```
