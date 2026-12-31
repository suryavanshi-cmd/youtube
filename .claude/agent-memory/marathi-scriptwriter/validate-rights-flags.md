---
name: validate-rights-flags
description: `explainer validate` hard-fails while rights_confirmed / synthetic_media_reviewed are false; check the rest via a $TMPDIR copy instead of flipping them
metadata:
  type: project
---

`python -m explainer validate` raises "rights_confirmed must be true" on any brief where the flags are still false
(fresh `explainer new` briefs). The scriptwriter must not set them true without the owner's confirmation.

**Why:** the brief rules require owner confirmation for rights and AI-disclosure review; only the owner can give it.

**How to apply:** to check everything else, copy the brief into `$TMPDIR/<x>/<id>/brief.json` with both flags set to true
and validate that copy. Report the flags as the remaining blocker. Also, for duration: Google Charon speaks about
11.7 non-space Devanagari chars/s at +0%, plus about 0.5 s padding per scene (measured on computer-basics-marathi).
