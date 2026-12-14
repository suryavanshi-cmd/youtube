/* pause_question — "थांबा!" retrieval check inside a long lesson: question, options,
 * a visible countdown for the viewer to think, then the correct option is revealed with a reason.
 * params: { label?: "थांबा! विचार करा", question: "...", options: ["A", "B", "C"], answer: 1,
 *           why?: "short reason shown after reveal", think?: 5 (seconds of countdown) } */
MX.template('pause_question', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const opts = (p.options || []).slice(0, 4);
    const ans = Number.isInteger(p.answer) ? p.answer : 0;
    const think = Math.max(2, Math.min(p.think || 5, dur * 0.6));
    const tQ = 0.9;                       // options start after the question lands
    const tCount = tQ + opts.length * 0.25 + 0.3;
    const tReveal = Math.min(tCount + think, dur - 1.2);

    // label pill
    const kl = g.prog(t, 0, 0.35, E.outBack);
    const label = p.label || 'थांबा! विचार करा';
    const lw = g.measure(label, 34, 800) + 64;
    c.save(); c.translate(S.cx, S.y + 34); c.scale(kl, kl);
    g.rrect(-lw / 2, -30, lw, 60, 30, T.accent);
    g.text(label, 0, 2, { size: 34, weight: 800, color: g.cartoon ? '#FFFFFF' : '#05070D' });
    c.restore();

    // question
    const kq = g.prog(t, 0.25, 0.8, E.outCubic);
    const qSize = g.wide ? 48 : 54;
    const qLines = g.wrap(p.question || '', S.w - 80, qSize, 800).slice(0, 3);
    const qTop = S.y + 110;
    qLines.forEach((ln, i) => g.text(ln, S.cx, qTop + i * qSize * 1.35, { size: qSize, weight: 800, alpha: kq, maxWidth: S.w - 40 }));

    // options
    const oTop = qTop + qLines.length * qSize * 1.35 + 30;
    const footer = 150;
    const cols = g.wide && opts.length >= 2 ? 2 : 1;
    const rowsN = Math.ceil(opts.length / cols);
    const gap = 18, colGap = 28;
    const colW = cols === 2 ? (S.w - colGap) / 2 : S.w;
    const oh = Math.max(g.wide ? 70 : 84, Math.min(110, (S.y + S.h - footer - oTop - gap * (rowsN - 1)) / Math.max(1, rowsN)));
    const optsBottom = oTop + rowsN * (oh + gap) - gap;
    const kr = t >= tReveal ? g.prog(t, tReveal, tReveal + 0.45, E.outCubic) : 0;   // outBack(0) is ~1e-16, not 0
    opts.forEach((o, i) => {
      const ci = i % cols, ri = Math.floor(i / cols);
      const x = S.x + ci * (colW + colGap), y = oTop + ri * (oh + gap);
      const k = g.prog(t, tQ + i * 0.25, tQ + i * 0.25 + 0.4, E.outBack);
      const right = i === ans;
      const col = kr > 0 ? (right ? T.good : g.mix(T.muted, T.bg || '#FFFFFF', 0.35)) : T.primary;
      const dim = kr > 0 && !right ? 1 - 0.55 * kr : 1;
      c.save(); c.translate(x + colW / 2, y + oh / 2); const s = k * (right ? 1 + 0.06 * kr : 1); c.scale(s, s);
      g.card(-colW / 2, -oh / 2, colW, oh, { color: col, r: 22, alpha: g.clamp(k) * dim, glow: right ? 22 * kr : 8 });
      g.circle(-colW / 2 + 52, 0, 30, g.rgba(col, 0.22), col, 3);
      g.text(String.fromCharCode(65 + i), -colW / 2 + 52, 2, { size: 32, weight: 800, color: col, alpha: dim, family: g.MONO });
      g.text(o, -colW / 2 + 100, 2, { size: g.wide ? 36 : 38, weight: 700, align: 'left', alpha: dim, maxWidth: colW - 170 });
      if (right && kr > 0) g.check(colW / 2 - 50, 0, 30 * kr, T.good);
      c.restore();
    });

    // countdown ring, then reason
    const fy = g.wide ? S.y + S.h - footer / 2 : optsBottom + 90;   // portrait: sit right under the options
    if (t >= tCount && t < tReveal) {
      const left = Math.max(0, tReveal - t);
      const frac = left / think;
      c.save();
      c.lineWidth = 12; c.strokeStyle = g.rgba(T.muted, 0.25);
      c.beginPath(); c.arc(S.cx, fy, 52, 0, Math.PI * 2); c.stroke();
      c.strokeStyle = T.accent; c.lineCap = 'round';
      c.beginPath(); c.arc(S.cx, fy, 52, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * frac); c.stroke();
      c.restore();
      g.text(String(Math.ceil(left)), S.cx, fy + 2, { size: 56, weight: 800, color: T.accent, family: g.MONO });
      g.text('Video pause करा', S.cx + 170, fy + 2, { size: 28, weight: 700, color: T.muted, align: 'left', alpha: g.prog(t, tCount, tCount + 0.4) });
    }
    if (p.why && kr > 0) {
      const kw = g.prog(t, tReveal + 0.3, tReveal + 0.8, E.outCubic);
      g.text(p.why, S.cx, fy, { size: g.wide ? 34 : 36, weight: 700, color: T.good, alpha: kw, maxWidth: S.w - 40 });
    }
  },
});
