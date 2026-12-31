---
name: raea-engine
description: Render Anything Engine (https://github.com/shinyobjectz/raea) — GPU-accelerated React/TypeScript video, motion graphics, Bevy 0.20 / Three.js (<R3F>, <Three>) 3D, local foley/audio (raea make sao, tokensynth), automated visual/loudness QA (raea check), and CapCut/Blender/Godot export. Always available alongside the existing explainer/ pipeline without replacing it.
---

# raea — Render Anything Engine (Additive Skill)

Source: `https://github.com/shinyobjectz/raea` (FSL-1.1-ALv2, becomes Apache-2.0 two years after release; free engine, no account required).
This skill is **strictly additive**: never delete or replace existing `explainer/`, `archive-style`, or `make-video` workflows. Use `raea` when you want GPU-native 60fps React/TSX motion graphics, Bevy/Three.js 3D, Gaussian splats, local AI foley, or CapCut/Blender round-tripping.

## 1. Install & Agent Setup (Apple Silicon / Linux / Windows)
```sh
curl -fsSL https://raea.io/install | sh
```
- Installs `raea` under `~/.raea`, links into `~/.local/bin`, and installs upstream raea skills into `~/.claude/skills`.
- Install into other agents: `raea skills install --agent NAME` (or Claude Code plugin: `/plugin install raea --marketplace shinyobjectz/raea`).
- Offline/privacy guard: `RAEA_OFFLINE=1` blocks all network calls. Never run `raea gen` on paid providers without owner approval.

## 2. Core Composition Pattern (React + TypeScript on GPU)
```tsx
import { AbsoluteFill, Composition, interpolate, registerRoot, useCurrentFrame } from "raea";

function Scene() {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#FFD400", color: "#141416", fontSize: 96, opacity: interpolate(f, [0, 15], [0, 1]) }}>
      Marathi + English 60fps GPU Scene
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="short" component={Scene} width={1080} height={1920} fps={60} durationInFrames={3600} />
));
```
On Apple Silicon (Mac mini), 90 frames render in ~1 second via hardware GPU compositing + VideoToolbox encoding.

## 3. Essential CLI Verbs
| Verb | Purpose |
|---|---|
| `raea init` | Scaffold a new raea project |
| `raea render edit.tsx -o out.mp4` | GPU-render composition to MP4 |
| `raea render edit.tsx -o frame.png --frame 45` | Render a single frame for visual agent QA |
| `raea check out.mp4` | Automated QA floor: catches clipped text, low contrast, unsafe areas, freezes, and loudness issues (P0–P3 findings) |
| `raea cut` | Cut footage by spoken transcript |
| `raea play edit.tsx` | Play composition/3D/game live interactively |
| `raea guide [topic]` | Print craft guides (`pitch`, `explain`, `story`, `play`, `tool`, `motion`, `music`, `layout`, `critique`) |
| `raea context PROJECT` | Print project taste, `.brief`, `.board` storyboard, look, and mode guides before editing |
| `raea make sao` / `raea make tokensynth` | Local audio models for cinema foley SFX and instrument notes |
| `raea export capcut` | Export composition timeline directly to a CapCut draft |
| `raea blender open` / `raea blender back` | Open composition 3D in Blender and bring edits back to TSX lines |
| `raea godot export` / `raea godot back` | Export 3D to Godot and sync edits back |

## 4. 3D, Three.js & Sound Capabilities
- **3D Engine:** Built on **Bevy 0.20** — supports cameras, PBR materials, lights, glTF models, Gaussian splats, and compiled Bevy plugins.
- **Three.js native support:** Drop React Three Fiber scenes inside `<R3F>` or vanilla Three.js scripts inside `<Three program>`.
- **Brief & Storyboard Workflow:** Uses `brief.brief` (with `audience:`, `believe:`, `mode:`, `voice:`, `## Look`, `## Deliver`, `## Tasks`, `#gate`) and `name.board` scene tables. Every critique (`raea check`) ranks issues P0–P3; P0/P1 block `#gate` until fixed.

## 5. Complementary Free Open-Source GitHub Video Skills & Repos
When researching or extending capabilities beyond `raea` and `explainer/`:
- **60fps React/WebGL Video:** `remotion-dev/remotion` + `npx skills add remotion-dev/skills`, `mrdoob/three.js`, `motion-canvas/motion-canvas`, `theatre-js/theatre`, `ManimCommunity/manim`.
- **Blender 3D Agent Skills:** `EL4CTEO/blender-skills`, `RobLe3/cc-blender-skill`, plus the official Antigravity **Blender** Lab MCP plugin.
- **Open-Source Cinema Foley & Voice:** `hkchengrex/MMAudio` (synchronized video-to-audio foley), `facebookresearch/audiocraft`, `ai4bharat/indic-parler-tts` (Marathi neural TTS), `m-bain/whisperX`.
- **Open-Source AI B-Roll:** `comfyanonymous/ComfyUI` + `Wan2.1`/`Wan2.2` + `LTX-Video`, or Antigravity **Kling AI** plugin.
