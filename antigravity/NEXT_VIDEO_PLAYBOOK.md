# Next-Video Playbook: What You Need to Provide

To upgrade your **next** video from good neural TTS (`edge-tts`) to **studio-realistic Marathi audio + crisp video** while complying with [AGENTS.md](../AGENTS.md), [specs/002-video-done](../specs/002-video-done/spec.md), and [ADR 0003](../docs/decisions/0003-default-marathi-voice.md), provide the items below upfront.

---

## 1. Checklist: What to Provide for the Next Video

| Input | Best Option (Final Publish Quality per ADR 0003 / Spec 002) | Free Draft Fallback |
| :--- | :--- | :--- |
| **1. Topic / Brief or HTML** | Topic + key facts + `https://` sources (needed for `factcheck.md PASS`), **or** an HTML bundle like `Zero to AI.html` | Topic prompt only (agents draft brief + templates) |
| **2. Marathi Voice Source** | **Option A (ADR 0003 Default):** `SARVAM_API_KEY` in `.env` (or `GOOGLE_TTS_API_KEY` / `ELEVENLABS_API_KEY`)<br>**Option B (Most Realistic):** Your raw `.wav`/`.m4a` voiceover (phone mic in a quiet room — we denoise, EQ, and sync) | Free `edge-tts` (`mr-IN-AarohiNeural` F or `mr-IN-ManoharNeural` M) — preview/draft only |
| **3. Pronunciation Overrides** | Any tricky jargon mapped to Marathi phonetics (`CUDA` → `कुडा`, `RAM` → `रॅम`, `GPU` → `जीपीयू`) | Auto-transliterated for VO while keeping English on screen |
| **4. Music Track** | A licensed/royalty-free `.mp3`/`.wav` track (YouTube Audio Library, Pixabay, Artlist, Epidemic Sound) | Procedural BPM synth (`explainer/music.py` or HTML `getBMMusic()`) |
| **5. Three Quick Choices** | • **Voice:** Male vs. Female (`shubh`/`manan` vs. `shreya`/`ishita` in Sarvam)<br>• **Timing:** **Audio-first** (1.0× natural speech sets scene durations) vs. fixed 60s<br>• **Resolution:** `1080×1920` (60 FPS) vs. `2160×3840` (**4K** 60 FPS) | Audio-first, `1080×1920`, `Aarohi` / `Manohar` |

---

## 2. Why Audio-First + Sarvam / Human Voice Changes Everything

1. **Zero rushed phrasing:** Instead of forcing 12 Marathi words into a fixed `4s` HTML slide (`+26%` speed), `1.0×` natural speech is measured first and scene durations expand cleanly to match.
2. **Real breathing & music swells:** `0.15s` lead + `0.35s` tail per scene lets music risers and impacts breathe between lines without overlapping speech.
3. **Spec 002 compliance:** Using `sarvam` / `google` / `file` (not `none`) satisfies `specs/002-video-done` AC-5, while keeping key text clear of the bottom `330 px` and right `150 px` satisfies AC-4.

---

## 3. Standard Repo Commands (Post-`f8f9174`)

```bash
cd ~/youtube-automation
source .venv/bin/activate

# 1. Run regression suite (16 tests)
python -m unittest discover -s tests -v

# 2. Pick Sarvam/Google Marathi voice by ear (requires API key in .env)
python -m explainer voice-samples explainers/fastest-cpu-gpu-2026 --provider sarvam

# 3. Validate brief and inspect a fast single frame before full render
python -m explainer validate explainers/zero-to-ai
python -m explainer still explainers/zero-to-ai --scene 3 --t 1.5

# 4. Build MP4 (draft offline vs. full build)
MX_VOICE_PROVIDER=none python -m explainer build explainers/zero-to-ai --draft
python -m explainer build explainers/zero-to-ai
```

> **Safety reminder (`AGENTS.md` / `ADR 0004`):** Never run `upload.py` or `--approve-publish` without explicit owner authorization in the active session, and never commit `.env*`, `client_secrets*.json`, or `token*.json`.
