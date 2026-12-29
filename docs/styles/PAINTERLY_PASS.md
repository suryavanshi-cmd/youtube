# Mountain Pass · a five-second lighting and acting study

Render locally from the repository root with Blender and FFmpeg on PATH.
Tested with Blender 4.3.2 on CPU. The command produces a silent proof and refuses
to replace an existing output. Blender uses temporary PNGs until encoding finishes.

```bash
MX_BLENDER_ENGINE=cycles python3 tools/painterly_pass.py
MX_BLENDER_ENGINE=cycles python3 tools/painterly_pass.py --portrait --output build/portrait.mp4
```

Add `--final --output build/master.mp4` for 1080p. This costs 240 renders at
32 samples versus 60 renders at 8 samples in the 360p proof. Test the framing
before the long render. The proof holds each drawing twice at 24 fps.

For an explainer, select this scene in the existing brief and keep narration,
sources and caption fields in the usual places. The normal engine uses the
brief's frame rate. Only the standalone final preset performs exposure averaging.

```json
{"engine":"blender","template":"painterly_pass","params":{"seed":17,"haze":0.005,"grain":0.035,"shutter":0.5}}
```

## Production order and review

| Stage | Owner | Work and sign-off |
|---|---|---|
| 1 | Art director | Set a warm horizon against violet ridges. Edit the cloud silhouettes in landscape(). Check the eye line against the sun at both ends. |
| 2 | Environment artist | Keep strokes attached to their depth planes so the paint moves with the world. Use seed for variations. Hand-placed polygons and procedural dabs approximate painted textures. |
| 3 | Character artist | Model in millimeters under the scaled coat pivot. Adjust eyes, iris, lid and temple locks together. Check both sides of the head turn. The model is for bust shots. |
| 4 | Animator | Check open eyes at zero, closed lids at 1.6 s, turn at 2.1 s and moving scarf tips throughout. Evaluate from absolute time for reliable scrubbing. |
| 5 | Lighting artist | Balance warm rim and broad fill. Move haze between 0 and 0.08. Check for hot pixels around the scarf and loss of contrast on the face. |
| 6 | Cinematographer | Keep the 52 mm lens and move the camera in space. Compare the overlap of the scarf, hills and sun at 0, 2.5 and 4.96 s. Check both aspect ratios. |
| 7 | Compositor | Shutter controls tapered pollen trails from 0 to 1. Check the final two-sample blur for doubled edges. Adjust BLOOM and grain (0–0.2). Disable grain with 0. |
| 8 | Lead reviewer | Inspect the first and last frames for open geometry. Review the eyelids at speed and the caption area in portrait. Run tests before integrating. Keep the silent proof local. |

Run `python3 -m unittest discover -s tests -p test_painterly_pass.py -v`.
AC-1 and AC-4 use the visual checks and rendered PNGs above. AC-2 and AC-3
are covered by test_seek_and_bypass. Catalogue discovery is covered by test_catalogue.
