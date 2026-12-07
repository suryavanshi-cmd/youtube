/* compare_split — two stacked cards with a VS badge; bullets tick in.
 * params: { left: {title:"पूर्वी", icon:"book", items:["..."], good?: false}, right: {title:"आता", icon:"robot", items:["..."], good?: true}, vs?: "VS" } */
MX.template('compare_split', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const sides = [p.left || {}, p.right || {}];
    const ch = (S.h - 90) / 2;
    sides.forEach((sd, si) => {
      const y = S.y + si * (ch + 90);
      const k = g.prog(t, 0.1 + si * 0.5, 0.6 + si * 0.5, E.outBack);
      const good = sd.good ?? si === 1; const col = sd.color || (good ? T.good : T.accent);
      c.save(); c.translate(si ? (1 - k) * 300 : (k - 1) * 300, 0);
      g.card(S.x, y, S.w, ch, { color: col, alpha: g.clamp(k) });
      g.icon(sd.icon || (good ? 'check' : 'cross'), S.x + 80, y + 75, 80, col, g.clamp(k));
      g.text(sd.title || '', S.x + 150, y + 75, { size: 58, align: 'left', weight: 800, alpha: g.clamp(k), maxWidth: S.w - 190 });
      (sd.items || []).slice(0, 4).forEach((it, i) => {
        const ki = g.prog(t, 0.6 + si * 0.5 + i * 0.25, 0.9 + si * 0.5 + i * 0.25);
        const yy = y + 160 + i * Math.min(80, (ch - 180) / Math.max(1, (sd.items || []).length));
        if (good) g.check(S.x + 70, yy, 34, col, ki); else { g.line(S.x + 56, yy - 14, S.x + 84, yy + 14, col, 6, ki); g.line(S.x + 84, yy - 14, S.x + 56, yy + 14, col, 6, ki); }
        g.text(it, S.x + 120, yy, { size: 42, weight: 600, align: 'left', alpha: ki, maxWidth: S.w - 150 });
      });
      c.restore();
    });
    const kv = g.prog(t, 0.5, 0.9, E.outElastic);
    c.save(); c.translate(S.cx, S.y + ch + 45); c.scale(kv, kv); c.rotate(Math.sin(t * 2) * 0.05);
    g.glow(T.accent, 30); g.circle(0, 0, 62, T.accent); g.noGlow();
    g.text(p.vs || 'VS', 0, 4, { size: 50, color: T.bg, family: "'Archivo', 'Mukta'" }); c.restore();
  },
});
