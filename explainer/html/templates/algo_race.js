/* algo_race — Live head-to-head algorithm/inference speed race with token blocks & counters.
 * params: { slow: {title, sub?, tag?}, fast: {title, sub?, tag?}, tokens?: 18, badge?: "10× वेगवान!" } */
MX.template('algo_race', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const slow = p.slow || { title: 'Slow O(n²)', sub: 'Recompute' };
    const fast = p.fast || { title: 'Fast O(n)', sub: 'Cached' };
    const tokens = Math.min(24, Math.max(8, p.tokens || 18));
    const u = g.prog(t, 0.35, Math.max(1.2, dur * 0.78), E.linear);

    const tracks = [
      { ...slow, col: '#FF3B5C', frac: Math.pow(u, 2.35) * 0.36, y: S.y + 30 },
      { ...fast, col: T.good, frac: Math.min(1, u * 1.18), y: S.y + S.h * 0.45 },
    ];
    const th = Math.min(230, S.h * 0.34);

    tracks.forEach((tr, ri) => {
      const k = g.prog(t, ri * 0.2, ri * 0.2 + 0.35, E.outBack);
      c.save();
      c.translate(S.cx, tr.y + th / 2);
      c.scale(k, k);
      g.card(-S.w / 2, -th / 2, S.w, th, { color: tr.col, r: 22, glow: tr.frac >= 1 ? 28 : 12 });
      g.text(tr.title, -S.w / 2 + 28, -th / 2 + 44, { size: 36, weight: 800, align: 'left', color: tr.col, maxWidth: S.w - 220 });
      if (tr.sub) g.text(tr.sub, S.w / 2 - 28, -th / 2 + 44, { size: 28, family: g.MONO, weight: 700, align: 'right', color: T.muted });

      // Token blocks track
      const bx = -S.w / 2 + 28, bw = S.w - 56, by = -14, bh = 56;
      const doneCount = Math.round(tr.frac * tokens);
      const cellW = (bw - (tokens - 1) * 6) / tokens;
      for (let i = 0; i < tokens; i++) {
        const active = i < doneCount;
        g.rrect(bx + i * (cellW + 6), by, cellW, bh, 6, active ? tr.col : g.rgba(T.muted, 0.18));
      }
      const pct = Math.round(tr.frac * 100);
      g.text(`${doneCount}/${tokens} tokens (${pct}%)`, -S.w / 2 + 28, th / 2 - 36, { size: 28, family: g.MONO, weight: 700, align: 'left', color: activeCol(tr, T) });
      if (tr.frac >= 1) g.check(S.w / 2 - 52, th / 2 - 36, 36, T.good, 1);
      c.restore();
    });

    const kb = g.prog(t, dur * 0.68, dur * 0.68 + 0.35, E.outBack);
    if (kb > 0) {
      const txt = p.badge || '10× वेगवान!';
      const pw = Math.min(S.w, g.measure(txt, 46, 800) + 60);
      const py = S.y + S.h - 42;
      g.highlight(S.cx - pw / 2, py - 32, pw, 64, kb, T.good);
      g.text(txt, S.cx, py, { size: 46, weight: 800, color: g.cartoon ? '#FFFFFF' : '#05070D', alpha: kb });
    }
    function activeCol(tr, theme) { return tr.frac >= 1 ? theme.good : theme.text; }
  },
});
