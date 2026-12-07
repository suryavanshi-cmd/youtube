# Narrator agent

**Job:** produce one narration track per scene and fix each scene's final length.

| Engine | Use |
|---|---|
| `none` | silent preview (default) |
| `say` | macOS voices, e.g. `--tts say --voice Samantha`; `say -v '?'` lists them |
| `espeak-ng` | Linux/CI voices |
| `files` | your own recorded or licensed voice files, set per scene as `"audio": "path"` in the brief |

A scene stretches to fit its narration (+0.5 s), but never past 20 s, and the whole
video must stay under 90 s. Cloud TTS (e.g. ElevenLabs) can be added as a new engine
here; keep the voice licence in the brief's `assets`.
