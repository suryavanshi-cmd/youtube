---
name: series-funnel
description: Link every video into the next one — Shorts point to the full weekly lesson, each series part teases the next part, every part sits in its series playlist, and long lessons end with a next step. Use when finishing a series part or a Short, before publishing, or to audit the whole funnel.
argument-hint: "[<explainers/id> | --map]"
---

# /series-funnel — one view leads to the next

Target: $ARGUMENTS (`--map` or nothing = whole channel).

Strategy (ADR 0009): Shorts are for discovery; one 12–15 min lesson a week builds the 8,000 long-form watch hours
needed for YPP from Feb 2027. Each Short sends viewers to a lesson, each part to the next part.

1. `python -m growth funnel --map` → series parts in order, `missing_parts`, `shorts_without_lesson`.
   `python -m growth funnel explainers/<id>` → that video's warnings.
2. Series part: the last scene's voiceover teases the next part concretely ("पुढच्या भागात — AI आपलं ऐकतं कसं?"),
   then the Gen Z CTA (subscribe / like / follow for the next part). The description names the series
   ("शून्य ते AI — भाग N"). Add `"playlist": "शून्य ते AI — सगळे भाग"` (lessons: "शून्य ते AI — पूर्ण धडे") to
   `explainers/<id>/publish.json`. Final part of a series: `"final_part": true` and point to the next series instead.
3. Short with a lesson: description line `पूर्ण धडा (१२ मिनिटं): {{LONG_URL}}` and `"long_video": "<lesson id>"` in
   publish.json; the publisher fills the link once the lesson is public. Pick the lesson that answers the Short's
   open question. A series Short without a lesson yet is fine: the next part is its funnel.
4. Long lesson: last scene names the next lesson or part; description lists the related Shorts.
5. Playlists and end screens are set by hand in YouTube Studio (no API writes from here): give Gaurav the list
   "video → playlist, end-screen target, pinned-comment text". Missing parts (e.g. part 12) go to the schedule keeper.
6. Re-run `funnel`; then `python -m growth gate explainers/<id>` as always before anything goes public.

Never change upload privacy, never upload. Edits are to briefs, publish.json and descriptions only.
