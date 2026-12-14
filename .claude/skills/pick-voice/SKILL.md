---
name: pick-voice
description: Help choose the most realistic Marathi voiceover (Sarvam Bulbul, Google Chirp 3 HD, Edge, ElevenLabs, own recording) and set it in a brief. Use when the user asks about voice quality, a realistic voice, or which TTS API to use.
argument-hint: "<explainers/id>"
---

# /pick-voice

Brief: $ARGUMENTS

1. Check keys: `python -m explainer setup` (shows which of SARVAM_API_KEY / GOOGLE_TTS_API_KEY / ELEVENLABS_API_KEY are set).
2. Recommend in this order (ADR 0009; `docs/STRATEGY.md` §8):
   - `google` — Chirp 3 HD, the owner's chosen series voice `mr-IN-Chirp3-HD-Charon` (series/daily videos always use it).
   - `sarvam` — Bulbul, built for Indian languages; voices `shubh`, `manan` (male), `shreya`, `ishita` (female).
   - `file` — the user's own recordings (most authentic), `edge` — free drafts.
3. Render samples of scene 1 (paid API: ask first): `python -m explainer voice-samples <brief> --provider google --voices mr-IN-Chirp3-HD-Charon,<other Chirp names>`
   or `--provider sarvam --voices shubh,manan,shreya,ishita`,
   and tell the user where the WAVs are; let them choose by ear.
4. Set `"voice": {"provider": "...", "voice": "...", "rate": "+0%"}` in the brief; re-run `voice`; report total length.
Never invent or store API keys; if a key is missing, tell the user which env var to set.
