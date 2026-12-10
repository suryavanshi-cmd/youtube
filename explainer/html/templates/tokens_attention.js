/* tokens_attention — sentence splits into tokens, attention arcs, next-token probabilities lock.
 * params: { tokens: ["AI","डेटा","मधून"], focus?: 2, next: [{tok:"शिकते", p:0.71},{tok:"धावते",p:0.12}] } */
MX.template('tokens_attention', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const toks = (p.tokens || []).slice(0, 10); const n = toks.length; if (!n) return;
    const focus = Math.min(n - 1, p.focus ?? n - 1);
    // layout chips with wrapping
    const size = 46, pad = 26, gap = 18; const pos = []; let x = S.x, y = S.y + (g.wide ? 96 : 80);
    toks.forEach((tk) => { const w = g.measure(tk, size, 700) + pad * 2; if (x + w > S.x + S.w) { x = S.x; y += 120; } pos.push([x, y, w]); x += w + gap; });
    const rowsW = {}; pos.forEach(([px, py, w]) => { rowsW[py] = Math.max(rowsW[py] || 0, px + w - S.x); });
    pos.forEach((q) => { q[0] += (S.w - rowsW[q[1]]) / 2; });
    const split = g.prog(t, 0.2, 0.8, E.outCubic);
    // attention arcs
    const cueAttn = g.cueProg('attention', t, 0.55);
    const ka = cueAttn > 0 ? cueAttn : g.prog(t, 1.0, 1.8, E.inOutCubic);
    const r = g.rng(9);
    pos.forEach(([px, py, w], i) => {
      if (i === focus) return; const [fx, fy, fw] = pos[focus];
      const wgt = 0.25 + r() * 0.75;
      const ax = px + w / 2, bx = fx + fw / 2, top = Math.min(py, fy) - 60 - Math.abs(ax - bx) * 0.2;
      c.save(); g.glow(T.accent, 12); g.curve(ax, py - 40, (ax + bx) / 2, top, bx, fy - 40, g.rgba(T.accent, 0.25 + wgt * 0.6), 2 + wgt * 7, ka); c.restore();
    });
    pos.forEach(([px, py, w], i) => {
      const k = g.stagger(t, i, n, 0.1, 0.9, 0.35, E.outBack);
      const isF = i === focus && ka > 0;
      const off = (1 - split) * (S.cx - (px + w / 2)) * 0.9;
      c.save(); c.translate(off, 0);
      g.rrect(px, py - 45, w, 90, 20, g.rgba(g.mix(T.bg, isF ? T.accent : T.primary, 0.2), k), g.rgba(isF ? T.accent : T.primary, k * split), 3);
      g.text(toks[i], px + w / 2, py, { size, weight: 700, alpha: k });
      g.text(String(100 + i * 37 + (i * i) % 11), px + w / 2, py + 72, { size: 22, family: g.MONO, weight: 600, color: T.muted, alpha: split * g.prog(t, 0.6, 1.0) });
      c.restore();
    });
    // next-token probabilities
    const next = (p.next || []).slice(0, 5);
    const cueNext = g.cueProg('next', t, 0.55);
    const kn = cueNext > 0 ? cueNext : g.prog(t, 1.8, 2.6);
    const by = Math.max(...pos.map((q) => q[1])) + (g.wide ? 128 : 200);
    if (next.length) g.text('NEXT TOKEN →', S.x, by - 60, { size: 28, family: g.MONO, weight: 600, align: 'left', color: T.muted, alpha: kn });
    const barX = S.x + 260, barW = S.w > 1000 ? Math.min(1150, S.w - 420) : 520;
    next.forEach((nx, i) => {
      const yy = by + i * (g.wide ? 88 : 100); const k = cueNext > 0 ? g.clamp(cueNext * 1.2 - i * 0.1) : g.prog(t, 1.9 + i * 0.12, 2.6 + i * 0.12, E.outQuart);
      const win = i === 0 && (cueNext >= 0.8 || t > 2.9); const col = win ? T.good : T.primary;
      g.text(nx.tok, S.x, yy, { size: 44, weight: 800, align: 'left', alpha: kn, color: win ? T.good : T.text });
      g.rrect(barX, yy - 20, barW, 40, 20, g.rgba(T.muted, 0.15));
      c.save(); g.glow(col, win ? 30 : 8); g.rrect(barX, yy - 20, Math.max(20, barW * nx.p * k), 40, 20, col); c.restore();
      g.text(Math.round(nx.p * 100 * k) + '%', barX + barW + 20, yy, { size: 38, family: g.MONO, weight: 600, align: 'left', alpha: kn });
      if (win) g.check(S.x - 40, yy, 40, T.good, g.prog(t, 2.9, 3.2));
    });
  },
});
