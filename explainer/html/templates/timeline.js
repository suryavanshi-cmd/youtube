/* timeline — vertical line draws down; years and events reveal; auto-scrolls if long.
 * params: { events: [{year:"1947", label:"स्वातंत्र्य", icon?: "flag"}] } */
MX.template('timeline', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const ev = (p.events || []).slice(0, 10); const n = ev.length; if (!n) return;
    const gap = 190, totalH = (n - 1) * gap;
    const reveal = (i) => 0.3 + i * Math.max(0.35, (dur - 1.2) / n);
    const lineK = g.prog(t, 0.2, reveal(n - 1) + 0.3, E.linear);
    const scroll = Math.max(0, totalH - (S.h - 120)) * g.prog(t, reveal(1), reveal(n - 1) + 0.4, E.inOutSine);
    const x = S.x + 200, y0 = S.y + 60 - scroll + Math.max(0, (S.h - 120 - totalH) / 2);
    c.save(); c.beginPath(); c.rect(0, S.y - 40, 1080, S.h + 80); c.clip();
    g.line(x, y0, x, y0 + totalH, g.rgba(T.muted, 0.3), 6);
    c.save(); g.glow(T.primary, 20); g.line(x, y0, x, y0 + totalH, T.primary, 6, lineK); c.restore();
    ev.forEach((e, i) => {
      const y = y0 + i * gap, k = g.prog(t, reveal(i), reveal(i) + 0.45, E.outBack);
      const now = g.pulse(t, reveal(i) + 0.2, 0.4);
      c.save(); g.glow(T.accent, 20 + now * 40); g.circle(x, y, 18 * k + now * 6, T.accent); c.restore();
      g.text(e.year, x - 40, y, { size: 52, family: g.MONO, weight: 600, align: 'right', color: T.accent, alpha: k });
      if (e.icon) g.icon(e.icon, x + 80, y, 64, T.primary, k);
      g.text(e.label, x + (e.icon ? 135 : 50), y, { size: 48, weight: 700, align: 'left', alpha: k, maxWidth: S.x + S.w - x - (e.icon ? 135 : 50) });
    });
    c.restore();
  },
});
