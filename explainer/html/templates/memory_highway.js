/* memory_highway — memory bandwidth as roads: narrow road (CPU RAM) vs huge highway (GPU VRAM).
 * params: { top: {label:"CPU RAM", value:"~90 GB/s", lanes:2}, bottom: {label:"GPU HBM", value:"3,350 GB/s", lanes:10} } */
MX.template('memory_highway', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const roads = [Object.assign({ label: 'CPU RAM', value: '~90 GB/s', lanes: 2, col: T.primary, speed: 160 }, p.top || {}),
                   Object.assign({ label: 'GPU HBM', value: '3,350 GB/s', lanes: 10, col: T.accent, speed: 520 }, p.bottom || {})];
    const lw = Math.min(25, (S.h - 350) / (roads[0].lanes + roads[1].lanes + 1));
    let y = S.y + 48;
    roads.forEach((r, ri) => {
      const h = r.lanes * lw + 20, k = g.prog(t, 0.2 + ri * 0.5, 0.7 + ri * 0.5, E.outCubic);
      g.text(r.label, S.x, y - 34, { size: 44, family: g.HAND, weight: 800, align: 'left', color: r.col, alpha: k });
      g.text(r.value, S.x + S.w, y - 34, { size: 44, weight: 800, align: 'right', family: g.MONO, alpha: k });
      c.save(); c.beginPath(); c.rect(S.x, y - 4, (S.w - 150) * k, h + 8); c.clip();
      g.sketchRect(S.x, y, S.w - 150, h, 10, '#4A4E5E', g.ink, 5);
      for (let l = 1; l < r.lanes; l++) { c.setLineDash([22, 18]); c.lineDashOffset = -t * r.speed; g.line(S.x + 10, y + 10 + l * lw, S.x + S.w - 160, y + 10 + l * lw, 'rgba(255,255,255,0.7)', 3); c.setLineDash([]); }
      const rr = g.rng(7 + ri); const cars = r.lanes * 4;
      for (let i = 0; i < cars; i++) {
        const lane = i % r.lanes, off = rr() * (S.w - 150), sp = r.speed * (0.8 + rr() * 0.4);
        const x = S.x + ((off + t * sp) % (S.w - 100)) - 50, cy = y + 10 + lane * lw + lw * 0.15;
        g.rrect(x, cy, lw * 1.9, lw * 0.7, 6, [T.primary, T.accent, T.good, '#FFC83D'][(i + ri) % 4], g.ink, 2);
      }
      c.restore();
      // factory (cores) at end
      const fx = S.x + S.w - 130, fk = g.prog(t, 0.6 + ri * 0.5, 1.0 + ri * 0.5, E.outBack);
      c.save(); c.translate(fx + 65, y + h / 2); c.scale(fk, fk);
      g.sketchRect(-60, -Math.max(50, h / 2), 120, Math.max(100, h), 14, g.tint(r.col, 0.3), g.ink, 5);
      g.icon('chip', 0, 0, 70, g.ink); c.restore();
      y += h + (g.wide ? 72 : 95);
    });
    const noteY = Math.min(y - (g.wide ? 12 : 24), S.y + S.h - (g.wide ? 36 : 115));
    const k2 = g.prog(t, dur * 0.55, dur * 0.55 + 0.4, E.outBack);
    if (k2 > 0) { const txt = p.note || '≈ ३७ पट रुंद रस्ता!'; const w = g.measure(txt, 48, 800) + 40; g.highlight(S.cx - w / 2, noteY - 30, w, 60, k2); g.text(txt, S.cx, noteY, { size: 48, weight: 800, alpha: k2 }); }
  },
});
