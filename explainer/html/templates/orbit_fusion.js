/* orbit_fusion — items orbit a core, spiral in and fuse; core radiates.
 * params: { center: "AI", items: [{icon:"text",label:"Text"}], fuse_at?: 0.55, outputs?: ["..",".."] } */
MX.template('orbit_fusion', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const items = (p.items || []).slice(0, 8); const n = items.length || 1;
    const tf = dur * (p.fuse_at ?? 0.55);
    const inK = g.prog(t, tf - 0.9, tf, E.inCubic);
    const cy = S.cy - 30;
    // orbits
    for (let r = 1; r <= 2; r++) { c.save(); c.translate(S.cx, cy); c.scale(1, 0.62); g.circle(0, 0, 200 * r, null, g.rgba(T.primary, 0.12 * (1 - inK)), 2); c.restore(); }
    items.forEach((it, i) => {
      const a = (i / n) * Math.PI * 2 + t * 0.9;
      const R = g.lerp(340, 0, inK) * g.prog(t, 0.1 + i * 0.08, 0.6 + i * 0.08, E.outBack);
      const x = S.cx + Math.cos(a) * R, y = cy + Math.sin(a) * R * 0.62;
      const col = i % 2 ? T.accent : T.primary; const al = 1 - g.prog(t, tf - 0.15, tf, E.linear);
      if (al <= 0) return;
      g.card(x - 90, y - 90, 180, 180, { color: col, alpha: al, r: 90, glow: 24 });
      g.icon(it.icon || 'star', x, y - 16, 70, col, al);
      g.text(it.label || '', x, y + 52, { size: 32, weight: 700, alpha: al, maxWidth: 160 });
    });
    // core
    const kc = g.prog(t, tf, tf + 0.5, E.outBack);
    const core = 90 + 50 * kc + Math.sin(t * 5) * 4 * kc;
    c.save(); g.glow(T.primary, 50 + 40 * kc);
    const gr = c.createRadialGradient(S.cx, cy, 0, S.cx, cy, core);
    gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.35, T.primary); gr.addColorStop(1, g.rgba(T.accent, 0.4));
    g.circle(S.cx, cy, core, gr); c.restore();
    g.text(p.center || 'AI', S.cx, cy + 4, { size: 70 + 30 * kc, color: T.bg, weight: 800, maxWidth: core * 1.7, family: g.devanagari(p.center) ? null : "'Archivo', 'Mukta'" });
    if (t > tf) {
      const sw = g.prog(t, tf, tf + 0.8, E.outCubic); g.circle(S.cx, cy, core + sw * 520, null, g.rgba(T.text, 0.6 * (1 - sw)), 5);
      g.burst(77, S.cx, cy, t, tf, { n: 50, speed: 600 });
      // radiating rays + outputs
      const outs = (p.outputs || []).slice(0, 6);
      for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2 + t * 0.3; g.line(S.cx + Math.cos(a) * (core + 20), cy + Math.sin(a) * (core + 20), S.cx + Math.cos(a) * (core + 140), cy + Math.sin(a) * (core + 140), g.rgba(T.primary, 0.35 * kc), 3, kc); }
      outs.forEach((o, i) => {
        const a = (i / outs.length) * Math.PI * 2 - Math.PI / 2;
        const k = g.prog(t, tf + 0.4 + i * 0.12, tf + 0.8 + i * 0.12, E.outBack);
        const x = S.cx + Math.cos(a) * 330 * k, y = cy + Math.sin(a) * 300 * k;
        const pw = Math.min(680, Math.max(260, g.measure(o, 36, 700) + 50)), px = g.clamp(x, S.x + pw / 2, S.x + S.w - pw / 2);
        g.rrect(px - pw / 2, y - 40, pw, 80, 40, g.rgba(T.bg, 0.85 * k), g.rgba(T.good, k), 3);
        g.text(o, px, y + 2, { size: 36, weight: 700, alpha: k, maxWidth: pw - 30 });
      });
    }
  },
});
