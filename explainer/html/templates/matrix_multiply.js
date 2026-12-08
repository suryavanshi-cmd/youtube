/* matrix_multiply — why AI loves GPUs. phase "dot": one row·column = one cell; "parallel": every cell at once;
 * "tensor": a tensor core stamps a whole 4×4 tile in one tick.
 * params: { phase: "dot"|"parallel"|"tensor", note?: "..." } */
MX.template('matrix_multiply', {
  fluid: true,
  init() {
    const A = [[1, 2, 0, 1], [3, 1, 2, 0], [0, 1, 1, 2], [2, 0, 1, 1]];
    const B = [[2, 0, 1, 1], [1, 3, 0, 2], [0, 1, 2, 1], [1, 2, 1, 0]];
    const C = A.map((r) => B[0].map((_, j) => r.reduce((s, v, k) => s + v * B[k][j], 0)));
    return { A, B, C };
  },
  render(g, t, dur, p, st) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const { A, B, C } = st; const phase = p.phase || 'dot';
    const cs = Math.min(64, (S.w - 200) / 12), gw = cs * 4;
    const y = S.y + 120, xA = S.x + 10, xB = xA + gw + 70, xC = xB + gw + 70;
    const grid = (M, x0, col, label, hiRow, hiCol, fillK) => {
      g.text(label, x0 + gw / 2, y - 60, { size: 54, family: g.HAND, weight: 800, color: col });
      g.sketchRect(x0 - 10, y - 10, gw + 20, gw + 20, 14, '#FFFFFF', g.ink, 5);
      for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
        const on = i === hiRow || j === hiCol; const fk = fillK ? fillK(i, j) : 1;
        if (on) { c.fillStyle = g.tint(col, 0.45); c.fillRect(x0 + j * cs + 2, y + i * cs + 2, cs - 4, cs - 4); }
        if (fk > 0) g.text(M[i][j], x0 + j * cs + cs / 2, y + i * cs + cs / 2 + 2, { size: cs * 0.5, family: g.MONO, weight: 600, alpha: g.clamp(fk), color: g.ink });
      }
    };
    const k0 = g.prog(t, 0, 0.5, E.outBack);
    c.save(); c.globalAlpha = k0;
    g.text('×', xB - 35, y + gw / 2, { size: 60, weight: 800 }); g.text('=', xC - 35, y + gw / 2, { size: 60, weight: 800 });
    if (phase === 'dot') {
      const per = (dur - 1.2) / 3, idx = Math.min(2, Math.floor(Math.max(0, t - 0.8) / per)), u = ((t - 0.8) % per) / per;
      const cells = [[0, 0], [1, 2], [3, 1]]; const [ri, cj] = cells[t < 0.8 ? 0 : idx];
      const done = new Set(); cells.forEach((q, n) => { if (t > 0.8 + (n + 1) * per - per * 0.2) done.add(q.join()); });
      grid(A, xA, T.primary, 'A', ri, -1); grid(B, xB, T.accent, 'B', -1, cj);
      grid(C, xC, T.good, 'C', -1, -1, (i, j) => (done.has([i, j].join()) || (i === ri && j === cj && u > 0.8) ? 1 : 0));
      g.sketchRect(xC + cj * cs, y + ri * cs, cs, cs, 6, null, '#D2322A', 5);
      const terms = A[ri].map((a, k) => `${a}×${B[k][cj]}`);
      const shown = Math.ceil(g.clamp(u * 1.25) * 4);
      g.text(terms.slice(0, shown).join(' + ') + (u > 0.8 ? ` = ${C[ri][cj]}` : ''), S.cx, y + gw + 90, { size: 44, family: g.MONO, weight: 600, maxWidth: S.w });
      g.text(p.note || 'एक पेटी = ४ गुणाकार + ३ बेरजा', S.cx, y + gw + 180, { size: 42, weight: 800, alpha: g.prog(t, 1.2, 1.6), maxWidth: S.w });
    } else if (phase === 'parallel') {
      grid(A, xA, T.primary, 'A', -1, -1); grid(B, xB, T.accent, 'B', -1, -1);
      const kp = g.prog(t, 1.0, 1.4, E.outBack);
      grid(C, xC, T.good, 'C', -1, -1, () => kp);
      if (t > 1.0) for (let i = 0; i < 16; i++) g.burst(100 + i, xC + (i % 4) * cs + cs / 2, y + Math.floor(i / 4) * cs + cs / 2, t, 1.0, { n: 6, speed: 90, life: 0.6 });
      g.text('16 / 16 एकाच वेळी!', S.cx, y + gw + 90, { size: 52, family: g.HAND, weight: 800, color: '#137A3F', alpha: kp });
      g.text(p.note || 'एआय मॉडेलमध्ये: अब्जावधी!', S.cx, y + gw + 180, { size: 44, weight: 800, alpha: g.prog(t, 1.8, 2.2), maxWidth: S.w });
    } else {
      grid(A, xA, T.primary, 'A', -1, -1); grid(B, xB, T.accent, 'B', -1, -1);
      const stamp = 1.4, ks = g.prog(t, stamp - 0.6, stamp, E.inCubic);
      grid(C, xC, T.good, 'C', -1, -1, () => (t > stamp ? 1 : 0));
      const sx = xC - 20, syy = g.lerp(y - 260, y - 20, ks);
      g.sketchRect(sx, syy, gw + 40, gw + 40, 20, t > stamp ? 'rgba(255,122,26,0.15)' : g.tint(T.accent, 0.65), g.ink, 6);
      if (t < stamp + 0.1) g.text('Tensor Core', sx + gw / 2 + 20, syy + gw / 2 + 20, { size: 34, weight: 800 });
      if (t > stamp) g.burst(9, xC + gw / 2, y + gw / 2, t, stamp, { n: 40, speed: 300 });
      g.text(p.note || 'संपूर्ण 4×4 — एका झटक्यात!', S.cx, y + gw + 110, { size: 50, family: g.HAND, weight: 800, color: '#C2560C', alpha: g.prog(t, stamp, stamp + 0.4) });
    }
    c.restore();
  },
});
