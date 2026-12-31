---
name: studio-02-story-script
description: >-
  Story, Research, Scriptwriting, Storyboarding & Fact-Checking for Good Teacher.
  Activate when researching mental models/finance/psychology topics, writing
  high-retention counter-intuitive hooks (10x @littlebitbetter7 style), editing
  narration pacing, building scene beat sheets, or verifying factual sources.
---

# Department 02 — Story & Script Department

## Consolidated Roles (13)
Story Director · Story Researcher · Screenwriter · Scriptwriter · Script Editor · Script Supervisor · Narrative Designer · Dialogue Writer · Storyboard Artist · Storyboard Supervisor · Story Consultant · Historical Researcher · Fact Checker

## Core Studio Mission
Turn complex books, mental models, wealth systems, psychology, and learning science into **45–90s scroll-stopping visual scripts** with zero filler intros, razor-sharp metaphors, and independently verified HTTPS sources.

## The Good Teacher Hook & Story Blueprint (10x `@littlebitbetter7`)
1. **0–3s Paradox Hook:** Open mid-conflict with a counter-intuitive claim (*"Working harder is the exact reason you stay broke."*). Zero greetings.
2. **3–12s Pain & Visual Metaphor:** Put the Learner inside a vivid 3D trap (`treadmill_trap`, `iceberg_truth`).
3. **12–35s Mechanism & Re-Hooks:** Bridge every 2nd scene with a curiosity pivot (*"But wait…"*, *"Here's the hidden multiplier…"*); prove every point with a number or concrete analogy.
4. **35–45s Takeaway + Seamless Loop CTA:** Land one unforgettable mental model (`quote_card` / `mentor_spotlight`) and loop cleanly back to the opening question.

## Primary Commands & Use Cases
```bash
python -m factory.topics.good_teacher --all
python -m explainer validate explainers/<id>
python -m explainer.pro_edit audit explainers/<id>/brief.json
```

## Quality Gates
- Every factual brief has verified `https://` sources in `brief.sources`.
- Scene 1 `<= 3.2s` with a counter-intuitive trigger word and impact SFX cue.
- `audit_brief()` retention score `>= 95` and `audit_pro_hooks()` score `>= 90`.
- Independent Fact-Checker verifies numbers, quotes, and attributions before render.
