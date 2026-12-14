/* bar_chart — horizontal bars grow and count up; one bar can be highlighted.
 * params: { bars: [{label:"भारत", value: 42, color?: "#hex"}], unit?: "%", highlight?: 0, max?: 100, title?: "" } */
MX.template('bar_chart', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const bars = (p.bars || []).slice(0, 7); const n = bars.length; if (!n) return;
    const max = p.max || Math.max(...bars.map((b) => b.value)) * 1.08;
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
