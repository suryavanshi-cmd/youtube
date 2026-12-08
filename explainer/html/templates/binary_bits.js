/* binary_bits — a square wave becomes bits, bits lock into a byte.
 * params: { bits: "01001101", label?: "8 Bits = 1 Byte", value?: "77" } */
MX.template('binary_bits', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const bits = String(p.bits || '01001101').replace(/[^01]/g, '').slice(0, 12).split('');
    const n = bits.length, cw = Math.min(100, 820 / n), x0 = S.cx - (n * cw) / 2;
    // square wave
    const wy = S.y + 120, amp = 70, kw = g.prog(t, 0.1, 1.4, E.inOutSine);
    c.save(); g.glow(T.primary, 20); c.beginPath();
    for (let i = 0; i < n; i++) {
      const xa = x0 + i * cw, xb = xa + cw, y = bits[i] === '1' ? wy - amp : wy + amp;
      if (i === 0) c.moveTo(xa, y); else c.lineTo(xa, y);
      c.lineTo(xb, y);
    }
    c.strokeStyle = T.primary; c.lineWidth = 6; c.setLineDash([2000]); c.lineDashOffset = 2000 * (1 - kw); c.stroke(); c.restore();
    g.text('VOLTAGE', x0 - 10, wy - amp - 50, { size: 26, family: g.MONO, weight: 600, color: T.muted, align: 'left', alpha: g.prog(t, 0.1, 0.5) });
    // bits cells
    for (let i = 0; i < n; i++) {
      const k = g.stagger(t, i, n, 0.9, 2.0, 0.35, E.outBack);
      const x = x0 + i * cw + cw / 2, y = S.y + 400;
      const on = bits[i] === '1';
      const flick = t < 0.9 + i * 0.12 + 0.3 ? Math.floor(t * 20 + i) % 2 : on;
      g.card(x - cw * 0.42, y - 70, cw * 0.84, 140, { color: on ? T.accent : T.primary, alpha: k, r: 16, glow: on ? 30 : 12 });
      g.text(flick ? '1' : '0', x, y + 4, { size: 86, family: g.MONO, weight: 600, color: on ? T.accent : T.primary, alpha: k });
      g.line(x, wy + amp + 20, x, y - 80, g.rgba(T.muted, 0.4), 2, g.prog(t, 0.8 + i * 0.1, 1.2 + i * 0.1));
    }
    // byte bracket
    const kb = g.prog(t, 2.2, 2.8, E.outCubic);
    if (kb > 0) {
      const y = S.y + 520, xa = x0 + 6, xb = x0 + n * cw - 6;
      c.save(); g.glow(T.good, 20);
      g.line(xa, y, xa, y + 30, T.good, 6, kb); g.line(xb, y, xb, y + 30, T.good, 6, kb);
      g.line(S.cx - (S.cx - xa) * kb, y + 30, S.cx + (xb - S.cx) * kb, y + 30, T.good, 6);
      c.restore();
      g.card(S.cx - 260, y + 80, 520, 150, { color: T.good, alpha: kb });
      g.text(p.label || `${n} Bits = 1 Byte`, S.cx, y + 155, { size: 56, color: T.text, alpha: kb, maxWidth: 480, family: g.devanagari(p.label) ? null : "'Archivo', 'Mukta'" });
      if (p.value) g.text('= ' + p.value, S.cx, y + 300, { size: 64, family: g.MONO, weight: 600, color: T.good, alpha: g.prog(t, 2.8, 3.2) });
    }
  },
});
