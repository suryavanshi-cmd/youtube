---
name: marathi-explainer
description: Make a 45–180s vertical (9:16) Marathi informational / explainer video (YouTube Shorts, Reels) from a topic — research, Marathi script, scene plan, TTS voiceover, canvas motion graphics and Blender 3D scenes, karaoke Marathi captions, procedural music, QA. Use when asked to make, script, render or fix an explainer / informational / educational video in Marathi (or "like zero-to-ai").
---

# Marathi explainer video factory

Pipeline: **topic → research → brief.json → voice → render → captions + music → assemble → QA → (manual, private) upload**.
Everything is driven by one file: `explainers/<id>/brief.json`. Code lives in `explainer/`.

```
python -m explainer setup                               # fonts + dependency check (first time)
python -m explainer templates                           # scene template catalogue + params
python -m explainer new <id> --channel marathi_sense    # skeleton brief
python -m explainer validate explainers/<id>
python -m explainer voice    explainers/<id>            # TTS -> build/<id>/timing.json
python -m explainer still    explainers/<id> --scene 3 --t 1.5   # one PNG, fast look
python -m explainer preview  explainers/<id>            # live scrub player (browser)
python -m explainer render   explainers/<id> [--scenes 2,5] [--draft]
python -m explainer assemble explainers/<id>            # -> videos/<id>.mp4 (+ .jpg, .json)
python -m explainer build    explainers/<id> [--draft]  # everything + QA
python -m explainer qa       explainers/<id>            # report + build/<id>/qa/contact.jpg
python -m explainer upload-cmd explainers/<id>          # prints private upload.py command
```
Series voice (ADR 0010): `"voice": {"provider": "google", "voice": "mr-IN-Chirp3-HD-Charon"}` + `GOOGLE_TTS_API_KEY`;
alternative `{"provider": "sarvam", "voice": "shubh"}` + `SARVAM_API_KEY`.
(compare voices: `python -m explainer voice-samples explainers/<id> --voices shubh,manan,shreya,ishita`).
Offline dry run (no TTS network): `MX_VOICE_PROVIDER=none python -m explainer build ... --draft`.
Force Cycles for Blender (no GPU / EEVEE fails): `MX_BLENDER_ENGINE=cycles`.

## Strategy, algorithms, related skills
- Content strategy (hooks, simple-Marathi analogies, retention, packaging): [docs/STRATEGY.md](../../../docs/STRATEGY.md)
- How the pipeline works (timing fit, captions, lip-sync, IK, music, mix): [docs/ALGORITHMS.md](../../../docs/ALGORITHMS.md)
- Writing guide: [references/marathi-style.md](references/marathi-style.md) · templates: [references/templates-howto.md](references/templates-howto.md)
- `/make-video <topic>` runs the whole flow · `/series-episode` next शून्य ते AI part (also the daily cloud run) ·
  `/cut-short` 60 s cut of a long video · `/fix-daily-run` failed cloud run · `/new-scene-template` · `/pick-voice` ·
  `/publish-video` (user-only) · `/write-spec` before pipeline code changes

## Agents (in `.claude/agents/`) — run in this order
| Step | Agent | Output |
|---|---|---|
| 1 | `topic-researcher` | `explainers/<id>/research.md`: verified facts + https sources, hook angle |
| 2 | `marathi-scriptwriter` | `brief.json` scenes: `voiceover`, `ost`, title/description/tags |
| 3 | `fact-checker` | `explainers/<id>/factcheck.md`; fixes or flags every claim |
| 4 | `scene-director` | picks `engine` + `template` + `params` per scene; writes new templates if needed |
| 5 | `blender-artist` | only when a scene needs new/changed 3D (`explainer/blender/templates/*.py`) |
| 6 | `render-qa` | builds, looks at frames, fixes timing/layout, reports |
| 7 | `publisher` | final metadata + the **private** upload command; never publishes |
| — | `retention-architect` | long-form outline from a Short that worked |
| — | `channel-analyst` | analytics → next topics, hooks, queue proposals |
| — | `spec-reviewer` | checks a pipeline-code diff against its spec's ACs |

Run them yourself sequentially with the Agent tool when the user asks for a full video; for a quick
change (one scene, one line) just do it directly. Each agent's file says exactly what it may edit.

## Brief rules (validated by `explainer/brief.py`)
- `channel` must exist in `factory/channels.json` with `language: "mr"` (e.g. `marathi_sense`).
- `kind: "factual"` needs ≥1 `https://` source. `rights_confirmed`, `synthetic_media_reviewed` must be `true`
  — set them only after the user confirms they own/licensed every asset and reviewed YouTube's AI-content disclosure.
- 8–14 scenes for ~60s. Scene `seconds` is a **minimum**; the voice step grows a scene to fit its VO.
- `voiceover` ≤ 320 chars; `ost` ≤ 60 chars (headline, may keep English tech terms).
- Blender params: **Latin/digits only** (Blender can't shape Devanagari). Marathi always goes in `ost`/`voiceover`
  (burned by libass) or in html params (Chrome shapes it).

## Marathi writing for TTS (read `references/marathi-style.md`)
- Spoken, warm, "आपण/तुम्ही" register; short sentences; one idea per scene; ~12–15 words per 4–5s scene.
- Audience: 11th/12th and college students. Keep common English tech words in English in `voiceover` and `ost`
  (`CPU`, `token`, `model`, `training`); for TTS map them once in the brief's `pronunciation` (`{"GPU": "जीपीयू"}`) or use a scene's `spoken_voiceover`.
- Numbers: say them in words in `voiceover` when ambiguous (“दोन हजार चोवीस”), show digits on screen.
- Scene 1 = a question or surprising fact in ≤ 3s. Last scene = callback to the hook + CTA.

## Two looks
- `theme.style: "neon"` — dark tech look (`explainers/zero-to-ai`).
- `theme.style: "cartoon"` — **white paper, ink outlines, hand-drawn wobbly lines, pastel fills**, Baloo 2 + Kalam fonts,
  highlighter-box headlines, playful music (`music.mood: "playful"`) and an original presenter character **Gappu**
  (`host.enabled: true`) who lip-syncs to the voiceover, blinks and gestures. Example: `explainers/gpu-deep-dive`.
  - Per scene: `params.host = {"mode": "corner"|"full"|"off", "pose": "talk|point|wow|think|wave|thumbs", "say": "bubble", "at": [x, y]}`.
  - `corner`: small full-body Gappu bottom-left. `half`: **big, zoomed waist-up Gappu who explains with open-palm hand
    gestures** (`pose: "explain"`) and automatically points at each fact on `spec_card`; captions move to his right.
    Use `full` for intro/outro with `host_talk`. Example of `half`: `explainers/fastest-cpu-gpu-2026`.
  - Kid-simple analogies work best: CPU = हुशार आचारी, GPU = पोळ्या लाटणारे हजारो मदतनीस (`kitchen`),
    cache/RAM/SSD = डबा/कपाट/गोडाऊन (`memory_shelves`), transistor = बटण (`switches`), clock = ठोके (`clock_tick`).
  - "All Marathi": write brand names in Devanagari on screen (आरटीएक्स 5090), keep only digits/units in Latin.
  - Every html template works in both looks; the cartoon-first ones are `host_talk, pixel_zoom, cpu_vs_gpu, triangle_raster,
    gpu_anatomy, simt_warp, memory_highway, matrix_multiply`.
  - Deep explainers: 15–20 scenes, ≤180s (`format.max_seconds: 180`); build up basics → mechanism → why it matters → recap.

## Visual rules
- Canvas 1080×1920. Stage (visuals) y 470–1380; OST headline at top (~y 190); captions bottom (~y 1480–1560).
  Bottom 330px and right 150px are covered by Shorts UI — templates already respect this.
- Mix engines: mostly `html` templates (fast, crisp Marathi) + 1–3 `blender` scenes for "wow" 3D moments.
- Technical topics: show each process with `manim` scenes (code that runs line by line, KV cache, batching, memory
  grids). See the `code-animation` skill.
- Every scene must *show* what the VO *says* (concrete numbers, icons, diagrams), never generic b-roll.
- Prefer existing templates (`python -m explainer templates`). New template → see `references/templates-howto.md`.

## Done means
`build` finishes, `qa` has no errors, you looked at `build/<id>/qa/contact.jpg` and scene frames,
duration ≤ `format.max_seconds`, and you give the user: video path, length, LUFS, and the upload command
(private). Do not run `upload.py` unless the user explicitly asks; never pass `--privacy public`
without their explicit approval.
