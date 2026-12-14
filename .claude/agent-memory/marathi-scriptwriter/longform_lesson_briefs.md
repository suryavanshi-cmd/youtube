---
name: longform-lesson-briefs
description: Gotchas when writing 16:9 longform_lesson briefs (zero-to-ai L-series): lowercase id vs folder, seconds estimate, Kalam 5 in OST
metadata:
  type: project
---

Long-form lesson series "zero-to-ai-L0x" started 2026-12-14 (L01 bits/binary, 66 scenes, ~786 s planned).

- Brief `id` must match `[a-z0-9-]`; folder `explainers/zero-to-ai-L01-bits-binary` has an uppercase L, so the brief id is
  `zero-to-ai-l01-bits-binary`. build/ and videos/ use the id; `instagram.py` looks up `explainers/<id>/factcheck.md` (case mismatch).
  **Why:** caller asked for the uppercase id; validator rejects it. **How to apply:** for L02+ suggest an all-lowercase folder name up front.
- Planned seconds were estimated as spoken_voiceover chars / 13 + 0.8 s (no real Charon timing data existed yet). After the
  first real `voice` run, recalibrate this rate.
- OST headlines: hex/Unicode like `U+0915`, `95` contain Latin 5 (Kalam renders as ऽ); rewrite in words or Devanagari digits.
