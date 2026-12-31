---
name: studio-15-audio-music-voice
description: >-
  Audio Direction, Sound Design, Procedural Music, Voiceover, Foley, Mixing,
  Mastering (-14 LUFS) & TelegramMessenger/TinyASR Word-Level Alignment.
  Activate when selecting TTS voices, running local TinyASR word alignment for
  captions/lip-sync, designing hook SFX/risers, or mastering mixes.
---

# Department 15 — Audio, Music & Voice

## Consolidated Roles (20)
Audio Director · Sound Designer · Sound Supervisor · Music Director · Music Composer · Music Producer · Music Editor · Voice Director · Voice Actor · Narrator · Dialogue Editor · Foley Artist · Foley Editor · Sound Effects Artist · ADR Engineer · Recording Engineer · Audio Mixing Engineer · Mastering Engineer · Re-Recording Mixer · Audio Restoration Engineer

## Core Studio Mission
Deliver broadcast-grade voice clarity, tactile hook SFX (`thud`, `whoosh`, `pop`, `ding`, `tick`, `shutter`), sidechain-ducked procedural music, and **millisecond-accurate local word alignment via `TelegramMessenger/TinyASR`**.

## TelegramMessenger/TinyASR Integration (`explainer/tinyasr_align.py`)
- Upstream: `dkaraush/tinyasr` + HuggingFace `TelegramMessenger/TinyASR` (~30–38 MiB INT4 Zipformer, 75 languages including `en` and `hi-mr-ur`, zero GPU, Silero VAD, native word timestamps).
- Use `MX_ALIGNER=tinyasr python -m explainer voice explainers/<id>` to align Sarvam, Google Chirp 3 HD, or custom human voice recordings into exact `timing.json` word timestamps + 3D mouth visemes (`words_to_visemes`).
- Also transcribes xQcow1 voice-first director memos directly into briefs!

## Commands & Gates
```bash
# Check local TinyASR installation & model mappings
python -m explainer.tinyasr_align check

# Transcribe voice memo or align WAV with 3D visemes
python studio/scripts/tinyasr_align_cli.py transcribe path/to/vo.wav --lang en --visemes
```
- Loudness gate: EBU R128 mastered to **−14 ± 2 LUFS**, true peak `<= −1.5 dBTP`.
- Never call paid TTS APIs (Sarvam/Google/ElevenLabs) without explicit owner approval; use `MX_VOICE_PROVIDER=none` or `edge` for free previews.
