# YouTube automation — project guide for Claude

Marathi informational video factory (Shorts / Reels) + a guarded upload utility.
Owner works in Pune; videos are Marathi-first, simple words, accurate facts.

## Repository map
```
CLAUDE.md                     ← you are here (always loaded)
upload.py                     manual YouTube uploader — private by default
factory/                      offline draft factory + channels.json (channel registry)   → factory/CLAUDE.md
explainer/                    video pipeline: brief → voice → scenes → captions → mix → QA  → explainer/CLAUDE.md
  html/                       canvas runtime + 2D scene templates (JS)
  blender/                    bpy 3D scene templates (Python, runs inside Blender)
explainers/<id>/brief.json    one folder per video (script, scenes, voice, music, metadata)
docs/                         STRATEGY.md, ALGORITHMS.md, EXPLAINER.md, ARCHITECTURE.md
tests/                        unittest suite (CI runs it)
.claude/
  settings.json               permissions + hooks (shared)
  hooks/                      guard-upload.sh, validate-brief.sh
  rules/                      path-scoped rules (load only when matching files are touched)
  skills/                     marathi-explainer, make-video, new-scene-template, pick-voice, publish-video
  agents/                     topic-researcher, marathi-scriptwriter, fact-checker, scene-director,
                              blender-artist, render-qa, publisher
```

## Commands
- Setup: `pip install -r requirements.txt -r explainer/requirements.txt && python -m playwright install chromium && python -m explainer setup`
- Tests: `python -m unittest discover -s tests -v`
- Validate a video: `python -m explainer validate explainers/<id>`
- Fast look at one scene: `python -m explainer still explainers/<id> --scene N --t 1.5` (then Read the PNG)
- Full build: `python -m explainer build explainers/<id>` (`--draft` while iterating)
- Offline (no TTS network): prefix `MX_VOICE_PROVIDER=none`
- Template catalogue: `python -m explainer templates`

## How to work here (agentic workflow)
- Any request to make / script / render / fix an explainer or informational video → use the
  `marathi-explainer` skill; a full new video from a topic → `/make-video <topic>`.
- Delegate by role to the agents in `.claude/agents/` in this order:
  research → script → fact-check → scenes → (blender) → render-qa → publisher.
  The fact-checker never sees how the script was written; its PASS is required before final render.
- Iterate on visuals with `still` (seconds) before `render` (minutes). Look at frames; don't assume.
- Small edits (one line, one scene) → do them directly; don't spin up the whole pipeline.
- Read `docs/STRATEGY.md` before writing scripts; `docs/ALGORITHMS.md` before changing pipeline code.

## Non-negotiables
- Never run `upload.py` unless the user explicitly asks in this conversation; uploads are private.
  `--privacy public|unlisted`, `--publish-at`, `--approve-publish` need explicit approval (a hook enforces this).
- Never commit secrets: `.env`, `client_secret*.json`, `token*.json`, API keys. Keys come from env vars:
  `SARVAM_API_KEY`, `GOOGLE_TTS_API_KEY`, `ELEVENLABS_API_KEY`.
- Facts need https sources in the brief; label rumours; attribute vendor claims.
- Assets must be generated in code or owned/licensed (`rights_confirmed`), fonts are SIL OFL.
- Keep `brief.json` valid — a hook re-validates it after every edit; fix errors it reports.

## Conventions
- Python 3.11+, stdlib + pydantic/numpy/pillow/playwright; type hints; no new heavy deps without asking.
- JS templates: pure functions of `t`, seeded randomness only, stay inside `g.stage`.
- Marathi on screen in Devanagari; English terms in voiceover spelled as spoken (सीपीयू, एआय).
- Commit messages: imperative summary line; one logical change per commit.
- Personal, uncommitted preferences go in `CLAUDE.local.md` (gitignored).
