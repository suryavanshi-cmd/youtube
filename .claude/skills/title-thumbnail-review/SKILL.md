---
name: title-thumbnail-review
description: Review a video's title and thumbnail together with a "would I click?" score from a real viewer's point of view on a phone, alongside the HOOKS.md rules, and pick the best honest pair. Use before render/upload, when CTR is low in analytics, or when Gaurav asks to check a title or thumbnail.
argument-hint: "<explainers/id>"
---

# /title-thumbnail-review — would a real person click this?

Target: $ARGUMENTS.

1. `python -m growth package explainers/<id>` — the HOOKS.md checks (title ≤ 60 chars, keyword in the first 40, 10
   titles over 5 angles, 2 thumbnail ideas ≤ 4 words, hook score ≥ 7). Fix what it reports in `packaging.json`.
2. Look at the thumbnail as it appears: `build/<id>/qa/phone.jpg` (360 px phone test) or the thumbnail PNG. Read it.
3. Pick 3 viewers from our audience (e.g. "12th student in Satara", "IT worker in Pune", "parent in Nashik") and,
   for the 3 best title+thumbnail pairs, score 0–2 each: `clear` (what is it about in 1 s), `curious` (an open
   question), `honest` (the video delivers exactly this), `readable` (phone size, ≤ 4 big words, high contrast),
   `for_them` (this viewer cares). Write them to `packaging.json` → `click_test` (format in `growth/packaging.py`)
   with `would_click` and one line of why.
4. Re-run `growth package`: best pair ≥ 7/10, `honest` = 2, and the brief title equals the winning title.
   Honest beats clicky: no fake numbers, no "shocking", no faces/emotions the video does not show, no presenter.
5. Title and thumbnail say different things with the same promise; the hook line (scene 1) confirms it in 3 s.
6. Ask Gaurav for his honest "would I click?" on the top 2 pairs (one decision card). His pick wins.
7. Low CTR on a live video (analytics-review): propose a new pair; swapping it in Studio is Gaurav's call.

No paid image generation unless `python -m growth premium-check` says ok and Gaurav approved (₹1000/month cap).
