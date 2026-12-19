---
name: repeat-guard
description: Find near-repeat videos across both channels (Marathi Sense and Fakt 60 Seconds) before they are rendered or published — reused scripts, same template order, near-identical titles — and fix or declare them. Use before adding a brief to the queue, before a batch render, and weekly.
argument-hint: "[--scope queue|all]"
---

# /repeat-guard — no near-copies (YouTube's repetitive / inauthentic-content policy)

Scope: $ARGUMENTS (default `queue` = enabled entries of `factory/schedule.json`; `all` audits every brief).

1. `python -m growth repeats --scope queue` (exit 2 on BLOCK). It scores every pair of briefs with the policy gate's
   own similarity (voiceover 4-grams × 0.6 + scene-template order × 0.4) plus title similarity.
   - **BLOCK** (same channel ≥ 0.80): the gate will refuse it at publish time. Keep one; rewrite or drop the other.
   - **WARN** (≥ 0.55, near-identical titles, or the same script on the other channel): make it add new value —
     a different question, example, object, or depth — or drop it.
   - **VARIANT**: declared with `"variant_of": "<id>"` in publish.json (a 60 s cut of a lesson). Allowed, but publish
     only one of them per channel unless the cut adds new value.
2. A new topic idea: compare it with existing titles before writing (`grep -h '"title"' explainers/*/brief.json`).
   Re-explaining a past topic is fine only with a new angle stated in one line in research.md.
3. Template variety: the same scene-template sequence in many videos reads as mass-produced. Vary openers and
   middle visuals (scene-director) when similarity comes mostly from templates.
4. Never bypass: do not lower thresholds, edit `growth/policy.py` limits, or declare a false `variant_of` to pass.
5. Run `python -m growth gate explainers/<id>` on anything you changed.

Report: pairs found, what you changed or recommend dropping, and pairs left for Gaurav to decide (one card).
