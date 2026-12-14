---
name: series-episode
description: Write the next episode of the शून्य ते AI series (or any series episode from factory/daily_queue.json) as a fact-checked, canvas-only brief ready for the cloud build. Use for the daily cloud run, when the owner asks for "the next part", or to add/reorder series topics.
argument-hint: "[<video id> | next]"
---

# /series-episode — one series episode, ready to build

Target: $ARGUMENTS (default `next` = first `todo` item of `factory/daily_queue.json`).
The factory runner (Mac: `scripts/local-factory.sh`; cloud: `.github/workflows/daily-factory.yml`) runs this same procedure unattended whenever
`factory/schedule.json` has nothing left to build; keep both in step. `python -m factory.daily next` skips ids already in schedule.json.

## 0. Pick the episode
- `python -m factory.daily next` prints `id`, `part`, `topic`, `prev_topic`, `next_topic`, `has_brief`.
  For a named id, read its item in `factory/daily_queue.json`. Status flow: `todo → scripted → built → uploaded`.
- Read once: `docs/SERIES-zero-to-ai.md`, `docs/STRATEGY.md` §3 and §7, and the previous part's brief.
  Copy series look from `explainers/zero-to-ai-06-chatgpt/brief.json`: `theme` (cartoon, white bg), `host`
  (Gappu, `mode: half`), `music`, `format`, and the `voice` block (Google Chirp 3 HD, `mr-IN-Chirp3-HD-Charon`).

## 1. Audience and teaching style (owner's standing rules)
- For 11th/12th and college students. Very simple Marathi sentences; common English tech words stay English
  on screen and in `voiceover` (token, GPU, model, training, LoRA). `spoken_voiceover` spells them in Devanagari for TTS.
- One idea per scene. Every hard idea gets an everyday Indian analogy (STRATEGY analogy table).
- Every process is a **flow/diagram scene**: `flow_chain`, `system_arch`, `cycle_loop`, `compare_split`,
  `list_reveal`, `neural_net`, `tokens_attention`, `word_map`, `matrix_multiply` … (`python -m explainer templates --engine html`).
- Structure: hook ≤ 3 s → recall of previous part (1 scene) → build-up → mechanism → why it matters → recap flow → outro teasing `next_topic`.

## 2. Stages (run the agents in order; you orchestrate)
1. `topic-researcher` → `research.md` (≥ 5 sourced facts, 3 hooks, date-checked for anything "latest").
2. `marathi-scriptwriter` → `brief.json`, 15–20 scenes, 120–170 s of VO, `max_seconds: 180`.
3. `fact-checker` with **only the brief path**. Fix and re-check until PASS (max 2 loops).
   `factcheck.md` line 1 is `PASS` or `FAIL` — the workflow reads it.
4. `scene-director` → templates/params, `still` of the key scenes, no repeats back-to-back.
5. `python -m explainer validate explainers/<id>` and `python -m explainer audit explainers/<id>`: fix errors, read warnings.

## Hard rules for series episodes
- **2D canvas only.** No `"engine": "blender"` (CI has no GPU) and no new templates in an unattended run.
- Real https `sources`; attribute vendor claims; never invent numbers.
- `rights_confirmed` / `synthetic_media_reviewed`: `true` only under the owner's standing yes (repo variable
  `AUTO_FLAGS=yes`, own canvas diagrams, AI voice disclosed). Never add third-party images, clips or music.
- In CI: don't build, render, upload, commit or push, and touch only `explainers/<id>/`. The workflow does the rest.
- Locally: a real `build` calls paid TTS — ask the owner first; a silent check is `MX_VOICE_PROVIDER=none ... --draft`.

## Adding or reordering topics
Edit `factory/daily_queue.json` (unique ids `zero-to-ai-NN-<slug>`, `status: "todo"`, topic in Marathi + English terms),
then `python -m unittest tests.test_daily -v`. Each new topic must follow from the previous part.
