# Series: शून्य ते AI (6 parts)

A slow, deep, beginner Marathi series. It expands each step of the 60-second `zero-to-ai` Short into its own
2.5–3 minute video. Style: cartoon, white background, Gappu in half mode explaining with his hands, Sarvam voice.

| Part | id | Topic | New templates |
|---|---|---|---|
| १ | `zero-to-ai-01-bits` | ० आणि १: bit, byte, letters/pixels/sound → numbers | `binary_count` |
| २ | `zero-to-ai-02-logic-gates` | transistor, NOT/AND/OR/XOR, half adder (१+१=१०) | `logic_gates`; 7 scenes in the realistic studio style (`studio_switch`, `studio_gate`, `studio_chip`, ADR 0009) |
| ३ | `zero-to-ai-03-cpu` | program, fetch→decode→execute→store, clock, cache, cores | — |
| ४ | `zero-to-ai-04-machine-learning` | rules vs examples, line fit, loss, gradient descent, test set, overfitting | `learn_line` |
| ५ | `zero-to-ai-05-neural-networks` | neuron (weights, sum, bias, sigmoid), layers, backprop, GPU | `neuron_math` |
| ६ | `zero-to-ai-06-chatgpt` | tokens, embeddings, attention, transformer, next-token, training, limits | `word_map` |

Source of truth for the six briefs: `factory/series/zero_to_ai.py`. Edit it and run it again; don't hand-edit only one brief.
Each brief has a `factcheck.md` from the fact-checker.

## Owner inputs before the real build
1. `SARVAM_API_KEY` set in your own terminal or `.env` (never paste it into chat, briefs or commits).
2. Go-ahead for paid TTS (6 videos ≈ 6 × ~2,200 characters).
3. Voice: `shubh` (male, default) or `manan`; female: `shreya` / `ishita`. Listen first: `python -m explainer voice-samples`.
4. A native Marathi listen of each final voiceover (pronunciation of टोकन, ट्रान्झिस्टर, ग्रेडियंट).
5. Confirm `rights_confirmed` and `synthetic_media_reviewed` per video (both preset to true; the AI-voice disclosure is in Studio).
6. Optional: your own voice recording (`voice.provider: file`) or licensed music.

## Build (on your Mac)
```
python -m explainer validate explainers/zero-to-ai-01-bits
python -m explainer build explainers/zero-to-ai-01-bits
python -m explainer qa explainers/zero-to-ai-01-bits
```
Repeat for 02…06. Upload stays private: `python upload.py ...` only when you ask, and publishing public needs your approval per video.
