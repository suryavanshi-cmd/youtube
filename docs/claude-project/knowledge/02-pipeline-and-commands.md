# 02 Pipeline and commands

Activate first (every new Terminal):
```
cd ~/youtube-automation && source .venv/bin/activate && set -a && source .env && set +a
```

| Task | Command |
|---|---|
| Validate a brief | `python -m explainer validate explainers/<id>` |
| One frame to check | `python -m explainer still explainers/<id> --scene 3 --t 1.5` |
| Silent preview (free) | `MX_VOICE_PROVIDER=none python -m explainer build explainers/<id> --draft` |
| Real build (paid TTS) | `python -m explainer build explainers/<id>` |
| QA contact sheet | `python -m explainer qa explainers/<id>` |
| Voice samples | `python -m explainer voice-samples` |
| All tests | `python -m unittest discover -s tests -v` |
| Regenerate series briefs | `python factory/series/zero_to_ai.py` |

Flow: brief.json → validate → voice (TTS, cached in `build/<id>/vo/cache.json`, timings in `build/<id>/timing.json`)
→ render scenes (html canvas via Playwright/Chrome over local HTTP; Blender bpy) → ASS karaoke captions (libass)
→ procedural music → ffmpeg concat + ducking + loudnorm −14 LUFS → `videos/<id>.mp4` + `.json` + `.jpg`.

Gotchas:
- After changing voiceover text/voice/fps, run `voice` again before `render` (timing.json reuse gap, specs/001).
- Kalam font: Latin 5 looks like ऽ → use Devanagari digits (५) in `ost` headlines.
- New template needs: `templates/<name>.js` + entry in `templates/index.json` + entry in `explainer/templates.py`.
- Rendering must be a pure function of time (no Date.now / unseeded random).
- Blender can't shape Devanagari: Marathi text goes in captions or canvas templates.
