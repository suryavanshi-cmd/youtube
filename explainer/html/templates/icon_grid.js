/* icon_grid — 2-9 concept cards pop in, then a highlight sweeps across.
 * params: { items: [{icon:"brain", label:"शिकणे"}], cols?: 2|3, title?: "" } */
MX.template('icon_grid', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const items = (p.items || []).slice(0, 9); const n = items.length || 1;
    const cols = p.cols || (n <= 4 ? 2 : 3), rows = Math.ceil(n / cols);
    const gap = 30, cw = (S.w - gap * (cols - 1)) / cols, chh = Math.min(300, (S.h - 40 - gap * (rows - 1)) / rows);
    const y0 = S.cy - (rows * chh + gap * (rows - 1)) / 2;
    const sweepAt = dur * 0.55;
    items.forEach((it, i) => {
      const r = Math.floor(i / cols), col = i % cols;
      const rowN = Math.min(cols, n - r * cols);
      const xoff = ((cols - rowN) * (cw + gap)) / 2;
      const x = S.x + xoff + col * (cw + gap), y = y0 + r * (chh + gap);
      const k = g.stagger(t, i, n, 0.15, Math.min(1.6, dur * 0.4), 0.45, E.outBack);
      const hl = g.pulse(t, sweepAt + i * 0.18, 0.35);
      const color = it.color || (hl > 0.2 ? T.accent : T.primary);
      c.save(); c.translate(x + cw / 2, y + chh / 2); c.scale(k * (1 + hl * 0.06), k * (1 + hl * 0.06)); c.translate(-(x + cw / 2), -(y + chh / 2));
      g.card(x, y, cw, chh, { color, alpha: g.clamp(k), glow: 20 + hl * 40 });
      g.icon(it.icon || 'star', x + cw / 2, y + chh * 0.38, Math.min(120, chh * 0.42), color);
      g.text(it.label || '', x + cw / 2, y + chh * 0.78, { size: cols === 3 ? 40 : 48, weight: 700, maxWidth: cw - 30 });
      c.restore();
    });
  },
});
