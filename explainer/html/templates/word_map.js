/* word_map — words as points on a "meaning map": similar words sit close; an arrow shows a relation.
 * params: { words: [{w:"राजा", x:0.2, y:0.3, g:0}], groups?: ["माणसं","फळं"], arrows?: [["पुरुष","राजा"],["स्त्री","राणी"]] } */
MX.template('word_map', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const words = p.words || [];
    const cols = [T.primary, T.accent, T.good, '#8B5CF6'];
    const X = (x) => S.x + 60 + x * (S.w - 120), Y = (y) => S.y + 70 + y * (S.h - 170);
    const ka = g.prog(t, 0, 0.4);
    g.sketchRect(S.x + 10, S.y + 20, S.w - 20, S.h - 60, 24, '#FAFAFA', g.ink, 4);
    c.save(); c.globalAlpha *= ka * 0.5; c.strokeStyle = g.rgba(g.ink, 0.15); c.lineWidth = 1;
    for (let i = 1; i < 6; i++) { c.beginPath(); c.moveTo(S.x + 10 + i * (S.w - 20) / 6, S.y + 20); c.lineTo(S.x + 10 + i * (S.w - 20) / 6, S.y + S.h - 40); c.stroke(); c.beginPath(); c.moveTo(S.x + 10, S.y + 20 + i * (S.h - 60) / 6); c.lineTo(S.x + S.w - 10, S.y + 20 + i * (S.h - 60) / 6); c.stroke(); }
    c.restore();
    // group blobs
    (p.groups || []).forEach((name, gi) => {
      const ws = words.filter((w) => (w.g || 0) === gi); if (!ws.length) return;
      const cx = ws.reduce((a, w) => a + X(w.x), 0) / ws.length, cy = ws.reduce((a, w) => a + Y(w.y), 0) / ws.length;
      const r = Math.max(110, ...ws.map((w) => Math.hypot(X(w.x) - cx, Y(w.y) - cy) + 80));
      const k = g.prog(t, 1.2 + gi * 0.3, 1.7 + gi * 0.3, E.outBack);
      c.save(); c.globalAlpha *= 0.9 * k; g.sketchCircle(cx, cy, r * k, g.rgba(cols[gi % 4], 0.12), cols[gi % 4], 4); c.restore();
      g.text(name, cx, Math.max(cy - r - 18, S.y + 50), { size: 34, weight: 800, family: g.HAND, color: cols[gi % 4], alpha: k });
    });
    words.forEach((w, i) => {
      const k = g.prog(t, 0.2 + i * 0.08, 0.5 + i * 0.08, E.outBack), x = X(w.x), y = Y(w.y);
      c.save(); c.translate(x, y); c.scale(k, k);
      g.circle(0, 0, 11, cols[(w.g || 0) % 4], g.ink, 3);
      g.text(w.w, 0, -36, { size: 38, weight: 800 });
      c.restore();
    });
    (p.arrows || []).forEach(([a, b], i) => {
      const A = words.find((w) => w.w === a), Bw = words.find((w) => w.w === b); if (!A || !Bw) return;
      const k = g.prog(t, dur * 0.55 + i * 0.4, dur * 0.55 + i * 0.4 + 0.6, E.inOutCubic);
      g.arrow(X(A.x), Y(A.y), X(Bw.x), Y(Bw.y), '#C2410C', 6, k, 20);
    });
    if (p.note) { const kn = g.prog(t, dur * 0.7, dur * 0.7 + 0.4, E.outBack); const w = g.measure(p.note, 44, 800) + 40; g.highlight(S.cx - w / 2, S.y + S.h - 30, w, 60, kn); g.text(p.note, S.cx, S.y + S.h, { size: 44, weight: 800, alpha: kn, maxWidth: S.w }); }
  },
});
