# Marathi explainer videos (`explainer/`)

Makes 9:16 informational Shorts like *Zero to AI*: Marathi voiceover, karaoke Marathi captions, animated
infographics (canvas) + Blender 3D scenes, procedural music, loudness-normalized MP4. Nothing is uploaded.

## Install (macOS)
```bash
brew install ffmpeg            # needs libass (default Homebrew build has it)
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r explainer/requirements.txt
python -m playwright install chromium
python -m explainer setup      # downloads OFL fonts (Mukta, IBM Plex Mono, Archivo) and checks tools
# optional 3D: install Blender 4.2+ (/Applications/Blender.app is auto-detected) or set MX_BLENDER=/path/to/blender
```

## Make a video
With Claude Code in this repo: *"marathi-explainer skill वापरून UPI कसं काम करतं यावर 60 सेकंदांचा व्हिडिओ बनव"*.
The skill runs the agents: researcher → scriptwriter → fact-checker → scene-director → (blender-artist) → render-qa → publisher.

By hand:
```bash
python -m explainer new upi-explained --channel marathi_sense
# edit explainers/upi-explained/brief.json   (python -m explainer templates  for visuals)
python -m explainer preview explainers/upi-explained     # browser scrub player
python -m explainer build   explainers/upi-explained     # -> videos/upi-explained.mp4
python -m explainer upload-cmd explainers/upi-explained  # private upload command
```

## Looks
- **neon** (dark, glowing) — `explainers/zero-to-ai`
- **cartoon** (white background, hand-drawn, presenter "Gappu" with lip-sync) — `explainers/gpu-deep-dive`
  set `"theme": {"style": "cartoon", "bg": "#FFFFFF", ...}`, `"host": {"enabled": true}`, `"music": {"mood": "playful"}`.

## How it works
| Step | Module | Notes |
|---|---|---|
| brief | `explainer/brief.py` | pydantic schema; rights/sources/channel checks |
| voice | `explainer/tts.py` | edge-tts `mr-IN-AarohiNeural` / `mr-IN-ManoharNeural` (free), ElevenLabs, own files; word timings → timing.json; scenes grow to fit VO |
| visuals | `explainer/html/` | deterministic canvas runtime + 17 templates, captured frame-by-frame by headless Chrome |
| 3D | `explainer/blender/` | bpy templates (`build`/`update(t)`), EEVEE with Cycles fallback, compositor bloom |
| captions | `explainer/captions.py` | ASS: OST headline + karaoke chunks, libass shapes Devanagari |
| music | `explainer/music.py` | numpy synth on the BPM grid, riser+impact on every cut, 3 moods |
| mix | `explainer/assemble.py` | sidechain ducking, loudnorm −14 LUFS, H.264/AAC, cover JPG, upload JSON |
| QA | `explainer/qa.py` | duration, streams, LUFS, grown scenes, contact sheet |

Voices (most natural Marathi first): `sarvam` (Bulbul v3, `SARVAM_API_KEY`, voices shubh/manan/shreya/ishita), `google` (Chirp 3 HD, `GOOGLE_TTS_API_KEY`), `edge` (free), `elevenlabs`.
Pick by ear: `python -m explainer voice-samples explainers/<id> --provider sarvam`.

Env: `MX_VOICE_PROVIDER=none` (offline dry run), `MX_BLENDER_ENGINE=cycles`, `MX_BLENDER=/path/blender`,
`ELEVENLABS_API_KEY`.

Speed on an M-series Mac (rough): html scenes ~10–20 fps capture; Blender EEVEE full-res ~0.5–1.5 s/frame.
Use `--draft` (JPEG 0.8, half-res Blender, 8 samples) while iterating, `render --scenes 4` to redo one scene.

Rights: visuals/music are generated in code; fonts are SIL OFL; TTS voices are synthetic — the description
says so automatically. Images you add via `image_kenburns` must be yours or licensed (put credit in params).
