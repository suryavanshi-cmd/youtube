---
name: channel-separation
description: Keep Marathi Sense (AI / computer / tech lessons) and Fakt 60 Seconds (how everyday things work, 60 s science Shorts) on different topics so they never compete for the same viewer or search phrase. Use when choosing a topic, before queuing a brief, and in the weekly review.
argument-hint: "[<topic or explainers/id>]"
---

# /channel-separation — two channels, two lanes

Target: $ARGUMENTS (a topic idea, a brief, or nothing = the whole queue).

Lanes are in `factory/channels.json` → `lane` (`own` terms, `not` terms) per channel:
- **Marathi Sense**: AI, computers, chips, coding, how AI tools work; lessons + Shorts.
- **Fakt 60 Seconds**: everyday objects and systems (UPI, fridge, train brakes, mobile tower, QR, battery);
  60 s Shorts, 2/week; never an AI topic (Gaurav, 2026-12-15).

1. `python -m growth repeats --scope queue` → `separation`: `off-lane` (a brief's title/tags hit its own channel's
   `not` list) and `same topic` (titles of the two channels share a specific lane term, or the scripts are ≥ 0.55
   similar). `--scope all` audits published history too (old videos stay; just don't add more in the wrong lane).
2. A new idea: decide the lane first. Everyday object → Fakt 60 Seconds; how a technology/AI works → Marathi Sense.
   Mixed ("AI in your phone camera"): the main question decides — "how does AI see?" is Marathi Sense; "how does a
   camera sensor work?" is Fakt 60 Seconds. Never make the same topic on both.
3. Off-lane brief already in the queue: propose moving it (change `channel` in brief + queue entry) or re-angling it.
   Moving a video between channels or dropping one is Gaurav's decision: one card with the options.
4. New lane terms: add them to `lane` when a topic family appears (keep both lists mirrored), never to silence a hit.
5. Re-run `repeats`; the separation list should be empty for the queue.

Report the conflicts and your recommended lane for each, with the one-line reason.
