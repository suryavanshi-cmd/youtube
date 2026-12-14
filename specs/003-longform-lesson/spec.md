# 003 — Long-form lesson briefs (learning-science format)

Status: active   ·   Owner: Gaurav   ·   Related: research report "Long form teaching channel system" (project files, 2026-12-14)

## Problem
The channel's main product moves to weekly 12–15 minute 16:9 lessons. Research says these only teach when they
state the common misconception first, pre-teach key terms, ask questions inside the video and end with a recap quiz.
Nothing in the brief makes a lesson include these, and nothing stops a title from promising "IQ" or "guaranteed marks",
which is misleading under ASCI/CCPA rules and YouTube's spam policy.

## Scope
- New optional `lesson` block in a brief: `misconception`, `key_terms`, `chapters`, `next_episode`.
- `strategy: "longform_lesson"` turns on the lesson rules.
- Two canvas templates: `pause_question`, `recap_quiz`.
- A claim-safety check on title, title variants, description and voiceover of every brief.

## Out of scope
- Chapter timestamps in the description (needs real audio timing; later).
- Analytics of quiz answers.

## Acceptance criteria
- **AC-1** Given a brief with `strategy: "longform_lesson"` and no `lesson` block, when it is validated, then it fails naming `lesson`.
- **AC-2** Given a long-form lesson brief, when it has fewer than 2 `pause_question` scenes or no `recap_quiz` scene, then validation fails saying which is missing.
- **AC-3** Given a long-form lesson brief, when its format is portrait (height ≥ width), then validation fails (lessons are 16:9).
- **AC-4** Given a lesson block, when `key_terms` has fewer than 2 or more than 6 items or `chapters` fewer than 2, then validation fails.
- **AC-5** Given any brief, when its title, a title variant, its description or a voiceover promises IQ, brain power, guaranteed results, "100%" marks/success or toppers/ranks, then validation fails naming the phrase.
- **AC-6** Given a `pause_question` scene, when `answer` is not a valid index into `options`, then validation fails.
- **AC-7** Every existing brief in `explainers/` still validates.

## Verification
`python -m unittest tests.test_lesson -v` covers AC-1..AC-6; AC-7 by `tests.test_lesson.LessonTests.test_existing_briefs_still_valid`.
Template look: stills of both templates in 16:9 and 9:16 (checked 2026-12-14).
