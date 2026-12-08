# Algorithms used by the explainer pipeline

Every algorithm here is implemented in code in this repo; file paths point to the implementation.

## 1. Pipeline (DAG)
```
brief.json ─validate─► voice (TTS) ─► timing.json ─┬─► render html scenes (Chrome)   ─┐
                                                   ├─► render blender scenes (bpy)    ├─► concat ─► burn ASS ─► mix audio ─► MP4 ─► QA
                                                   ├─► captions.ass                   │
                                                   └─► music.wav ─────────────────────┘
```
`explainer/__main__.py` (`build`) runs the steps in order; each step is also a separate command and is idempotent.

## 2. Deterministic frame rendering — `explainer/html/runtime.js`
- Each frame is a pure function `frame(t)`: no `Date.now()`, no `Math.random()`, no state carried between frames.
- Randomness = seeded PRNG (mulberry32: `rng(seed)`), so any frame renders identically in any order.
- Capture: Playwright sets `t = f / fps`, draws, reads `canvas.toDataURL`, pipes JPEG/PNG bytes to
  `ffmpeg -f image2pipe` (`explainer/engines/html_engine.py`). Frames = `round(seconds × fps)` exactly.
- Fonts are served over a local HTTP server because Chrome refuses `@font-face` from `file://`.

## 3. Scene timing fit — `explainer/tts.py: synthesize`
```
need_i   = lead + vo_seconds_i + tail          (lead 0.15 s, tail 0.35 s)
scene_i  = ceil(max(planned_i, need_i) × fps) / fps
start_i  = Σ scene_<i
```
Scenes grow to fit speech, snapped to whole frames so audio/video never drift. QA warns when a scene grew > 1.5 s.

## 4. Word timing and alignment — `explainer/tts.py`
- Providers with timestamps (edge WordBoundary, ElevenLabs character alignment) are mapped back onto the
  script's own words (keeping punctuation) with a greedy 4-word look-ahead match on normalised text.
- Unmatched runs are filled by spreading them evenly between known neighbours.
- Providers without timestamps (Sarvam, Google): **grapheme-weighted estimate** — each word gets
  `duration × (letters_without_matras + 1.2) / Σ`, which tracks Marathi syllable length well.

## 5. Caption chunking + karaoke — `explainer/captions.py`
- Greedy chunking: add words while `chars ≤ max_chars` (22, or 15 next to the half-body presenter) and ≤ 4 words;
  break early after punctuation (`, । . ? !`) once the chunk is ≥ 45 % full.
- Each chunk shows from its first word's start to the next chunk's start; each word gets `{\kf<centiseconds>}`
  so libass sweeps the highlight colour in sync with speech.
- libass (HarfBuzz) shapes Devanagari conjuncts correctly for every engine, including Blender scenes.

## 6. Lip-sync — `runtime.js: speech()`
```
if a word is active at t:  open = 0.25 + 0.75 × |sin((t − word.start) × 13 + hash(word) mod 7)|
else:                      open = 0            (closed smile)
```
Word-gated so the mouth closes in pauses; the hash phase stops neighbouring words looking identical.

## 7. Presenter arms — two-bone inverse kinematics — `runtime.js: ik()`
Given shoulder S, hand target H, bone lengths L1, L2:
```
d    = min(|H − S|, L1 + L2 − 1)
a    = acos((L1² + d² − L2²) / (2·L1·d))          # law of cosines
elbow = S + L1 · (cos(θ + bend·a), sin(θ + bend·a)),  θ = atan2(H − S)
```
Poses are just hand targets (explain, talk, point, wow, think, wave, thumbs); `bend` picks the elbow side.
Pointing in `half` mode clamps the arm angle to [−57°, −9°] so the arm never crosses the face.

## 8. Auto-pointing — `spec_card.js` + `runtime.js`
Templates may publish `state.hostTarget = [x, y]` each frame (e.g. the fact row currently highlighted).
The runtime re-maps it through the stage scale and switches the presenter to `point` at that target.

## 9. Hand-drawn "boil" lines — `runtime.js: roughStroke()`
Shapes are sampled into points, each point jittered ±1.1 px with a PRNG seeded by
`hash(shape) + floor(t × 8)` → lines re-wobble 8× per second like hand-drawn animation, but deterministically.
Two passes (full + 35 % alpha thinner) give a pencil feel.

## 10. Stage layout + shrink — `runtime.js: stageFor()`
`fluid` templates lay out inside the active stage (full 910 px tall, or 680 px when the presenter occupies the
bottom). Non-fluid templates are rendered at full size and scaled by 680/910 about (540, 470).

## 11. Procedural music — `explainer/music.py`
- Chord loop: minor i–VI–III–VII or major I–V–vi–IV, voiced from the key root; 2 bars per chord.
- Instruments are additive synthesis (band-limited saw/square from harmonics), plucks (sine + 4th harmonic, exp decay),
  kick (pitch-swept sine), clap/snap (filtered noise bursts).
- Beat grid from BPM; **scene boundaries drive transitions**: riser (rising noise + sweep) ends exactly on each cut,
  then impact (sub drop) or pop (playful mood).
- Master: soft clip `tanh(1.4x)/tanh(1.4)`, peak-normalise to −1 dBFS, 0.6 s fade-out.

## 12. Mix — `explainer/assemble.py`
```
VO_i ─adelay(start_i + lead)─┐
                             ├─ amix ─► VO ─┬─────────────────────────────┐
music ─volume─► sidechaincompress(key = VO, ratio 8, attack 15 ms, release 350 ms) ┴─ amix ─► loudnorm I=−14 TP=−1.5 LRA=11
```
One video encode (concat → ASS burn → H.264 CRF 18) and one audio pass.

## 13. Blender scenes — `explainer/blender/`
- `build(ctx)` creates objects once; `update(ctx, t)` sets every animated value from t; the renderer loops frames
  itself (no keyframe/fcurve API → works on Blender 4.2–5.x).
- Bloom via compositor Glare (node-group API on Blender 5, `scene.node_tree` on 4.x).
- EEVEE first, automatic Cycles fallback; `--draft` renders every 2nd frame at half resolution and holds frames.

## 14. QA — `explainer/qa.py`
Duration ≤ max, stream sanity (1080×1920, audio present), EBU R128 loudness within −14 ± 2 LUFS, grown scenes,
speech-rate sanity, two frames per scene (35 % and 80 %) + contact sheet for visual review by `render-qa`.
