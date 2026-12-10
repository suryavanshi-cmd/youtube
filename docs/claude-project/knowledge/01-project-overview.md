# 01 Project overview (as of 2026-12-10)

Owner: Gaurav Suryavanshi, Pune. Channel focus: **Marathi Sense** (`marathi_sense` in `factory/channels.json`;
other channels listed there are disabled drafts: ai_tomorrow, epic_bharat, cricket_decode, cinema_lens, money_simplified,
curious_universe, tiny_tales_studio, taste_of_bharat, developer_mind).

Repo: `suryavanshi-cmd/youtube` → local `~/youtube-automation` (Mac, Apple silicon, miniconda Python 3.13 + `.venv`).

## Main parts
| Path | What |
|---|---|
| `explainer/` | video pipeline (brief → voice → scenes → captions → music → mp4) |
| `explainer/html/templates/*.js` | 2D canvas scene templates (cartoon + neon), registered in `templates/index.json` + `explainer/templates.py` |
| `explainer/blender/` | Blender 3D scene templates |
| `explainers/<id>/brief.json` | one video each (+ `factcheck.md`, `research.md`) |
| `factory/` | channels, strategies, topic generators, `factory/series/zero_to_ai.py` |
| `dashboard/` | always-on Studio server (library, drafts, approvals, analytics, costs) |
| `upload.py` | older CLI uploader (private by default) |
| `.claude/` | Claude Code agents, skills, hooks, rules |
| `specs/`, `docs/decisions/` | requirements (AC-n) and ADRs |
| `codex/`, `antigravity/` | handoff docs for other coding agents |

## Videos made so far
- `zero-to-ai` (60 s, neon), `gpu-deep-dive` (cartoon, corner host), `fastest-cpu-gpu-2026` (cartoon, half host)
- 6-part series **शून्य ते AI** `zero-to-ai-01…06` (see 03-series)
- Gaurav's own additions on his Mac: LLM inference (9:16 + 16:9), archive style, transformer/vector-db, audit/analytics/staging modules.
