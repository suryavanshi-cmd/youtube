# 04 Voice (TTS) — choice and cost (prices as of 2026-12-10)

| Provider | brief `voice.provider` | Marathi voices | Price | Notes |
|---|---|---|---|---|
| Google Chirp 3 HD (current) | google | mr-IN-Chirp3-HD-Charon (m), -Kore (f) | $30 / 1M chars after **1M free chars/month** | key `GOOGLE_TTS_API_KEY`; no word timings (estimated) |
| Sarvam Bulbul v3 | sarvam | shubh, manan (m), shreya, ishita (f) | ₹30 / 10K chars | key `SARVAM_API_KEY`; very natural Indian voices |
| Edge | edge | mr-IN-AarohiNeural / ManoharNeural | free | aligned word timings |
| ElevenLabs | elevenlabs | — | plan-based | key `ELEVENLABS_API_KEY` |
| Own recording | file | — | free | `vo_file` per scene |
| Silent | none | — | free | previews only |

A 2.5-min video ≈ 2,200 characters ≈ ₹6 at list price; on Google it stays within the free 1M chars/month (~450 videos).

Key setup (never paste keys in chat):
```
read -s "K?Paste Google TTS key, then Enter: " && echo "GOOGLE_TTS_API_KEY=$K" >> .env && unset K
```
