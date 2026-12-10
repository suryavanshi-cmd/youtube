/* hook_burst — scroll-stopping opener: charge-up ring, spark burst, big slam text.
 * params: { big: "0 1", sub?: "short line", icons?: ["robot","brain"], color?: "#hex" } */
MX.template('hook_burst', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const sc = Math.min(1, S.h / 860);
    const col = p.color || T.primary;
    const cx = S.cx, cy = S.cy - 36 * sc;
    // charge ring
    const ch = g.prog(t, 0, 0.7, E.inOutCubic);
    c.save(); g.glow(col, 40);
    c.beginPath(); c.arc(cx, cy, 250 * sc, -Math.PI / 2, -Math.PI / 2 + ch * Math.PI * 2);
    c.strokeStyle = g.rgba(col, 0.9); c.lineWidth = Math.max(6, 10 * sc); c.lineCap = 'round'; c.stroke(); c.restore();
    for (let i = 0; i < 3; i++) {
      const r = (250 + i * 60 + ((t * 120 + i * 40) % 60)) * sc;
      g.circle(cx, cy, r, null, g.rgba(col, 0.18 - i * 0.05), 2);
    }
    // shockwave + sparks
    const sw = g.prog(t, 0.7, 1.4, E.outCubic);
    if (t > 0.7 && sw < 1) g.circle(cx, cy, (120 + sw * 520) * sc, null, g.rgba(T.text, 0.5 * (1 - sw)), 6);
    g.burst(11, cx, cy, t, 0.7, { n: 70, speed: 700 * sc, life: 1.2 });
    // big slam text
    const k = g.prog(t, 0.68, 1.15, E.outBack);
    const shake = t > 0.7 && t < 0.95 ? Math.sin(t * 90) * 10 * (0.95 - t) * 4 : 0;
    c.save(); c.translate(cx + shake, cy); c.scale(0.2 + 0.8 * k, 0.2 + 0.8 * k);
    const size = Math.round((p.big && String(p.big).length > 6 ? 150 : 260) * sc);
    g.text(p.big ?? '?', 0, 0, { size, weight: 800, glow: 50, glowColor: col, alpha: g.prog(t, 0.68, 0.8), maxWidth: S.w - 40, family: g.devanagari(p.big) ? null : "'Archivo', 'Mukta'" });
    c.restore();
    // breathing glow after slam
    if (t > 1.2) g.circle(cx, cy, (300 + Math.sin(t * 4) * 8) * sc, null, g.rgba(col, 0.25), 3);
    // sub line
    if (p.sub) g.text(p.sub, cx, cy + 325 * sc, { size: Math.round(58 * sc), weight: 700, color: T.accent, alpha: g.prog(t, 1.1, 1.5), maxWidth: S.w - 40, glow: 18, glowColor: T.accent });
    // orbiting icons
    (p.icons || []).forEach((name, i, arr) => {
      const a = (i / arr.length) * Math.PI * 2 + t * 0.8;
      const r = 390 * sc * g.prog(t, 1.0 + i * 0.08, 1.6 + i * 0.08, E.outBack);
      g.icon(name, cx + Math.cos(a) * r, cy + Math.sin(a) * r * 0.62, Math.round(84 * sc), i % 2 ? T.accent : col, g.prog(t, 1.0 + i * 0.08, 1.3 + i * 0.08));
    });
    g.particles(3, 40, t, { color: col, alpha: 0.3 });
  },
});
