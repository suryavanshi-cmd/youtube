---
name: code-animation
description: Add code walkthroughs and precise process animations (Manim) to a Marathi explainer — real code that runs line by line with variables and output, KV cache, batching timelines, memory grids, any step-by-step algorithm. Use for every technical episode (शून्य ते AI and similar) where a process, formula or piece of code must be shown, or when asked to "integrate code / animation software".
---

# Code + process animation (Manim engine)

Scenes with `"engine": "manim"` are rendered by Manim Community in its own venv, as a subprocess (like Blender).
Pango shapes Devanagari correctly, so Marathi labels may go in Manim params (unlike Blender).
Decision: `docs/decisions/0009-manim-engine.md`. Algorithm notes: `docs/ALGORITHMS.md` §17.

## Setup (once per machine)
```
brew install pkgconf cairo pango          # macOS; Linux: apt install libcairo2-dev libpango1.0-dev pkg-config
python3 -m venv .venv-manim && .venv-manim/bin/pip install "manim>=0.19"
python -m explainer doctor                # shows "manim: <python>"
```
The engine looks for `$MX_MANIM_PYTHON`, then `.venv-manim/` in the repo or any parent folder (worktrees work).

## Every technical episode: the recipe
1. After the script, list each *process* the VO explains (a formula, a loop, a memory layout, a schedule).
2. Give each one a Manim scene; keep canvas (`html`) scenes for hook, analogies, lists, recap and outro.
   Aim for 4–6 Manim scenes in a 15-scene episode.
3. Prefer **`code_trace`** when the idea is arithmetic: put the real 3–6 line Python on screen, step it with
   the VO (`{"word": "..."}` time specs), show variables and the printed result. Numbers on screen must equal
   the numbers spoken (the fact-checker checks code, vars and output too).
4. Use a process template when the idea is a mechanism (below). Write a new one if nothing fits.
5. Set `"params": {"host": {"mode": "off"}}`-style host off for Manim scenes (the series helper `M()` in
   `factory/series/zero_to_ai_12.py` does it) so captions sit at the bottom and the visual gets the full stage.
6. Check with `still` at the end frame and mid-way (`--t 30` clamps to the last frame), Read the PNGs.

## Templates (`python -m explainer templates --engine manim`)
| template | shows | key params |
|---|---|---|
| `code_trace` | code card + highlighted line + variables + output console | `title`, `code[]`, `steps[{line, at, vars, out}]` |
| `kv_cache` | without vs with KV cache, work counter, running sum | `tokens[]`, `labels{}` |
| `paged_kv` | GPU memory grid: reserve-max vs paged blocks + block table | `mode` reserve/paged/both, `requests[]`, `block` |
| `batching` | static vs continuous batching Gantt with idle slots | `lens[]`, `slots`, `done_label` |

Time specs everywhere: `0.4` (fraction of scene), `"2.5s"`, `{"cue": "id"}`, `{"word": "GB", "n": 2}`.

## New Manim template
`explainer/manim/templates/<name>.py` with `class Template(MX)` and `build(self)` (see `lib.py`: `txt`, `card`,
`chip`, `anim(t, ...)`, `until(t)`, `at(spec)`, `box` = safe content area, theme colours). Register it in
`explainer/templates.py` as `manim:<name>`. Deterministic only: no `random`, no clock. `tests/test_manim_engine.py`
enforces the registry and the no-random rule.

## Gotchas
- Code stays Latin (Pygments); Marathi goes in titles, vars values, output and labels.
- Add highlight bars *after* the card fades in, or they render behind it.
- Clips are normalised to the exact frame count, full-range yuvj420p (`_normalize`); don't bypass it.
- `--draft` renders Manim at half size (`MX_MANIM_SCALE` overrides). Renders are cached by `scene_key`.
- The cloud daily workflow has no Manim yet; a brief with Manim scenes must be built on the Mac until it does.
