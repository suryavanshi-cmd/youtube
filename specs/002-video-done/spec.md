# 002 — Definition of done for a video

Status: active · Used by: `render-qa`, `publisher`, `spec-reviewer`, `/publish-video`.

## Acceptance criteria
- **AC-1** Given a brief, when `python -m explainer validate` runs, then it passes (schema, channel language, sources, rights flags).
- **AC-2** Given `research.md`, when the `fact-checker` reviews the brief independently, then `factcheck.md` ends in PASS.
- **AC-3** Given the final MP4, when QA runs, then duration ≤ `format.max_seconds`, the video is 1080×1920 with audio, and loudness is −14 ± 2 LUFS.
- **AC-4** Given the QA contact sheet, when reviewed, then Marathi renders without broken conjuncts and nothing important sits in the bottom 330 px or right 150 px.
- **AC-5** Given the voice, when the build ran, then the provider is not `none` (silent builds are previews only).
- **AC-6** Given every scene, when reviewed, then its visual shows what its voiceover says.
- **AC-7** Given `videos/<id>.json`, when publishing is prepared, then the description contains sources and the AI-voice note, and the upload command is private.

## Verification
`build/<id>/qa/report.json` (AC-3), `explainers/<id>/factcheck.md` (AC-2), contact sheet review notes (AC-4, AC-6).
