# Audio & Video Engineering Analysis (`explainer/` vs. Standalone Bundle)

This analysis connects **Antigravity's runtime findings** (`Zero to AI.html` → MP4) with **GPT/Codex's static review** ([codex/AUDIO_SYNC_ANALYSIS.md](../codex/AUDIO_SYNC_ANALYSIS.md)), **feature specs** ([specs/001-audio-sync](../specs/001-audio-sync/spec.md), [specs/002-video-done](../specs/002-video-done/spec.md)), and **ADRs** ([docs/decisions/](../docs/decisions/README.md)).

---

## 1. Two Video Pipelines Coexist in This Workspace

| Dimension | Repo Pipeline (`explainer/`) | Standalone Bundle (`Zero to AI.html`) |
| :--- | :--- | :--- |
| **Input Contract** | `explainers/<id>/brief.json` (Pydantic + `validate-brief.sh` hook) | Self-contained React/SVG HTML bundle (`OM_SCENES`, `Piece.jsx`) |
| **Timing Model** | **Audio-first:** `tts.py` measures WAV duration → grows `scene_i = ceil(max(planned, lead+VO+tail) × fps) / fps` | **Fixed-duration:** Scene lengths (`4, 5, 5, ..., 3 = 60s`) were fixed first; VO rate/tempo had to fit each slot |
| **Visuals (ADR 0001)** | 30 HTML canvas templates (`explainer/html/templates/`) + Blender 3D `bpy` (`explainer/blender/`) | Custom React/SVG scenes + `window.Easing` + inline `Noto Sans Devanagari` / `Archivo` |
| **Captions (ADR 0002)** | External ASS subtitles (`captions.py`) shaped by `libass`/HarfBuzz (`{\kf}` karaoke) | In-DOM kinetic word highlighting (`Kinetic` component in `Piece.jsx`) |
| **Music** | `explainer/music.py` (`numpy` additive synth + riser/impact per scene cut) | `tweak.js` `window.getBMMusic()` (`OfflineAudioContext` 120 BPM WAV) |
| **Capture** | Playwright `canvas.toDataURL` → `ffmpeg` pipe (`30 fps` in existing briefs) | 6× parallel Playwright `page.screenshot()` via `data-om-seek-to-time-frame` (`60 fps`, `3,600` frames) |
| **Master Mix** | `assemble.py` `adelay` + `sidechaincompress` + `loudnorm I=-14 TP=-1.5` | `numpy` RMS envelope sidechain ducking + `loudnorm I=-14 TP=-1.0` |

---

## 2. How Antigravity Runtime Evidence Validates `specs/001-audio-sync` & `specs/002-video-done`

1. **Fixed-Slot Overrun (`specs/001` / `codex/` § Existing-video mode):**
   - Fixed `4s` slots (`05_prog`, `12_phys`) forced `edge-tts` up to `+26%`–`+32%` speed and `1.075×` `atempo`. Audio-first scene growth (already in `explainer/tts.py`, hardened by `specs/001-audio-sync` AC-2/AC-7) keeps Marathi at natural `1.0×` speed.
2. **Display vs. Spoken Pronunciation Dictionary (`AGENTS.md`, `specs/001`):**
   - Confirmed live: on-screen text keeps `AI`, `CPU`, `RAM`, `GPU`, while TTS requires `एआय`, `सीपीयू`, `रॅम`, `जीपीयू`, `ॲडर्सच्या`. Adding explicit `display_text` ↔ `spoken_text` mapping in `explainer/` lets `captions.py` render clean English/Marathi while `tts.py` pronounces accurately.
3. **Word-Boundary Estimation vs. Measured Alignment (`specs/001` AC-3, AC-4):**
   - `AGENTS.md` notes: *Sarvam and Google return no word timings; caption and lip timing are estimates. Edge/ElevenLabs timings are aligned.*
   - `Zero to AI.html`'s `Kinetic()` component also uses uniform linear timing across `[0.12, d - 0.45]`. Adding a validated Marathi forced aligner / phrase-level cue resolver (`MS-03`–`MS-05`) closes the gap for both `explainer/` and HTML bundles.
4. **Stream-Level `ffprobe` QA (`specs/001` AC-6, `specs/002` AC-3):**
   - Container duration (`60.000s`) can pass even when `-shortest` trims video down to `3,597` frames. `explainer/qa.py` should verify per-stream `nb_frames`, `sample_rate`, and audible narration presence (`specs/002` AC-5).
5. **Devanagari Safe Zones & Font Gotchas (`specs/002` AC-4, `AGENTS.md`):**
   - `AGENTS.md` flags that in the `Kalam` headline font, Latin `5` looks like `ऽ` (use Devanagari `५` in `ost`), and `specs/002` requires keeping key elements clear of the bottom `330 px` and right `150 px` Reels/Shorts UI overlays.

---

## 3. Marathi Voice Provider Comparison (Aligned with `ADR 0003`)

`docs/decisions/0003-default-marathi-voice.md` establishes **Sarvam Bulbul** (`SARVAM_API_KEY`) as the default for final videos, **Edge** (`edge-tts`) for free drafts, and **own recording** for peak authenticity:

| Provider | Status in `explainer/tts.py` | Marathi Quality & Code-Switching | Word Timestamps | Requirement |
| :--- | :--- | :--- | :--- | :--- |
| **Own Recording (`file`)** | Supported (`scenes[i].vo_file`) | Highest (true Maharashtrian prosody) | Needs aligner or per-scene clips | Quiet mic `.wav`/`.m4a` |
| **Sarvam Bulbul (`sarvam`, v3)** | Supported (`shubh`, `manan`, `shreya`, `ishita`) | Best Indian/Marathi cadence + English terms (**ADR 0003 default**) | Estimated (until `specs/001` lands) | `SARVAM_API_KEY` |
| **Google Chirp 3 HD (`google`)** | Supported (`mr-IN-Chirp3-HD-*`) | Very natural HD Marathi | Estimated | `GOOGLE_TTS_API_KEY` |
| **ElevenLabs (`elevenlabs`, `eleven_v3`)** | Supported | Rich studio tone; needs voice tuning for Marathi | Character alignment | `ELEVENLABS_API_KEY` + `voice_id` |
| **Microsoft Edge (`edge`)** | Supported + **Verified live** by Antigravity | Clean & free (`mr-IN-AarohiNeural` F, `mr-IN-ManoharNeural` M); respell English acronyms | `WordBoundary` | Free (network) |
| **Multilingual / Hindi voices** | Tested live by Antigravity (`AndrewMultilingual`, `hi-IN-Madhur`) | **Rejected** — distorts Marathi consonants/vowels (`फक्त`, `रॅम`, `ळ`) | N/A | Do not use |
