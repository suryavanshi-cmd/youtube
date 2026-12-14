# "Studio" style — realistic Blender scenes (ADR 0008)

Real-looking objects on a seamless light backdrop, like product photography: PBR materials (copper, gold, chrome,
solder mask, glass), three soft area lights, AgX tone mapping, shallow depth of field, a slow cinematic orbit with a
push-in. It sits between cartoon canvas scenes without a jarring cut because the backdrop (#ECEEF2) matches paper.

## Use it in a brief
A scene opts in; the rest of the video keeps its style:
```json
{"name": "AND", "engine": "blender", "template": "studio_gate", "seconds": 9,
 "ost": "AND — दोन्ही हवेत", "voiceover": "…", "params": {"gate": "AND", "hold": 2.5}}
```
Marathi goes in `ost` and the voiceover (captions); Blender params stay Latin/digits (validator enforces it).

| Template | Shows | Params |
|---|---|---|
| `studio_gate` | toggle switches → logic chip → glass bulb, steps through the truth table | `gate` NOT/AND/OR/XOR/adder, `rows`, `hold` |
| `studio_switch` | battery → transistor → bulb; current pulses wait at the transistor until the gate button is pressed | `press_at` (0–1 or cue id), `label` |
| `studio_chip` | GPU package macro (metal die, gold-ended capacitors), push-in, count-up number | `count_to`, `label`, `suffix` |

Shared pieces for new templates live in `explainer/blender/studio.py`: `setup`, `camera`, `orbit`, `pbr`,
`textured`, `glass`, `board`, `trace`/`set_flow`, `ic`, `toggle`/`set_toggle`, `bulb`/`set_bulb`, `label`,
`enter` (pop, zoom, rise, drop, slide_l, slide_r). Templates set `BLOOM = studio.BLOOM` so the white floor never glows.

## Render profiles (`MX_RENDER_PROFILE`)
| Profile | EEVEE samples | Ray tracing | Measured, 1080×1920, M4 Mac mini, bpy 5.2.5 LTS |
|---|---|---|---|
| `draft` | 8 | off | ≈0.4 s/frame (≈0.17 at half size) |
| `preview` (default) | 16 | off | ≈0.70 s/frame (≈0.25 at half size) |
| `final` | 48 | on (reflections, GTAO, 2 shadow rays) | ≈3–5 s/frame |

`--draft` builds still render half resolution and every 2nd frame. `MX_BLENDER_ENGINE=cycles` uses Cycles on Metal
(adaptive sampling, denoising). `MX_BLENDER_SCALE=0.5` renders half width and height and upscales at encode:
about 2.5× faster and hard to tell apart on a phone. Benchmark numbers for a whole build: `docs/STUDIO-BENCHMARK.md`.

## Cache and recovery
`blender_engine.scene_key(job)` = sha256 of the scene job (params, timing cues, size, fps) + the template file,
`lib.py`, `studio.py`, `render_scene.py`, engine and profile. The key and the mp4's size sit in `scenes/NN.key`;
an unchanged scene is reused, a changed one re-renders. The mp4 is written to a temp file and renamed, so a crash
never leaves half a scene. `MX_NO_CACHE=1` forces a re-render.

## Interactive look-development (optional, not used by builds)
Blender MCP (`ahujasid/mcp-for-blender`, GPL-3.0, separate process) lets Claude, Codex or Antigravity drive a running
Blender GUI to inspect a scene. It needs the Blender 5.2 app (not only the pip module) and its add-on enabled.
Production renders never depend on it.

## Reference repos checked (2026-12-10, GitHub API)
| Repo | Licence | Used now | Verdict |
|---|---|---|---|
| ahujasid/mcp-for-blender (was blender-mcp) | GPL-3.0 | no | look-dev only, separate process; install when the Blender app is installed |
| ManimCommunity/manim | MIT | no | its rate functions/easing match ours; no dependency needed |
| princeton-vl/infinigen | BSD-3 | no | procedural environments; very heavy, worth it only for nature scenes |
| DLR-RM/BlenderProc | GPL-3.0 | no | idea taken: render as a pure function of scene params, deterministic seeds |
| makehumancommunity/mpfb2 | GPL code, CC0 base assets | no | path to realistic humans (pending) |
| makehumancommunity/mpfb-mcp | GPL-3.0 | no | new (10 stars); revisit with MPFB2 |
| DanielSWolf/rhubarb-lip-sync | MIT (core) | no | English recogniser; for Marathi use our word timings → visemes instead (pending) |
| JacquesLucke/animation_nodes | GPL-3.0 | no | superseded by Geometry Nodes in Blender 4+/5 |
| BradyAJohnston/MolecularNodes | GPL-3.0 | no | only for molecule/biology topics |
| BlenderKit/Blendkit | GPL-2.0 add-on; asset licences vary | no | assets need per-asset licence checks and an account |
| CGArtPython/blender_plus_python | MIT | no | tutorials; patterns match `lib.py` |

## Pending (not built yet)
- Photoreal presenter: MPFB2 human + Rigify + face shape keys, skin/hair/eye materials, blink/breath, gestures.
- Viseme lip-sync from `timing.json` words (Marathi grapheme → viseme table), sharing the html host's timing.
- Motion blur (needs keyframes or sub-frame updates; templates are pure functions of t today).
- Asset library (HDRIs, Poly Haven CC0 models/materials) with a manifest and checksums; currently all procedural.
- Wipe/mask transitions across scenes, particles, exploded views, Geometry Nodes helpers.
- Parallel scene rendering (one GPU: run 2 processes and measure first) and frame-range resume inside a scene.
- Cloud GPU rendering: only after these local numbers are reviewed and spending is approved.
