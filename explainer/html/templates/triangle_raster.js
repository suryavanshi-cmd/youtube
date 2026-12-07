/* triangle_raster — the graphics pipeline in one picture: vertices -> triangle -> pixels -> shaded.
 * params: { steps?: ["Vertices","Raster","Shade"] } */
MX.template('triangle_raster', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const n = 22, size = Math.min((S.w - 60) / n, (S.h - 200) / n), x0 = S.cx - (n * size) / 2, y0 = S.y + 20;
    const V = [[x0 + size * 3, y0 + size * 19], [x0 + size * 11, y0 + size * 2], [x0 + size * 20, y0 + size * 16]];
    const cols = ['#F0433A', '#1FAA59', '#2F6BFF'];
    const kg = g.prog(t, 1.4, 1.8);
    // pixel grid
    c.save(); c.globalAlpha = kg * 0.5; c.strokeStyle = g.rgba(g.ink, 0.25); c.lineWidth = 1;
    for (let i = 0; i <= n; i++) { c.beginPath(); c.moveTo(x0 + i * size, y0); c.lineTo(x0 + i * size, y0 + n * size); c.stroke(); c.beginPath(); c.moveTo(x0, y0 + i * size); c.lineTo(x0 + n * size, y0 + i * size); c.stroke(); }
    c.restore();
    // barycentric fill
    const area = (a, b, q) => (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]);
    const A = area(V[0], V[1], V[2]);
    const kr = g.prog(t, 1.9, 2.6, E.linear), ks = g.prog(t, 2.8, 3.6, E.inOutCubic);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const q = [x0 + (i + 0.5) * size, y0 + (j + 0.5) * size];
      const w0 = area(V[1], V[2], q) / A, w1 = area(V[2], V[0], q) / A, w2 = area(V[0], V[1], q) / A;
      if (w0 < 0 || w1 < 0 || w2 < 0) continue;
      if ((j + 1) / n > kr * 1.05) continue; // rows light up top-down, all pixels of a row at once
      const flat = g.tint(T.primary, 0.45);
      const rgb = [0, 1, 2].map((ch) => Math.round([w0, w1, w2].reduce((a, w, vi) => a + w * parseInt(cols[vi].slice(1 + ch * 2, 3 + ch * 2), 16), 0)));
      const shaded = '#' + rgb.map((v) => v.toString(16).padStart(2, '0')).join('');
      c.fillStyle = g.mix(flat, shaded, ks); c.fillRect(q[0] - size / 2 + 1, q[1] - size / 2 + 1, size - 2, size - 2);
    }
    // edges + vertices
    const ke = g.prog(t, 0.6, 1.3, E.inOutCubic);
    for (let i = 0; i < 3; i++) { const a = V[i], b = V[(i + 1) % 3]; g.line(a[0], a[1], b[0], b[1], g.ink, 6, g.clamp(ke * 3 - i)); }
    V.forEach((v, i) => { const k = g.prog(t, 0.1 + i * 0.15, 0.4 + i * 0.15, E.outBack); g.sketchCircle(v[0], v[1], 18 * k, cols[i], g.ink, 4); g.text('ABC'[i], v[0] + (i === 0 ? -40 : 40), v[1] - 10, { size: 40, family: g.HAND, weight: 800, alpha: k }); });
    // step labels
    const steps = p.steps || ['Vertices', 'Raster', 'Shade'];
    const sy = y0 + n * size + 70; const active = t < 1.4 ? 0 : t < 2.7 ? 1 : 2;
    steps.forEach((st, i) => {
      const x = S.x + 60 + i * ((S.w - 120) / 2), on = i <= active;
      g.rrect(x - 130, sy - 38, 260, 76, 38, on ? g.tint([T.primary, T.accent, T.good][i], 0.35) : '#FFFFFF', g.ink, 4);
      g.text(`${i + 1}. ${st}`, x, sy, { size: 36, weight: 800, alpha: on ? 1 : 0.4, maxWidth: 240 });
      if (i < 2) g.arrow(x + 140, sy, x + (S.w - 120) / 2 - 140, sy, g.ink, 4, on ? 1 : 0.2, 14);
    });
  },
});
