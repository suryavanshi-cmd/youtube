# Archive style — hand-made motion design for मराठी सेन्स

Our own house style, studied from the techniques (not the assets) of Jordan Watkins (@jordans.archivess) and,
for pacing/branding, Tohid Golkar's portfolio reel. Analyses: `docs/styles/references/`.
Turn it on with `"theme": {"style": "archive", ...}` and the `archive_*` templates.

> Originality rule: we copy *techniques* (paper + ink + one accent, stepped boil, hard cuts, tactile foley),
> never his characters, drawings, sounds, captions or the Hand-Drawn Animator plugin's look 1:1.
> Our mascots (idea blob + logic block), sprites and paper texture are drawn in our code.

## 1. The 12 rules

| # | Rule | How it is done here |
|---|---|---|
| 1 | **Three colours.** Paper `#ECEBE7`, ink `#121111`, one accent crimson `#B81D24`. Thermal orange `#FF6B00` and gold `#EBB036` only as rare accents. | `theme` block below; templates read `T.accent / T.primary / T.good`. |
| 2 | **Two worlds.** Alternate warm paper and deep void (`#0A0A0B`); red field for "character" moments. | `params.canvas: "paper" \| "void" \| "red"` on any archive scene. Plan the order: paper → void → paper → red → void. |
| 3 | **Everything boils on 2s.** Lines, doodles, texture re-jitter 12×/s; type snaps on 1s. | runtime `BOIL()=12` in archive; `g.step(t, 12)` for stepped motion. |
| 4 | **Tactile grime.** Paper fibres, film grain, faint scanlines, dust that changes every 2 frames. | `archiveBackground` + `archiveChrome` in `runtime.js`. |
| 5 | **Hard cuts only.** No cross-fades. A 4-frame punch-in (1.045 → 1) on every cut. | archive branch of the scene transition. |
| 6 | **Type is the hero.** Short lines, sentence case, clean sans (Archivo / Mukta), words *snap* in. | `archive_type`. |
| 7 | **Annotate like a human.** Marker circle (two loose loops), wavy underline, red strike, handwritten note + arrow, blinking cursor. | `archive_type` params `circle / underline / strike / note / cursor`. |
| 8 | **Draw the structure.** Rules/systems are drawn as red-marker constructions: grid, wheel, golden spiral, step flow, then labels are *stamped*. | `archive_sketch` modes `grid / wheel / spiral / steps`. |
| 9 | **Mixed media.** 8-bit pixel sprites against paper; thermal-mapped photo against void. | `archive_pixels`, `archive_thermal` (use your own photo in `assets/`). |
| 10 | **Metaphor characters.** Two silhouettes for two forces (curiosity vs discipline, theory vs practice). | `archive_duo`. |
| 11 | **Foley on every motion.** Pencil scratch on a circle, paper on a reveal, shutter on a word, thud on a cut. | `cues[].sfx`: `scribble`, `paper`, `shutter`, `thud` (+ `pop`, `tick`, `whoosh`). |
| 12 | **Breath before the drop.** Music ducks out ~0.3 s before each cut, then a thud. Jazzy/lofi bed with vinyl. | `"music": {"mood": "lofi", "bpm": 80-92}`. |

## 2. Brief skeleton

```json
"music":  { "source": "procedural", "bpm": 86, "key": "C major", "mood": "lofi", "volume": 0.22 },
"theme":  { "style": "archive", "bg": "#ECEBE7", "ink": "#121111", "primary": "#FF6B00",
            "accent": "#B81D24", "good": "#EBB036", "text": "#121111", "muted": "#6B6A66", "grid": false },
"host":   { "enabled": false },
"captions": { "max_chars": 18, "ost": false }
```
OST headlines are off: the type *is* the scene. Captions render as small paper "stickers" (libass box), readable on every canvas.
Full example: `explainers/archive-learning-rules/brief.json` (7 scenes, 36 s).

## 3. Scene grammar (30–60 s Short)

| Beat | Seconds | Template | Canvas | SFX |
|---|---|---|---|---|
| Hook: a belief, then "that's wrong" | 3–4 | `archive_type` + `strike` + `note` | paper | `scribble` on the word |
| Turn: the real mechanism | 4–5 | `archive_thermal` | void | `thud` on the cut |
| Structure: the rules | 5–7 | `archive_sketch` (`steps`/`grid`) + `mark` | paper | `scribble` on `mark` cue |
| List: one word per hit | 5–7 | `archive_pixels` (2–4 items) | paper → void | `shutter` / `paper` / `pop` per item |
| Depth: how it grows | 4–5 | `archive_sketch` (`spiral`/`wheel`) | paper | — |
| Two forces | 4–5 | `archive_duo` | red | `thud` on the bump |
| Close: "the next one is yours" | 3–4 | `archive_type` + `underline` | void | — |

Pacing targets (measured on Jordan's reels with `tools/reel_lab`): a visual change every 1–2 s inside a scene,
a hard cut every 3–5 s, first cut before 4 s, every cut on a sound hit.

## 4. Technique map — what his reels use and our equivalent

| Seen in the reels | Tool he likely uses | Our equivalent |
|---|---|---|
| Hand-drawn text drawn stroke by stroke | his own AE/Premiere plugin "Hand-Drawn Text Animator" | `archive_type` snap + marker annotations (Devanagari stroke-writing isn't possible from fonts; we annotate instead) |
| Frame-by-frame doodles on blue screen | Procreate Dreams → keyed in After Effects | seeded jitter paths, 12 fps (`hand()` helpers) |
| Thermal / infrared silhouette | Roto Brush + Levels + Colorama/Gradient Map + Posterize Time 12 | `archive_thermal` gradient-maps *your* photo once, steps at 12 fps |
| 8-bit icon wheel in 3D space | Aseprite sprites + AE 3D camera | `archive_pixels` (2D wheel, whip spin, smear copies) |
| Red-marker rule-of-thirds / golden spiral / colour wheel | Procreate marker brushes | `archive_sketch` |
| Two silhouette mascots | frame-by-frame animation | `archive_duo` (our own characters) |
| Paper texture, grain, scanlines | scanned textures on Multiply/Overlay | runtime archive background + chrome |
| Dense foley, dropouts before cuts | Premiere: VO / SFX / music tracks | `music.mood = lofi` + cue `sfx` |

Not reproducible in code (needs a camera or After Effects): real hands behind paper, rotoscoped video, live drawing BTS.
For those, film a short clip and use `image_kenburns` / an edited clip; keep the archive grading.

## 5. Checklist before render
- [ ] ≤ 3 colours per scene; red used for *one* thing per scene.
- [ ] canvases alternate; no two void scenes in a row.
- [ ] every scene has one annotation (circle / underline / strike / mark / cursor).
- [ ] every cue that draws something has an `sfx`.
- [ ] `python -m explainer still ... --scene N --t <end-0.3>` looked at for every scene.
- [ ] `python -m tools.reel_lab.analyze videos/<id>.mp4` shows mostly "on 2s", cut↔sound sync ≥ 0.8.
