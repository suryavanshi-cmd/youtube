# Adding or changing a scene template

## HTML (canvas) template — default choice
1. Create `explainer/html/templates/<name>.js`:
```js
/* <name> — one-line purpose.  params: { ... } */
MX.template('<name>', {
  init(g, p, dur) { return { /* precomputed, seeded data */ }; },   // optional
  render(g, t, dur, p, st) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const k = g.prog(t, 0.2, 0.8, E.outBack);          // eased 0..1
    g.card(S.x, S.y, S.w, 200, { color: T.primary, alpha: k });
    g.text('मराठी मजकूर', S.cx, S.y + 100, { size: 60, alpha: k, maxWidth: S.w - 40 });
  },
});
```
2. Add `"<name>"` to `explainer/html/templates/index.json`.
3. Add `"html:<name>"` with `use` + example `params` to `explainer/templates.py`.
4. Check: `python -m explainer still explainers/<id> --scene N --t 0.5` and at `--t` near the end; then `preview`.

Rules
- **Pure function of t.** No `Date.now()`, no `Math.random()` (use `g.rng(seed)`), no state mutated across frames.
- Stay inside `g.stage` (x 90–990, y 470–1380). Don't draw headlines — OST/captions are a separate layer.
- Helpers on `g`: `prog, stagger, pulse, lerp, clamp, E.*` easing, `text, wrap, measure, card, rrect, circle,
  line, arrow, curve, check, icon(name), particles, burst, fmt (Indian digit grouping), rgba, mix, img(src)`.
- Marathi text: pass through `g.text` (Mukta font). Use `maxWidth` so long words shrink instead of overflow.
- The runtime adds enter/exit transitions, background, grain and the progress bar.

## Blender template — for 3D "wow" moments
1. Create `explainer/blender/templates/<name>.py` with `build(ctx)` and `update(ctx, t)`:
   - `build`: create objects with `lib.*` (`cube, sphere, torus, curve_line, arc_points, text3d, camera, light,
     emission, glossy`), store handles in `ctx.state`.
   - `update`: set every animated value from `t` (seconds) — transforms, `lib.set_emission`, `bevel_factor_end`,
     `hide_render`, text `data.body`. No keyframes needed; the renderer loops frames.
2. Register `"blender:<name>"` in `explainer/templates.py`.
3. Test: `python -m explainer still explainers/<id> --scene N --t 2` (half-res). Full: `render --scenes N`.

Rules
- Latin/digits only in text objects. Portrait camera (1080×1920): frame subjects vertically, lens 30–40mm.
- Keep emission moderate (1–8); bloom is added in the compositor — very high values wash out labels.
- Budget: ≤ ~1.5 s/frame at full res on the user's Mac (EEVEE). Use `--draft` while iterating.
