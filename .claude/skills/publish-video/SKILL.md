---
name: publish-video
description: Final checks and the private YouTube upload for a finished explainer video.
argument-hint: "<explainers/id>"
disable-model-invocation: true
---

# /publish-video (user-invoked only)

Video: $ARGUMENTS

1. Gates: `build/<id>/qa/report.json` has `"ok": true`; `explainers/<id>/factcheck.md` ends in PASS; brief has
   `rights_confirmed` and `synthetic_media_reviewed` set by the user.
   Run `python -m explainer publish-preflight explainers/<id>` and show anything not ready ("publishing_enabled
   is false" is expected: uploads stay private).
2. Show the user: title, first 2 description lines, tags, length, and the upload command from
   `python -m explainer upload-cmd explainers/<id>`.
3. Only after the user says yes in this conversation, run the **private** upload command.
4. Remind them to set the altered/synthetic content disclosure in YouTube Studio, then publish from Studio.
Never pass `--privacy public|unlisted`, `--publish-at` or `--approve-publish` unless the user explicitly asks for that video.
