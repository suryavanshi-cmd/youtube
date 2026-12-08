# explainer/ — video pipeline internals

Loaded when Claude works on files in this folder. Algorithms are documented in `docs/ALGORITHMS.md`.

## Modules
| File | Role |
|---|---|
| `brief.py` | pydantic schema for `explainers/<id>/brief.json`; channel + template + rights checks |
| `templates.py` | catalogue of every scene template (engine:name → use + example params) |
| `tts.py` | voice providers (sarvam, google, edge, elevenlabs, file, none), word timing, scene timing fit |
| `engines/html_engine.py` | local HTTP server + Playwright frame capture → ffmpeg |
| `engines/blender_engine.py` | runs `blender/render_scene.py` headless, encodes PNG frames |
| `captions.py` | ASS subtitles: headline (OST) + karaoke captions, neon/cartoon/half-presenter styles |
| `music.py` | procedural soundtrack (moods: pulse, calm, epic, playful) |
| `assemble.py` | concat + ASS burn + VO/music ducking + loudnorm → `videos/<id>.mp4` + `.json` upload meta |
| `qa.py` | duration/streams/LUFS checks, per-scene frames, contact sheet |
| `html/runtime.js` | deterministic canvas runtime, drawing helpers, cartoon style, presenter ("Gappu") |
| `html/templates/*.js` | 2D scene templates; must be listed in `html/templates/index.json` |
| `blender/lib.py`, `blender/templates/*.py` | 3D helpers and scene templates (`build(ctx)` + `update(ctx, t)`) |

## Rules when changing code here
- Adding a template = implementation file + `index.json` (html) + entry in `templates.py` + check with `still`.
  `tests/test_explainer.py::test_templates_have_files` enforces the first three.
- Keep rendering deterministic (no wall-clock time, no unseeded randomness, no cross-frame state).
- Keep the brief schema backward compatible; add fields with defaults; update `docs/EXPLAINER.md`.
- Run `python -m unittest discover -s tests` and render one affected scene with `still` before committing.
