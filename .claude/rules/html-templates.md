---
paths:
  - "explainer/html/**"
---
# Canvas templates and runtime

- Register with `MX.template(name, { fluid?, init?(g,p,dur), render(g,t,dur,p,st) })`; add the name to
  `explainer/html/templates/index.json` and an entry to `explainer/templates.py`.
- Deterministic: draw only from `t`; randomness via `g.rng(seed)`; `st` is for precomputed data (or `st.hostTarget`).
- Lay out inside `g.stage` (`x,y,w,h,cx,cy`); set `fluid: true` when the layout adapts to the stage height
  (presenter modes shrink it to 680 px).
- Use helpers (`g.text`, `g.card`, `g.sketchRect`, `g.icon`, `g.prog`, `g.stagger`, `g.highlight` …) so templates
  work in both neon and cartoon styles. Text goes through `g.text` with `maxWidth`.
- Verify with `python -m explainer still explainers/<id> --scene N --t <early|mid|late>` and Read the PNGs.
