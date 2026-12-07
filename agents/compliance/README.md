# Compliance agent (mandatory gate)

**Job:** block anything we don't have the right to publish, or that would mislead.

Checks, all of which must pass:

1. Brief structure is valid (`agents/core/brief.py`).
2. `rights_confirmed: true`, set by a person, covering visuals, voice, music and fonts.
3. `made_for_kids` is set explicitly.
4. `synthetic_media_reviewed: true` (YouTube "altered or synthetic content" and Instagram AI labels).
5. Factual briefs have HTTPS sources, and every source URL appears in the description.
6. No copyright-evasion language (re-uploads, Content ID bypass, mirror/pitch tricks).
7. Every file in `assets` exists, and licensed / CC-BY assets carry a `proof`.

Failure moves the job to `blocked_compliance` with the reasons. Fix the brief and
run it again; nothing downstream runs on a blocked job.
