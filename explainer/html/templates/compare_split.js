/* compare_split — two stacked cards with a VS badge; bullets tick in.
 * params: { left: {title:"पूर्वी", icon:"book", items:["..."], good?: false}, right: {title:"आता", icon:"robot", items:["..."], good?: true}, vs?: "VS" } */
MX.template('compare_split', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const wide = g.wide;
    const compact = !wide && S.h < 750;
    const gap = wide ? 56 : (compact ? 60 : 90);
    const avail = compact ? S.h - 76 : S.h;
    const sides = [p.left || {}, p.right || {}];
    const cw = wide ? (S.w - gap) / 2 : S.w;
    const ch = wide ? Math.min(540, S.h - 40) : (avail - gap) / 2;
    const yBase = wide ? S.y + (S.h - ch) / 2 : S.y;
    sides.forEach((sd, si) => {
      const x = wide ? S.x + si * (cw + gap) : S.x;
      const y = wide ? yBase : S.y + si * (ch + gap);
      const k = g.prog(t, 0.1 + si * 0.5, 0.6 + si * 0.5, E.outBack);
      const good = sd.good ?? si === 1; const col = sd.color || (good ? T.good : T.accent);
      c.save(); c.translate(si ? (1 - k) * 300 : (k - 1) * 300, 0);
      g.card(x, y, cw, ch, { color: col, alpha: g.clamp(k) });
      const headY = y + (compact ? 56 : 75);
      g.icon(sd.icon || (good ? 'check' : 'cross'), x + 76, headY, compact ? 64 : 76, col, g.clamp(k));
      g.text(sd.title || '', x + 142, headY, { size: compact ? 48 : (wide ? 46 : 58), align: 'left', weight: 800, alpha: g.clamp(k), maxWidth: cw - 172 });
      const itemStart = compact ? 116 : 165;
      const itemSpan = compact ? 128 : 195;
      (sd.items || []).slice(0, 4).forEach((it, i) => {
        const ki = g.prog(t, 0.6 + si * 0.5 + i * 0.25, 0.9 + si * 0.5 + i * 0.25);
        const yy = y + itemStart + i * Math.min(compact ? 48 : 82, (ch - itemSpan) / Math.max(1, (sd.items || []).length));
        if (good) g.check(x + 68, yy, compact ? 28 : 32, col, ki); else { g.line(x + 54, yy - 13, x + 82, yy + 13, col, 6, ki); g.line(x + 82, yy - 13, x + 54, yy + 13, col, 6, ki); }
        g.text(it, x + 116, yy, { size: compact ? 35 : (wide ? 35 : 42), weight: 600, align: 'left', alpha: ki, maxWidth: cw - 146 });
      });
      c.restore();
    });
    const kv = g.prog(t, 0.5, 0.9, E.outElastic);
    c.save(); c.translate(S.cx, wide ? S.cy : S.y + ch + gap / 2); c.scale(kv, kv); c.rotate(Math.sin(t * 2) * 0.05);
    g.glow(T.accent, 30); g.circle(0, 0, compact || wide ? 52 : 62, T.accent); g.noGlow();
    g.text(p.vs || 'VS', 0, 4, { size: compact || wide ? 42 : 50, color: T.bg, family: "'Archivo', 'Mukta'" }); c.restore();
  },
});
