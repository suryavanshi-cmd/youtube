# Studio style: benchmark, build times and regression (10 Dec 2026)

Machine: Mac mini M4, bpy 5.2.5 LTS (pip, in `.venv`), EEVEE on Metal, ffmpeg 9.1. All numbers measured, not estimated,
unless marked.

## Deliverables
| Video | Length | Loudness | Frames | Build |
|---|---|---|---|---|
| `videos/studio-benchmark-15s.mp4` (3 Blender scenes, `final` profile) | 15.0 s | −15.4 LUFS | 450 | 1579 s (≈3.5 s/frame) |
| `videos/zero-to-ai-02-logic-gates.mp4` (भाग २, 7 Blender + 7 canvas scenes, `preview`) | 176.0 s | −14.1 LUFS | 5281 | see below |
| `videos/gpu-deep-dive.mp4` (regression, 19 canvas scenes) | 177.5 s | −14.1 LUFS | — | 167 s |

All three use the free Edge voice. They are previews for review, not uploaded. The भाग २ brief is configured
for Google Chirp 3 HD (paid); the build used `MX_VOICE_PROVIDER=edge MX_VOICE_RATE=+18%` to stay free and ≤180 s.

## Where the time goes (भाग २)
| Step | Time |
|---|---|
| Voice (Edge, cached after first run) | ≈1 min first time, 0 after |
| 7 canvas scenes, 2433 frames (Chrome) | ≈51 s |
| 7 Blender scenes, 2648 frames, `preview`, full size | 34 min (≈0.77 s/frame) |
| Music + captions | seconds |
| Final assembly | **hung 27 min** before the fix; ≈30 s after |
| Whole rebuild with Blender scenes cached | 93 s |

## Per-frame cost of one Blender scene (AND gate, 48 frames, incl. ≈3 s startup)
| Setting | Time | Per frame |
|---|---|---|
| `preview`, 1080×1920 | 36.7 s | 0.70 s |
| `preview`, `MX_BLENDER_SCALE=0.5` (540×960, upscaled) | 14.7 s | 0.25 s |
| `draft`, half size | 10.8 s | 0.17 s |
| `preview`, 2 processes in parallel | 30.9 s | 0.59 s (GPU already busy: +16 %) |
| `preview`, 4 processes in parallel | 32.1 s | 0.61 s |
| `final`, 1080×1920 (benchmark) | — | ≈3.5 s |

Conclusion: the M4 GPU is the bottleneck. Running scenes in parallel barely helps; rendering fewer pixels does.
At half size the 7 Blender scenes of भाग २ take ≈11 min instead of 34, so a whole episode is ≈13 min.

## Failures found and fixed
1. **Assembly hang (27 min, never finished).** Two causes: canvas clips are full-range `yuvj420p`, Blender clips
   were `yuv420p`, and the range change at the first canvas→Blender cut stalled the concat; and one ffmpeg graph with
   all 14 voice files as inputs deadlocked. Fix: Blender clips are encoded full range, and `assemble.py` mixes the
   audio to `mix.wav` first (≈6 s), then does one video encode. Existing Blender clips were converted in place
   (re-encode only, no re-render). This affected any video that mixes canvas and Blender scenes.
2. ADR 0007 was missing its `## Confirmation` heading, which failed `test_claude_code_layout`. Fixed.

## Regression
- `python -m unittest discover -s tests`: `Ran 54 tests ... OK`.
- `gpu-deep-dive` (19 scenes) rebuilt end to end: 177.5 s, −14.1 LUFS, contact sheet checked. Its warnings
  (scenes 13–18 grow 1.6–3.8 s to fit the voice) come from the brief and existed before.
- `zero-to-ai` (episode 1) Blender scene `chip_flythrough` still renders on bpy 5.2.5 (8.3 s still).

## Google Colab (assessment, not run)
- TPUs cannot render Blender. Only Colab GPUs (T4, L4, A100) are useful.
- Third-party posts say Google AI Ultra includes about 2,000 Colab compute units a month; Google's own post
  confirms Colab benefits but the unit count should be checked in the Colab billing page.
- EEVEE is the engine this style is tuned for. Headless EEVEE on Linux needs a working EGL/GPU context, which is
  not reliable on Colab; Cycles (CUDA/OptiX) is the dependable path there, and Cycles needs more samples than EEVEE
  for the same look, so the per-frame win over the M4 is unknown until one scene is timed.
- Overheads per session: installing Blender/bpy (≈1–2 min, estimate), cloning the repo, and bringing results back.
  Frames must be encoded to mp4 on Colab (≈25 MB per episode) rather than copying PNGs (≈5–6 GB).
- `workers/colab_gpu_worker.py` already has `render_blender_gpu(job_json)`; its README's "10–30×" figure is not
  measured.

Recommendation: use `MX_BLENDER_SCALE=0.5` locally now (3× faster, no setup, no accounts). Try Colab only as a
parallel worker for long episodes, after timing one scene there with Cycles.

## Blockers and pending
- Blender MCP (`mcp-for-blender`) not installed: it needs the Blender desktop app, and only the `bpy` module is
  installed. The headless pipeline does not need it.
- The longer write-up the owner sent as a second message was not visible in this thread; not applied.
- Studio style pending items: see `docs/styles/STUDIO_STYLE.md` → Pending (MPFB2 humans, viseme lip-sync, motion
  blur, HDRI/asset library, wipes and particles, frame-range resume).
- Cosmetic: in `studio_gate` the 0/1 digit by the bulb is small, and the karaoke caption sits over the right-hand
  switch in gate scenes.
- `studio-benchmark-15s` scene `.key` files predate the profile-aware key, so a rebuild would re-render it.
