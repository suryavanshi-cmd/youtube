# Good Teacher — 10x 3D Animation & Cinematic Video Production Studio

One unified, studio-level folder structure consolidating **20 departments and 200+ specialized roles** into **20 on-demand agent skills** (`studio/agents/`), automatically discovered via `.agents/skills.json` and dynamically routed via `studio/orchestrator.py`.

You do **not** run 200 agents continuously. Progressive disclosure activates **only the exact departments needed** for any prompt, scene, render, audio alignment, or QC pass.

---

## 1. Visual Identity — "Good Teacher" (10x `@littlebitbetter7`)
Inspired by the high-retention educational visual essay formula of **Little Bit Better** (`@littlebitbetter7`) — counter-intuitive psychology/finance hooks, crystal-clear visual metaphors, minimalist color focus — elevated **10x** into stylized Pixar-meets-Arcane 3D NPR animation:

| Pillar | Classic 2D Whiteboard (`@littlebitbetter7`) | **Good Teacher 10x 3D Studio** |
|---|---|---|
| **Characters** | Flat 2D stick/vector silhouettes | Articulated 3D **Professor Nova** (gold spectacles, flowing scarf, blinking eyes, lip-sync visemes, pointer) + **The Learner** (porcelain ceramic avatar with ink rim outline) |
| **3D JS Engine** | None | `html:three_good_teacher` — WebGL 3D with inverted-hull ink outlines, 3-point lighting, whip-zooms, 8 metaphor stages (`hook_paradox`, `treadmill_trap`, `leverage_scale`, `compound_stairs`, `mind_vault`, `iceberg_truth`, `chalk_holo_board`, `mentor_spotlight`) |
| **3D Blender Engine** | None | `blender:gt_mentor_stage` & `blender:gt_metaphor_3d` (`bpy 5.2+` EEVEE/Cycles NPR, Fresnel rim lights, Solidify ink outlines, shallow DoF) |
| **Agent-First 3D Props** | Manual drawing | **`Bndrwe/bob`** `.pipe` DSL (`studio/assets/bob_pipes/*.pipe` → ~1ms watertight check → `.glb` / path-trace) |
| **ASR & Lip-Sync** | Manual sync | **`TelegramMessenger/TinyASR`** (~38 MiB INT4 Zipformer, 75 langs incl. `en`/`hi-mr-ur`, native word timestamps → karaoke + 3D visemes) |
| **Prompting & Ops** | Linear single-chat | **`xQcow1` / xQc-Prompting Protocol** (`studio/workflows/xqc_prompting.md`): voice-first TinyASR → meta-prompt translation → Anchor+Delta+Scope-Lock → parallel department swarm → Context-Rot Nuke |
| **Editing & Hooks** | Slow draw-in pacing | `explainer/pro_edit.py` + `studio/scripts/ffmpeg_pro_edit.sh`: 0–3s paradox hook, 3–5s pattern interrupts, word-synced SFX (`thud`/`whoosh`/`ding`/`pop`), warm-key/cool-shadow grading, 35mm grain, LUFS −14 mastering |

---

## 2. Ultimate Agentic Production Hierarchy

```text
Executive Producer / Chief Orchestrator (01)
 ├── Creative Director (01, 03, 16)
 │    ├── Story & Script (02) → Visual Dev & Art Direction (03) → Previsualization (04)
 │    └── Stylized Cinematic & NPR Specialists (16)
 ├── Technical Director (01, 17, 18)
 │    ├── 3D Modeling + BOB DSL (05) → Texturing & Materials (06) → Rigging (07)
 │    ├── Animation & Lip-Sync (08) → Cinematography & Camera (09) → Lighting (10)
 │    ├── VFX & Simulation (11) → Rendering (12) → Software & Pipeline (17)
 │    └── AI & Multi-Agent Production System + xQcow1 (18)
 └── Production Director (01, 13, 14, 15, 19, 20)
      ├── Audio, Music, Voice & TinyASR (15)
      ├── Compositing & Post-Production (13) → Video Editing, Hooks & MoGraph (14)
      ├── Independent QA & Self-Correction (19)
      └── Publishing & Distribution (20)  [private-by-default; explicit owner approval required]
```

---

## 3. Quick Commands
```bash
# Route any task to ONLY the required departments
python -m studio.orchestrator route "build a 3D leverage scale hook with TinyASR lip-sync and pro color grade"

# Translate an xQcow1 voice/text rant into an Anchor + Delta + Scope-Lock execution plan
python -m studio.orchestrator xqc "MEGACOOK make the treadmill scene hit harder with neon sparks and punchy zooms"

# Print the full 20-department / 200+ role roster
python -m studio.orchestrator roster

# Check BOB 3D & TinyASR local status
python -m explainer.bob_bridge check
python -m explainer.tinyasr_align check

# Generate & audit Good Teacher flagship episodes
python -m factory.topics.good_teacher --all
python -m explainer.pro_edit audit explainers/good-teacher-compound-trap/brief.json
```

---

## 4. Safety & Credentials
- Channel `good_teacher` is registered in `factory/channels.json` with `enabled: false` and `secret_prefix: "GOOD_TEACHER"`.
- Add YouTube/Instagram credentials later under your private secret store (never commit `.env*`, `client_secret*.json`, or `token*.json`).
- Never run `upload.py` or paid TTS/generation APIs without explicit owner approval in the active session.
