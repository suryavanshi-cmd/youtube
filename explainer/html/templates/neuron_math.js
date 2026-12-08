/* neuron_math — one artificial neuron: inputs × weights → sum → squash (0..1) → answer.
 * params: { inputs: [{label:"ढग", x:0.9, w:2.0}, ...], bias?: -1.2, question?: "पाऊस पडेल?", yes?: "हो", no?: "नाही" } */
MX.template('neuron_math', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const ins = (p.inputs || [{ label: 'ढग', x: 0.9, w: 2.0 }, { label: 'वारा', x: 0.6, w: 1.0 }, { label: 'ऊन', x: 0.2, w: -1.5 }]).slice(0, 4);
    const bias = p.bias ?? -1.0;
    const nx = S.x + S.w * 0.58, ny = S.y + 250, R = 90;
    const z = ins.reduce((a, q) => a + q.x * q.w, 0) + bias, out = 1 / (1 + Math.exp(-z));
    ins.forEach((q, i) => {
      const y = S.y + 90 + i * ((S.h - 330) / Math.max(1, ins.length - 1) || 0), x = S.x + 70;
      const k = g.prog(t, 0.1 + i * 0.15, 0.5 + i * 0.15, E.outBack);
      c.save(); c.globalAlpha *= g.clamp(k);
      g.sketchRect(x - 50, y - 40, 190, 80, 20, g.tint(T.primary, 0.25), g.ink, 4);
      g.text(q.label, x + 45, y - 2, { size: 34, weight: 800, maxWidth: 170 });
      g.text(q.x.toFixed(1), x + 45, y + 58, { size: 30, weight: 700, family: g.MONO, color: g.rgba(g.ink, 0.6) });
      const kw = g.prog(t, 0.8 + i * 0.2, 1.3 + i * 0.2);
      const col = q.w >= 0 ? T.good : '#EF4444';
      g.line(x + 140, y, nx - R, ny, col, 3 + Math.abs(q.w) * 4, kw);
      if (kw > 0.6) { const mx = g.lerp(x + 140, nx - R, 0.5), my = g.lerp(y, ny, 0.5); g.rrect(mx - 60, my - 26, 120, 52, 26, '#FFFFFF', g.ink, 3); g.text(`× ${q.w}`, mx, my, { size: 32, weight: 800, family: g.MONO, color: col }); }
      c.restore();
    });
    const ks = g.prog(t, 1.8, 2.3, E.outBack);
    c.save(); c.translate(nx, ny); c.scale(ks, ks);
    g.sketchCircle(0, 0, R, g.tint('#FFC83D', 0.6), g.ink, 6);
    g.text('Σ', 0, -18, { size: 70, weight: 800, family: "'Archivo','Baloo 2'" });
    g.text(z.toFixed(2), 0, 42, { size: 32, weight: 800, family: g.MONO, alpha: g.prog(t, 2.3, 2.7) });
    c.restore();
    g.text(`${p.bias_label || 'बायस'} ${bias}`, nx, ny - R - 30, { size: 30, weight: 700, family: g.MONO, color: g.rgba(g.ink, 0.6), alpha: ks });
    // squash curve
    const cx0 = nx - 140, cy0 = ny + 330, cwid = 280, chh = 150, kc = g.prog(t, 2.7, 3.3);
    if (kc > 0) {
      c.save(); c.globalAlpha *= kc;
      g.sketchRect(cx0 - 20, cy0 - chh - 20, cwid + 40, chh + 40, 16, '#FFFFFF', g.ink, 4);
      c.beginPath(); for (let i = 0; i <= 40; i++) { const zz = -6 + 12 * i / 40, sx = cx0 + cwid * i / 40, sy = cy0 - chh / (1 + Math.exp(-zz)); i ? c.lineTo(sx, sy) : c.moveTo(sx, sy); }
      c.strokeStyle = T.primary; c.lineWidth = 6; c.stroke();
      const dz = Math.max(-6, Math.min(6, z)); g.circle(cx0 + cwid * (dz + 6) / 12, cy0 - chh * out, 14, '#EF4444', g.ink, 3);
      g.line(nx, ny + R, nx, cy0 - chh - 20, g.ink, 5, 1);
      c.restore();
    }
    // answer
    const ka = g.prog(t, 3.4, 3.9, E.outBack);
    if (ka > 0) {
      const txt = `${p.question || 'पाऊस पडेल?'}  ${Math.round(out * 100)}% → ${out >= 0.5 ? (p.yes || 'हो') : (p.no || 'नाही')}`;
      const fs = Math.min(46, 46 * (S.w - 60) / g.measure(txt, 46, 800)); const w = g.measure(txt, fs, 800) + 40; g.highlight(S.cx - w / 2, S.y + S.h - 78, w, 68, ka);
      g.text(txt, S.cx, S.y + S.h - 44, { size: fs, weight: 800, alpha: ka });
    }
  },
});
