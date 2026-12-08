---
paths:
  - "explainers/**/brief.json"
  - "explainers/**/*.md"
---
# Writing explainer briefs

- Schema: `explainer/brief.py` (`python -m explainer schema`). A hook validates after each edit.
- Follow `docs/STRATEGY.md`: hook ≤ 3 s, one idea per scene, 8–16 words of voiceover, analogy before term.
- `voiceover`: Marathi, TTS-friendly (सीपीयू, एआय, numbers as words when ambiguous), ≤ 320 chars.
- `ost`: 2–5 word headline in Devanagari; use Devanagari digits (५) — the Kalam font's Latin 5 looks like ऽ.
- `kind: factual` ⇒ https `sources`; every number in the script appears in `research.md` with a source.
- Blender scene params: Latin/digits only. Marathi goes in `ost`/`voiceover` or html params.
- Never set `rights_confirmed` / `synthetic_media_reviewed` to true on the user's behalf without them confirming once.
- Change visuals with `still` checks; change wording via the scriptwriter rules; keep scene `name`s English and short.
