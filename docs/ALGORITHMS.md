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
need_i   = lead_i + vo_seconds_i + tail_i      (per-scene voice_override supported)
frames_i = max(ceil(planned_i × fps), ceil(need_i × fps))
scene_i  = frames_i / fps
start_i  = Σ scene_<i
```
Scenes grow to fit speech, snapped to integer frame counts so audio/video never drift. `load_timing()` validates a SHA-256 `fingerprint` over `fps`, `voice`, `pronunciation`, scene text, and `vo_file` file bytes so same-count edits never reuse stale timing. QA warns when a scene grew > 1.5 s.

## 4. Word timing, pronunciation & forced alignment — `explainer/tts.py`
- **Spoken vs. Display text:** `spoken_text_for_scene()` feeds `scene.spoken_voiceover` (or `brief.pronunciation` whole-token substitutions) to TTS while `captions.py` renders clean display words from `scene.voiceover`.
- **Timestamps:** Providers with timestamps (`edge` WordBoundary, `elevenlabs` character alignment) are mapped back onto script words via greedy 4-word look-ahead (`timing_source: "provider"`).
- **Colab GPU Forced Alignment (`MX_ALIGNER_URL`):** For providers without timestamps (`sarvam`, `google`, `file`), setting `MX_ALIGNER_URL` routes `(WAV, spoken_text)` to `workers/colab_gpu_worker.py` (`ctc-forced-aligner`) for millisecond word sync (`timing_source: "forced_aligned"`).
- **Grapheme fallback:** Without an aligner, `estimate_words()` weights each word by `letters_without_matras + 1.2` (`timing_source: "estimated"`). `validate_word_timings()` clamps/enforces monotonicity.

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
`fluid` templates lay out inside the active stage:
- **`9:16` (`1080×1920`):** `STAGE_FULL` (`900×910`), or `STAGE_CORNER` (`900×680`) above the bottom-left/right presenter; non-fluid templates scale uniformly by `680/910` about `(540, 470)`. Templates with bottom controls (`macro_zoom`, `system_arch`, `bug_vs_fix`, `compare_split`, `cheat_sheet`) reserve presenter clearance only when `!g.wide && S.h < 750`.
- **`16:9` (`1920×1080`):** `STAGE_FULL` (`1613×734`), or side-by-side `STAGE_CORNER` (`1286×734`) next to Gappu; non-fluid templates scale uniformly by `STAGE_CORNER.w / STAGE_FULL.w` centered inside `STAGE_CORNER` (left or right opposite the presenter), while `host.say` bubbles and `auto-pointing` targets (`state.hostTarget`) map into widescreen coordinates.
- **`g.wide` layouts:** `system_arch` switches to Left→Right flow (cache branch underneath), `bug_vs_fix` and `compare_split` render side-by-side cards, and `cheat_sheet` arranges into a 2-column grid. `pause_question` puts options in a 2-column grid; in 9:16 it keeps rows ≥84 px and moves the countdown right under them. Its reveal and `recap_quiz` answers switch on hard time thresholds (`t >= tReveal`), not on eased progress, because `E.outBack(0)` is ~1e-16, not 0.
- **Camera pan & zoom (`runtime.js: cameraAt()`):** Optional `params.cam` keyframes `[[u_or_s, cx_or_rx, cy_or_ry, zoom], ...]` interpolate smoothly with `inOutCubic` on `lctx` (clipped cleanly to the stage box when `zoom > 1.01`).
- **Opt-in fill camera (`runtime.js: cameraCfg / measureBounds / cameraAt`, portrait only):** `theme.camera` (or `params.camera`, `false` = off) `{fill, zoom, max_scale, host_scale, box, focus}`. At scene setup the template is drawn at 40/70/97 % of its length and the union of its non-transparent pixels (alpha > 40, 3 px stride) is taken as the content bounds. Each frame the template is re-rendered (vector, so text stays crisp) under `translate(box centre) · scale(k) · translate(-bounds centre)`, where `k = clamp(min(box.w/bw, box.h/bh), 0.5, max_scale) · lerp(1/zoom, 1, t/dur)`, a slow push-in that ends exactly at the fitted size. Default `box` is `[60, 330, 870, 900]` (`1050` tall without a presenter), i.e. inside the Shorts safe zone and above the corner presenter; `host_scale` shrinks the corner presenter. It replaces the 0.747 shrink of non-fluid templates and maps `state.hostTarget` through the same affine; `half`/`full` presenter scenes and landscape are untouched. Pure function of `t`; with no `camera` the code path is skipped (verified pixel-identical on `zero-to-ai` and `fastest-cpu-gpu-2026`). New portrait cartoon briefs (`explainer new`, `factory.strategies.make_brief`) start with `brief.NEW_BRIEF_CAMERA` = `{fill: true, zoom: 1.08, max_scale: 2.4, host_scale: 0.62}`; existing briefs and generated series files are not changed.

## 11. Procedural music — `explainer/music.py`
- Chord loop: minor i–VI–III–VII or major I–V–vi–IV, voiced from the key root; 2 bars per chord.
- Instruments are additive synthesis (band-limited saw/square from harmonics), plucks (sine + 4th harmonic, exp decay),
  kick (pitch-swept sine), clap/snap (filtered noise bursts).
- Beat grid from BPM; **scene boundaries drive transitions**: riser (rising noise + sweep) ends exactly on each cut,
  then impact (sub drop) or pop (playful mood).
- **Intra-scene micro-SFX (`sfx`):** Cue-synced `pop`, `tick`/`key`, `whoosh` (camera zooms), `ding`, and `buzz` events layer onto the stereo grid from `timing.json` `cues` and `params.cam`.
- Master: soft clip `tanh(1.4x)/tanh(1.4)`, peak-normalise to −1 dBFS, 0.6 s fade-out.

## 12. Mix — `explainer/assemble.py`
```
VO_i ─adelay(start_i + lead)─► amix ─► highpass(80) ─► eq(3kHz +2.2dB) ─► acompressor(3:1) ─► VO ─┬─ amix ─► loudnorm I=−14 TP=−1.5
music ─volume─► sidechaincompress(key = VO, ratio 8, attack 15 ms, release 350 ms) ─────────────────┘
```
Two passes: the audio graph above writes `mix.wav` (PCM 24-bit), then one video encode (concat → ASS burn → H.264 CRF 18)
muxes it as AAC. A single graph with every VO file as its own input deadlocked ffmpeg 9.1 at the first scene cut.
All scene clips are full-range `yuvj420p` (html JPEG frames are full range; Blender clips are converted to match),
because a colour-range change inside the concat list also stalls the encode. Three cover frames (`hook`, `mid`, `climax`) and `title_variants` export to `videos/<id>.json` for A/B testing.

## 13. Blender scenes — `explainer/blender/`
- `build(ctx)` creates objects once; `update(ctx, t)` sets every animated value from t; the renderer loops frames
  itself (no keyframe/fcurve API → works on Blender 4.2–5.x).
- `lib.camera()` uses `sensor_fit = "VERTICAL"` (`sensor_height = 48.0`) when `resolution_x > resolution_y` so `16:9` landscape renders preserve full vertical framing; `blender_engine.still()` honors `brief["format"]`.
- Bloom via compositor Glare (node-group API on Blender 5, `scene.node_tree` on 4.x).
- EEVEE first, automatic Cycles fallback; `--draft` renders every 2nd frame at half resolution and holds frames.
- Studio style (ADR 0008, `studio.py`): AgX view, seamless floor + world in the backdrop colour, key/fill/rim area
  lights aimed at the subject, DOF focused on the orbit target every frame. Camera `orbit()`: angle eases across
  `swing_deg`, radius shrinks by `push`·out_cubic(u), plus a 25 % dolly-in during the first 0.9 s.
  `studio_gate` splits `[hold, 0.94·dur]` evenly over the truth-table rows; per row: lever flip 0–0.3 s,
  input traces grow 0.25–0.75 s, output trace + bulb 0.75–1.05 s (NOT drives its output from 0.25 s).
- Render profiles `MX_RENDER_PROFILE` = draft | preview | final set EEVEE samples / ray tracing (or Cycles samples).
- Scene cache: `scene_key` = sha256(job without `out` + template, lib, studio, render_scene sources + engine +
  profile). `scenes/NN.key` stores "key size"; a match skips the render. mp4 goes to `.NN.tmp.mp4`, then `os.replace`.
- `MX_BLENDER_SCALE` (default 1.0) multiplies the Blender render size; the encode lanczos-upscales to the brief size.
  0.5 = a quarter of the pixels (M4, EEVEE preview: 0.70 → 0.25 s/frame).

## 14. QA — `explainer/qa.py`
Duration ≤ max, stream sanity (matching `brief.format` width×height, audio present, `nb_frames` parity, A/V duration delta), EBU R128 loudness within −14 ± 2 LUFS, per-scene VO peak > −55 dB, monotonic word timings, cue frame bounds, `brief_hash` / `output_sha256` manifest fields, `publishable` flag (`voice.provider != "none"`), `timing_sources` provenance, grown scenes, speech-rate sanity, two frames per scene (35 % and 80 %, `540px` portrait or `960px` wide) + contact sheet for visual review by `render-qa`.

## 15. Cross-engine semantic cues — `explainer/tts.py: resolve_cues`
- `Scene.cues[]` (`id`, `word`, `occurrence`, `action`) resolves the N-th normalized word match (already lead-adjusted) to canonical scene-local integer frame `frame = clamp(0, frame_count - 1, round(start * fps))`.
- HTML runtime exposes `g.cue(id)` / `g.cueProg(id, t, span)` at `frame / fps`; Blender `render_scene.py` exposes `ctx.cue(id)` / `ctx.cue_prog(id, t, dur)` with `blender_frame = 1 + frame`.

## 16. Retention audit, multi-strategy scaffolding & Colab TPU workers — `explainer/audit.py`, `factory/strategies.py`, `workers/colab_tpu_worker.py`
- `python -m explainer audit` checks hook duration (`<= 4.5 s`), greeting-free openers, unmapped Latin acronyms in Marathi TTS, and back-to-back template repeats.
- Cartoon OST digits: `captions.digit_font` wraps each digit run (`₹?[0-9०-९][0-9०-९,.]*%?`) in `{\fnMukta ExtraBold}…{\fnKalam}`, because Kalam's digits are hard to read (Latin 5 ≈ ऽ, ५ ≈ ६).
- `factory/strategies.py` encodes 6 deterministic retention presets (`fireship_speedrun`, `bytebytego_arch`, `branch_macro_micro`, `veritasium_paradox`, `ig_save_cheatsheet`, and `16:9` `longform_documentary`) with built-in pronunciation maps, camera keyframes (`g.cameraAt`), and cue-synced micro-SFX (`tick`, `whoosh`, `ding`, `buzz`, `pop`).
- **Dual-Aspect Rendering (`9:16` & `16:9`):** `runtime.js`, `runtime.html`, `html_engine.py`, `blender_engine.py`, `lib.py`, `captions.py` (including side-aware `CapHalf` margins), `qa.py`, `explainer new --aspect 16:9`, and `factory.strategies` (`--aspect 16:9` / `longform_documentary`) adapt stages, Gappu host placement, speech bubbles, ASS subtitle baselines (`ost_v = 305` for IG Reels `4:5` crop; scaled `1920×1080` layout for widescreen), and optional `MX_VIDEO_CODEC` (`libx264` / `h264_nvenc` / `h264_videotoolbox`), while `assemble.py` generates 3 A/B cover frames (`.jpg`, `_mid.jpg`, `_climax.jpg`).
- `workers/colab_tpu_worker.py` + `explainer/analytics.py` provide JAX/NumPy character 3-gram cosine deduplication (`threshold = 0.82`), Studio/Insights CSV ingestion into `logs/studio.sqlite3`, and Thompson-Sampling strategy selection (`Beta(wins+1, losses+1)`).
- `explainer/storage.py` (zero-dependency AWS SigV4 Cloudflare R2 uploader/presigner) + `explainer/instagram.py` implement HTTPS URL staging and the 3-step Meta Graph API Reels container flow behind `publish-preflight` and `approve_publish=True`.

## Archive style (ADR 0006)
- Boil: rough paths re-seed every `floor(GT * 12)` (archive) instead of `floor(GT * 8)`; `g.step(t, fps)` quantises motion.
- Background: canvas colour from `params.canvas` (paper = theme.bg, void = #0A0A0B, red = theme.accent); seeded paper-fibre
  texture built once, offset jittered per 12 fps step (multiply on light, screen at 18 % on dark).
- Chrome: grain overlay twice, 1 px scanlines every 4 px at 2.2 % ink, 26 dust specks re-seeded per step; ink progress line.
- Cuts: no fade; layer scales 1.045 → 1 over 0.12 s.
- Music `lofi`: rhodes 7ths per bar, walking upright on beats, swung hats (0.62), kick/snare boom-bap, vinyl bed;
  bass and drums mute in the 0.32 s before each scene boundary; thud + paper on the boundary.
- reel_lab cut detection: HSV-histogram jump (adaptive threshold) OR large mean diff OR edge-layout overlap < 0.5
  (edge maps dilated 7 px so line boil does not count as a cut).

## 17. Growth & profit engine — `growth/` (spec 003, ADR 0009)
- **Ledger**: JSON Lines in `growth/data/` (`costs`, `revenue`, `videos`, `metrics`). Append-only; an `invoice` cost
  replaces `estimate` rows with the same (video, category, provider); a re-synced `youtube_analytics` revenue row replaces
  the previous one for the same (video, stream, period).
- **P&L**: cost = variable entries + fixed monthly costs split evenly over videos published that month. RPM = real
  (revenue / views x 1000) when revenue exists, else the assumption in `pricing.json` (flagged `rpm_is_real: false`).
  Break-even views = ceil(cost / RPM x 1000); undefined when RPM is 0.
- **Policy gate**: similarity = 0.6 x Jaccard of voiceover character 4-grams + 0.4 x difflib ratio of scene-template
  sequences, against the channel's 30 most recent briefs; >= 0.80 BLOCKs (WARN if declared `variant_of`). Word lists
  (EN + Marathi) use word boundaries for Latin terms and substrings for Devanagari.
- **Review**: thresholds per format (`review.THRESHOLDS`); the biggest fall of `audienceWatchRatio` after 30 s is mapped
  to a scene by cumulative planned scene seconds.
- **Topic EV**: see the formula in `growth/topics.py`; all assumptions are returned with each row.

## Outlier lift and search-phrase score (spec 004)
`growth/outliers.py`: per channel and format (Shorts ≤ 180 s, else long), baseline = median views of videos ≥ 3 days
old; skip a format with < 4 such videos; lift = views ÷ baseline (huge ≥ 5, strong ≥ 2, mild ≥ 1.5). Our own videos use
the same function on synced metrics. `growth/keywords.py`: each seed × Marathi/English question words → YouTube
suggestions; phrase score = Σ(10 − rank) over queries, plus how many distinct queries returned it.

## Growth-skill checks (spec 007) — `growth/pacing.py`, `overlap.py`, `funnel.py`, `cadence.py`, `comments.py`
- **Pacing**: scene spans from `timing.json` when its scene count matches, else `max(seconds, 0.15 + chars/13 + 0.4)`
  (13 chars/s ≈ Chirp 3 HD Marathi, an estimate). Hook end = end of the Nth timed word (N = words in sentence 1) or
  `0.15 + chars/13`. Beats = scene starts + question sentences placed proportionally inside their scene; WARN on any
  gap > 40 s.
- **Repeats**: all pairs, `policy.similarity` + difflib title ratio; same channel ≥ 0.80 BLOCK, ≥ 0.55 or title ≥ 0.75 WARN.
- **Separation**: `_hits` of channel `lane` terms on title + tags; cross-channel only on specific (non-generic) terms.
- **Cadence**: IST Mon–Sun weeks from ledger `published`; streak = consecutive hit weeks from the newest finished one.
- **Comment triage**: spam regex → skip; owner-answered → skip; order question < negative < comment < emoji, then likes.

## 18. Manim scenes — `explainer/engines/manim_engine.py`, `explainer/manim/` (ADR 0011)
- Subprocess like Blender: interpreter from `$MX_MANIM_PYTHON` or `.venv-manim/` in the repo or any parent.
  `render_scene.py` reads `job.json` (seconds, fps, width×height·scale, words, cues, index/total, params) and runs
  `templates/<name>.Template` under `tempconfig` (frame height 16 units, 1 unit = 120 px at 1080×1920).
- `lib.MX` keeps a scene clock: `anim(t, ...)` waits until `t` then plays; `until(dur)` pads the end. Time specs:
  fraction, `"2.5s"`, `{"cue": id}`, `{"word": w, "n": k}` (k-th match in the lead-adjusted timing words).
- `batching` uses `plan.static_plan` (requests in waves of `slots`, each wave lasts its longest request) and
  `plan.continuous_plan` (each request starts in the lane that frees first). Both pure, tested.
- `paged_kv` scatters blocks with a fixed stride over the grid (deterministic, no RNG).
- Normalisation: ffmpeg scale to brief size, fps, `tpad` clone of the last frame, `scale=out_range=pc`,
  `-frames:v n` with n = round(seconds·fps), yuvj420p, CRF 17, so concat with html/Blender clips never drifts.
- Cache: `scene_key` = sha256(job without `out` + template, lib, render_scene sources); `NN.key` holds "key size".
  `--draft` renders at scale 0.5 (`MX_MANIM_SCALE` overrides) and upscales.

## Painterly pass
`blender:painterly_pass` uses fixed-depth painted planes for distant hills and clouds,
3D curves and meshes for the traveler and scarf, and seeded meadow strokes. The camera
travels on a smoothstep curve over the scene duration. A tanh head turn centers on
2.1 seconds. Absolute-time sine waves drive hair, scarf and drifting pollen. A scattering
box starts behind the character. Grain overlays the shared glare pass with a fixed,
seeded monochrome field. The standalone final preset averages pairs of 48 Hz samples
before delivering 24 fps. See [the shot guide](styles/PAINTERLY_PASS.md).

### Dusk Wings
Run `MX_BLENDER_ENGINE=cycles python3 tools/painterly_pass.py --wings` for a silent
432×768 portrait at `build/dusk-wings.mp4`. The five-second shot uses the mountain
pass geometry. A tapered lateral crossing and rising sine path drive a butterfly
and its moving point light. Each trailing spark samples an earlier position.
Mirrored wing rotations and the head turn are functions of time. Both template
sources participate in the render cache key. The timing assumes a five-second scene.

## FX layer — `theme.fx` — `runtime.js: fxBackdrop / fxOpener / fxOverlay`
Opt-in (`theme.fx.enabled`, default false; ignored for archive style). Pure functions of `(gt, idx, t)`; no state between frames.
- **Backdrop:** moving glow blobs plus a vendored Three.js (r170) scene of 20 wireframe/translucent shapes, built once with a seeded rng and
  rendered at 0.6× width; on any WebGL failure it silently falls back to blobs only. Drawn over the dot grid (cartoon) or under the vignette (neon).
- **Opener (scene 1, first ~0.55 s):** zoom punch `1 + 0.16·I` easing out (outExpo), shake for t < 0.35 s, white flash plus 28 speed lines for gt < 0.6 s.
  Scene 1 skips the fade-in so frame 0 is never blank. `I` is `fx.intensity` (0.3–1.5).
- **Per scene:** slow 3 % push-in drift and a diagonal light sweep on every cut.
- **`qr_scan` template:** illustrative QR-style grid (real finder squares, timing lines, alignment square; data modules are a seeded hash, never scannable).
- **Good Teacher 3D NPR + BOB + TinyASR + Pro Edit (`ADR 0009` / `specs/003-good-teacher-studio`):**
  - `three_good_teacher`: pure-function-of-`t` WebGL 3D with portrait aspect auto-framing (`W < H ? 1.48 : 1.0`), `THREE.BackSide` inverted-hull ink outlines, speech-driven mouth visemes, and 8 metaphor stages.
  - `gt_mentor_stage` & `gt_metaphor_3d`: Blender 5.2 EEVEE/Cycles NPR via `ShaderNodeLayerWeight` Fresnel rim lights, Solidify flipped-normal ink outlines, matte floors (`rough=0.86`, `visible_glossy=False` area lights), and optional `Bndrwe/bob` `.glb` prop import.
  - `tinyasr_align.py`: local `TelegramMessenger/TinyASR` (`en` / `hi-mr-ur` INT4 Zipformer) word-timestamp alignment wired into `tts.py::forced_align` (`MX_ALIGNER=tinyasr`) + `words_to_visemes()` phonetic bucket mapping (`A`/`E`/`O`/`M`).
  - `pro_edit.py`: deterministic FFmpeg post-production filtergraph (`eq`, `colorbalance`, `unsharp`, `noise`, `vignette`) + hook/pattern-interrupt scorer.
  - `studio/orchestrator.py`: keyword + role trigger routing across 20 department skills (`studio/agents/`, auto-discovered via `.agents/skills.json`) + xQcow1 Anchor/Delta/Scope-Lock meta-prompt translation.

## Cinematic three.js templates (`cine_*`)
- `runtime.html` imports the vendored three.js r170 (`explainer/html/vendor/three.module.min.js`, MIT) into `window.THREE` before templates load.
- A `cine_*` template builds its scene once in `init` (seeded with `g.rng`), sets every transform from `t` in `render`, renders into one shared offscreen `WebGLRenderer` (`preserveDrawingBuffer`), then `drawImage`s it full-frame onto the 2D canvas. Glow is additive sprites, not post-processing, so headless SwiftShader renders it (~6 fps at 1920×1080 on 4 CPU cores).
