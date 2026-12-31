/* bar_chart — horizontal bars grow and count up; one bar can be highlighted.
 * params: { bars: [{label:"भारत", value: 42, color?: "#hex"}], unit?: "%", highlight?: 0, max?: 100, title?: "" } */
MX.template('bar_chart', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const bars = (p.bars || []).slice(0, 7); const n = bars.length; if (!n) return;
    const max = p.max || Math.max(...bars.map((b) => b.value)) * 1.08;
    if (p.big) return bigBars(g, t, dur, p, bars, max);
    const rowH = Math.min(150, (S.h - 60) / n), y0 = S.cy - (n * rowH) / 2 + (p.title ? 40 : 0);
    if (p.title) g.text(p.title, S.cx, y0 - 70, { size: 48, weight: 700, color: T.muted, alpha: g.prog(t, 0, 0.4), maxWidth: 880 });
    const lx = S.x, bx = S.x, bwMax = S.w - 170;
    bars.forEach((b, i) => {
      const y = y0 + i * rowH;
      const k = g.stagger(t, i, n, 0.2, Math.min(2.0, dur * 0.55), 0.8, E.outQuart);
      const hl = p.highlight === i;
      const col = b.color || (hl ? T.accent : T.primary);
      g.text(b.label, lx, y + rowH * 0.22, { size: 40, weight: 700, align: 'left', alpha: g.prog(t, 0.1 + i * 0.1, 0.4 + i * 0.1), maxWidth: 700 });
      const w = (b.value / max) * bwMax * k;
      g.rrect(bx, y + rowH * 0.42, bwMax, rowH * 0.34, 12, g.rgba(T.muted, 0.12));
      c.save(); g.glow(col, hl ? 40 : 16);
      const gr = c.createLinearGradient(bx, 0, bx + bwMax, 0); gr.addColorStop(0, g.mix(col, T.bg, 0.35)); gr.addColorStop(1, col);
      g.rrect(bx, y + rowH * 0.42, Math.max(14, w), rowH * 0.34, 12, gr); c.restore();
      g.text(g.fmt(b.value * k, p.decimals != null ? p.decimals : (b.value % 1 ? 1 : 0)) + (p.unit || ''), bx + w + 18, y + rowH * 0.59, { size: 44, family: g.MONO, weight: 600, align: 'left', color: hl ? T.accent : T.text, alpha: g.clamp(k * 3) });
      if (hl && k >= 1) g.circle(bx + w, y + rowH * 0.59, 18 + Math.sin(t * 6) * 4, null, g.rgba(T.accent, 0.8), 3);
    });
  },
});

/* opt-in "big": params.big = true -> fat bars filling the stage, value printed inside the bar, params.prefix e.g. "₹" */
function bigBars(g, t, dur, p, bars, max) {
  const { ctx: c, stage: S, theme: T, E } = g;
  const n = bars.length, rowH = Math.min(420, (S.h - 80) / n), y0 = S.y + (S.h - n * rowH) / 2 + (p.title ? 30 : 0);
  if (p.title) g.text(p.title, S.cx, S.y + 30, { size: 64, weight: 800, color: T.accent, alpha: g.prog(t, 0, 0.4), maxWidth: S.w });
  const bwMax = S.w, bh = rowH * 0.52;
  bars.forEach((b, i) => {
    const y = y0 + i * rowH;
    const k = g.stagger(t, i, n, 0.2, Math.min(2.0, dur * 0.55), 0.8, E.outQuart);
    const hl = p.highlight === i;
    const col = b.color || (hl ? (T.good || T.accent) : T.primary);
    g.text(b.label, S.x, y + rowH * 0.14, { size: 70, weight: 800, align: 'left', alpha: g.prog(t, 0.1 + i * 0.1, 0.4 + i * 0.1), maxWidth: S.w });
    const w = Math.max(40, (b.value / max) * bwMax * k), by = y + rowH * 0.3;
    g.rrect(S.x, by, bwMax, bh, 28, g.rgba(T.muted, 0.14));
    g.rrect(S.x, by, w, bh, 28, col, g.ink || T.text, 5);
    g.text((p.prefix || '') + g.fmt(b.value * k, 0, true) + (p.unit || ''), S.x + 34, by + bh / 2 + 4, { size: 108, weight: 800, align: 'left', color: '#FFFFFF', family: "'Archivo', 'Mukta'", alpha: g.clamp(k * 3), maxWidth: w - 50 });
    if (hl && k >= 1) g.circle(S.x + w, by + bh / 2, 26 + Math.sin(t * 6) * 5, null, g.rgba(col, 0.9), 5);
  });
}
