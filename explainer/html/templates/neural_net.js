/* neural_net — forward pass (blue pulses), backprop (orange), loss curve falls.
 * params: { layers?: [3,5,5,2], inputs?: ["x1",..], outputs?: ["मांजर","कुत्रा"], backprop?: true, loss?: true } */
MX.template('neural_net', {
  init(g, p) {
    const L = (p.layers || [3, 5, 5, 2]).slice(0, 6).map((v) => Math.max(1, Math.min(7, v)));
    const r = g.rng(42); const w = [];
    for (let l = 0; l < L.length - 1; l++) { w.push([]); for (let a = 0; a < L[l]; a++) { w[l].push([]); for (let b = 0; b < L[l + 1]; b++) w[l][a].push(r()); } }
    return { L, w };
  },
  render(g, t, dur, p, st) {
    const { ctx: c, stage: S, theme: T, E } = g; const { L, w } = st;
    const top = S.y + 40, bot = S.y + (p.loss === false ? S.h - 40 : S.h - 280);
    const X = (l) => S.x + 80 + (l / (L.length - 1)) * (S.w - 160);
    const Y = (l, i) => top + ((i + 1) / (L[l] + 1)) * (bot - top);
    const fwd = g.prog(t, 0.6, dur * 0.5, E.linear);
    const back = p.backprop === false ? 0 : g.prog(t, dur * 0.5, dur * 0.85, E.linear);
    // edges
    for (let l = 0; l < L.length - 1; l++) for (let a = 0; a < L[l]; a++) for (let b = 0; b < L[l + 1]; b++) {
      const k = g.prog(t, 0.1 + l * 0.12, 0.5 + l * 0.12);
      const wt = g.lerp(w[l][a][b], 1 - w[l][a][b], back * 0.7);
      g.line(X(l), Y(l, a), X(l + 1), Y(l + 1, b), g.rgba(back > 0.01 ? g.mix(T.primary, T.accent, back) : T.primary, 0.12 + wt * 0.35), 1 + wt * 4, k);
      // forward pulse
      const seg = fwd * (L.length - 1) - l;
      if (seg > 0 && seg < 1 && (a + b) % 2 === 0) { c.save(); g.glow(T.primary, 18); g.circle(g.lerp(X(l), X(l + 1), seg), g.lerp(Y(l, a), Y(l + 1, b), seg), 6, T.primary); c.restore(); }
      const bs = back * (L.length - 1) - (L.length - 2 - l);
      if (bs > 0 && bs < 1 && (a + b) % 2 === 1) { c.save(); g.glow(T.accent, 18); g.circle(g.lerp(X(l + 1), X(l), bs), g.lerp(Y(l + 1, b), Y(l, a), bs), 6, T.accent); c.restore(); }
    }
    // nodes
    L.forEach((n, l) => { for (let i = 0; i < n; i++) {
      const k = g.prog(t, l * 0.12, 0.35 + l * 0.12, E.outBack);
      const act = g.pulse(fwd * (L.length - 1), l, 0.6) + g.pulse(back * (L.length - 1), L.length - 1 - l, 0.6);
      const col = act > 0.1 && back > 0 ? T.accent : T.primary;
      c.save(); g.glow(col, 10 + act * 40); g.circle(X(l), Y(l, i), 26 * k, g.mix(T.bg, col, 0.25 + act * 0.6), col, 4); c.restore();
    } });
    (p.inputs || []).slice(0, L[0]).forEach((s, i) => g.text(s, X(0) - 50, Y(0, i), { size: 34, align: 'right', weight: 700, color: T.muted, family: g.devanagari(s) ? null : g.MONO }));
    (p.outputs || []).slice(0, L[L.length - 1]).forEach((s, i) => {
      const win = i === 0 && fwd >= 1;
      g.text(s, X(L.length - 1) + 50, Y(L.length - 1, i), { size: 40, align: 'left', weight: 800, color: win ? T.good : T.muted, glow: win ? 20 : 0, maxWidth: 220 });
    });
    // loss chart
    if (p.loss !== false) {
      const x0 = S.x + 60, y0 = S.y + S.h - 230, cw = S.w - 120, chh = 190;
      g.rrect(x0 - 20, y0 - 20, cw + 40, chh + 40, 18, g.rgba(T.bg, 0.7), g.rgba(T.muted, 0.3), 2);
      g.text('LOSS', x0, y0 + 10, { size: 26, family: g.MONO, weight: 600, align: 'left', color: T.muted });
      const kk = g.prog(t, 0.6, dur * 0.9, E.linear);
      c.save(); g.glow(T.good, 16); c.beginPath();
      for (let i = 0; i <= 60 * kk; i++) { const u = i / 60; const v = Math.exp(-4 * u) + 0.06 * Math.sin(u * 40) * (1 - u); const x = x0 + u * cw, y = y0 + chh - (1 - v) * chh * 0.1 - v * chh * 0.85; i ? c.lineTo(x, y) : c.moveTo(x, y); }
      c.strokeStyle = T.good; c.lineWidth = 5; c.stroke(); c.restore();
    }
  },
});
