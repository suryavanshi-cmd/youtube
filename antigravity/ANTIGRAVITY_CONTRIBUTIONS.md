# Antigravity Contributions & Verified Runtime Record

**Git baseline at review:** `origin/main` @ `f8f9174` (after `git pull --ff-only origin main`).  
**Baseline test verification:** `.venv/bin/python -m unittest discover -s tests -v` → **16 tests ran in 3.126s, OK** (`10` in `test_explainer.py`, `6` in `test_factory.py`).

---

## 1. Verified Deliverables Created in `videos/`

All deliverables below were generated, inspected frame-by-frame / audio-end-to-end, and checked with `ffprobe`:

| File | Type | Verified Specs | Voice / Audio Source |
| :--- | :--- | :--- | :--- |
| [Zero_to_AI_Marathi_60s.mp4](../videos/Zero_to_AI_Marathi_60s.mp4) | Video (MP4) | `1080×1920`, `60 fps`, `3,600` frames, `60.000s`, H.264 High@L4.2 (`yuv420p`), `48 kHz` stereo AAC `256 kbps`, `18,598,202` bytes | `mr-IN-ManoharNeural` (Male) + `Zero to AI.html` `getBMMusic()` |
| [Zero_to_AI_Marathi_60s_Aarohi.mp4](../videos/Zero_to_AI_Marathi_60s_Aarohi.mp4) | Video (MP4) | `1080×1920`, `60 fps`, `3,600` frames, `60.000s`, H.264 High@L4.2 (`yuv420p`), `48 kHz` stereo AAC `256 kbps`, `18,598,207` bytes | `mr-IN-AarohiNeural` (Female) + `Zero to AI.html` `getBMMusic()` |
| [ai_evolution_marathi_60s_audio.mp3](../videos/ai_evolution_marathi_60s_audio.mp3) | Master Audio | `60.000s`, `320 kbps` stereo MP3, `-14 LUFS`, `2,401,965` bytes | `mr-IN-ManoharNeural` + custom `numpy` 120 BPM synth/SFX |
| [ai_evolution_marathi_60s_vo_only.mp3](../videos/ai_evolution_marathi_60s_vo_only.mp3) | VO Stem | `60.000s`, `320 kbps` MP3, studio EQ + compression, `2,401,965` bytes | `mr-IN-ManoharNeural` (time-synced to 13 scenes) |
| [ai_evolution_marathi_60s_audio_aarohi.mp3](../videos/ai_evolution_marathi_60s_audio_aarohi.mp3) | Master Audio | `60.000s`, `320 kbps` stereo MP3, `-14 LUFS`, `2,401,965` bytes | `mr-IN-AarohiNeural` + `Zero to AI.html` `getBMMusic()` |
| [ai_evolution_marathi_60s_vo_aarohi.mp3](../videos/ai_evolution_marathi_60s_vo_aarohi.mp3) | VO Stem | `60.000s`, `320 kbps` MP3, studio EQ + compression, `2,401,965` bytes | `mr-IN-AarohiNeural` (time-synced to 13 scenes) |

*(Note: `videos/` is gitignored, so these media files stay local and are not pushed to GitHub.)*

---

## 2. Empirical Engineering Discoveries (Observed & Fixed at Runtime)

1. **Marathi TTS Acronym Handling (`edge-tts`):**
   - Sending uppercase English acronyms (`GPU`, `RAM`) to `mr-IN-ManoharNeural` caused `GPU` to be skipped completely (`"आणि समांतर गणना करतो"`) and `RAM` to be misread.
   - **Fix:** Spoken script uses Devanagari phonetic spellings (`एआय`, `सीपीयू`, `रॅम`, `जीपीयू`, `ॲडर्सच्या`), while on-screen visuals/captions keep `AI`, `CPU`, `RAM`, `GPU` (matching `AGENTS.md` / `CLAUDE.md` style rules).
2. **Multilingual Voice Accent Test:**
   - Tested `en-US-AndrewMultilingualNeural` and `hi-IN-MadhurNeural` on Marathi lines (`फक्त शून्य आणि एकापासून... रॅम माहिती साठवते...`).
   - `AndrewMultilingual` distorted Marathi words (`फक्त शून्य` → `फाक्त श्ने`, `चालवतो` → `जाल वतो`); `Madhur` shifted vowels toward Hindi (`रॅम` → `रामा`).
   - Confirmed native `mr-IN-AarohiNeural` and `mr-IN-ManoharNeural` as the only accurate free `edge-tts` Marathi voices (consistent with `docs/decisions/0003-default-marathi-voice.md`).
3. **`ffmpeg silenceremove` Tail-Word Clipping Bug:**
   - Trimming with `ffmpeg silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB,areverse,...` clipped final Marathi words (`बदललं`, `महत्त्वाचं`, `आणि एक!`) when quiet consonant stops dipped below `-45 dB`.
   - **Fix:** Replaced with `numpy` envelope trimming below `-55 dB` (`0.0018`), preserving `15 ms` head / `45–50 ms` tail + `8 ms` boundary fades. Re-verified 100% of all 13 lines end-to-end.
4. **Standalone HTML Bundle Rendering (`/Users/gaurav/Desktop/Zero to AI.html`):**
   - Unpacked `__bundler/template` + `__bundler/manifest` (`animations-v3.jsx`, `Piece.jsx`, `tweak.js`) and used its synchronous seek hook (`CustomEvent('data-om-seek-to-time-frame', { detail: { time: t, sync: true } })` via `ReactDOM.flushSync`).
   - Extracted `window.getBMMusic()` (`120 BPM` WAV synced to `[4, 9, 14, 19, 23, 28, 33, 38, 43, 48, 53, 57]`), hid UI chrome (`[data-omelette-chrome], button`), and captured `3,600` lossless `1080×1920` PNG frames in `106.0s` across 6 parallel Playwright Chrome workers.
5. **MP4 Frame Truncation on Mux (`-shortest` + AAC Priming):**
   - Initial `-shortest` mux with `96 kHz` `loudnorm` dropped 3 video frames (`3,597` instead of `3,600`).
   - **Fix:** Resampled audio to `48 kHz` AAC (`256 kbps`) and muxed with explicit `-t 60.0` (no `-shortest`), verified via `ffprobe` (`nb_frames=3600`, `duration=60.000000`).

---

## 3. Compliance with Repo Safety & Hooks

- No core files in `explainer/`, `agents/`, `factory/`, `tests/`, or `upload.py` were altered.
- No `.env*`, `client_secrets.json`, or `token.json` contents were read into docs or committed.
- `upload.py` was never invoked (respecting `docs/decisions/0004-private-uploads.md`).
