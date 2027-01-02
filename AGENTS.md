# YouTube automation — shared agent instructions

Marathi informational video factory (Shorts/Reels, 9:16) plus a private-by-default YouTube uploader.
Read by Claude Code (via `@AGENTS.md` in CLAUDE.md), Codex and other coding agents.

## Commands
- Single test: `python -m unittest tests.test_explainer.ExplainerTests.test_word_timing -v`
- All tests: `python -m unittest discover -s tests -v`
- Validate one video brief: `python -m explainer validate explainers/<id>`
- One frame to look at (fast): `python -m explainer still explainers/<id> --scene 3 --t 1.5`
- Look at / tweak a Blender scene in the real app (rust-blender-mcp, ADR 0012): `python -m explainer blend explainers/<id> --scene 3 --t 1.5`,
  then MCP `session action=launch headless=true file=<that .blend>`. Check setup: `python -m explainer mcp-doctor`.
- Offline draft build (no TTS network, silent): `MX_VOICE_PROVIDER=none python -m explainer build explainers/<id> --draft`
- Real build: `python -m explainer build explainers/<id>` (TTS may cost money: ask first)
- Which channel tokens work (never prints values): `python -m factory.tokens check`; on GitHub: Channel token health.
- Setup: `pip install -r requirements.txt -r explainer/requirements.txt && python -m playwright install chromium && python -m explainer setup`
- Evidence: paste the command and its last lines of output. Don't write "tests pass" without it.

## Codebase map
`explainer/` pipeline code · `explainers/<id>/` one video each · `factory/` drafts + `channels.json` ·
`growth/` business engine (costs, revenue, policy gate, review, topic ranking, outliers, packaging; specs 003–004) · `tests/` · `docs/` (STRATEGY, ALGORITHMS, decisions/, styles/) · `specs/` requirements · `codex/` GPT/Codex handoff · `upload.py` ·
`tools/reel_lab/` reference-reel analyzer (cuts, palette, boil, sound sync).

## Non-obvious
- Timing words in `build/<id>/timing.json` already include the 0.15 s lead. Don't add it twice.
- `timing.json` is reused when the scene count matches, even if text, voice or FPS changed (known gap, `specs/001-audio-sync`).
  After changing a brief's voiceover, voice or fps, run `voice` again before `render`.
- Sarvam and Google return no word timings; caption and lip timing are estimates. Edge/ElevenLabs timings are aligned.
- Blender cannot shape Devanagari. Marathi text goes in captions (libass) or canvas templates; Blender params stay Latin/digits.
- `engine: "manim"` (ADR 0011) runs Manim from `.venv-manim/` or `$MX_MANIM_PYTHON`; Pango shapes Marathi there. Code walkthroughs: `manim:code_trace`.
- Chrome refuses fonts over `file://`; the html engine serves the repo over local HTTP. Keep it that way.
- A new canvas template needs three things: `explainer/html/templates/<name>.js`, its name in `templates/index.json`,
  and an entry in `explainer/templates.py`. A test enforces it.
- Rendering must be a pure function of time: no `Date.now()`, no unseeded `Math.random()`, no state between frames.
- Kalam (cartoon `ost` font) draws digits badly, so `captions.digit_font` draws digit runs (₹500, 85%) in Mukta ExtraBold.
  Western digits are fine in `ost` now.
- Silent (`none`) builds are previews only. Never treat them as publishable.
- `theme.style: "archive"` (docs/styles/ARCHIVE_STYLE.md) implies cartoon helpers, boils at 12/s and hard-cuts; `params.canvas` picks paper/void/red per scene.

## Safety
- Before anything goes public/unlisted/scheduled: `python -m growth gate explainers/<id>` must not BLOCK (ADR 0009).
- Record real spend with `python -m growth cost add ...`. Premium gen-AI only if `python -m growth premium-check` says ok.
- The scheduled factory runner (`factory/cloud_scheduler.py`) uploads videos that pass QA + the policy gate as scheduled
  public (first 18:00 IST ≥ 24 h later, owner can cancel in Studio; ADR 0013, spec 006). That standing approval is for
  the runner only. Turn it off with `"publish": {"mode": "private"}` in `factory/schedule.json`.
- Never run `upload.py` without the owner asking in the current conversation. Uploads are private. Public, unlisted or
  scheduled publishing needs the owner's explicit approval for that video.
- Never read or commit `.env*` (except `.env.example`), `client_secret*.json`, `token*.json`. Keys only from env vars:
  `SARVAM_API_KEY`, `GOOGLE_TTS_API_KEY`, `ELEVENLABS_API_KEY`.
- Factual videos need https sources in the brief. Attribute vendor claims, label rumours.
- No paid API calls (TTS, generation) without the owner's go-ahead. No destructive cleanup of `build/` or `videos/`.

## Requirements and decisions
- Feature specs: `specs/<NNN-feature>/spec.md` with numbered AC-n (Given/When/Then). Read the spec before coding.
- Decisions: `docs/decisions/NNNN-*.md` (MADR). Check one before changing voice providers, rendering engines,
  captions or publishing.
- When a spec is ambiguous, ask. Don't invent expected values.

## Done means
Tests run green with evidence, `validate` passes for touched briefs, a `still` of every touched scene was looked at,
every AC of the spec you worked on maps to a test or a recorded check, and `docs/ALGORITHMS.md` is updated if an
algorithm changed.
