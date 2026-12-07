/* code_typing — editor window types code, then a run output line appears.
 * params: { lines: ["def hello():", "  print('नमस्कार')"], title?: "main.py", output?: "नमस्कार" } */
MX.template('code_typing', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const lines = (p.lines || []).slice(0, 12);
    const k = g.prog(t, 0, 0.5, E.outBack);
    const x = S.x - 20, y = S.y + 40, w = S.w + 40, lh = 62, h = Math.min(S.h - 120, 140 + lines.length * lh + (p.output ? 140 : 0));
    c.save(); c.translate(S.cx, y + h / 2); c.scale(k, k); c.translate(-S.cx, -(y + h / 2));
    g.card(x, y, w, h, { color: T.primary, r: 22 });
    ['#ff5f57', '#febc2e', '#28c840'].forEach((cl, i) => g.circle(x + 40 + i * 34, y + 38, 11, cl));
    g.text(p.title || 'main.py', x + w / 2, y + 38, { size: 26, family: g.MONO, weight: 600, color: T.muted });
    const total = lines.reduce((a, l) => a + l.length, 0) || 1;
    const typed = Math.floor(total * g.prog(t, 0.5, Math.max(1, dur - (p.output ? 1.4 : 0.6)), E.linear));
    let left = typed;
    const KW = /^(def|return|import|from|class|if|else|for|in|while|print|const|let|function|async|await|SELECT|FROM|WHERE)$/;
    lines.forEach((ln, i) => {
      const show = ln.slice(0, Math.max(0, left)); left -= ln.length;
      const ly = y + 110 + i * lh; let cx = x + 90;
      g.text(String(i + 1), x + 50, ly, { size: 26, family: g.MONO, weight: 600, color: g.rgba(T.muted, 0.6) });
      show.split(/(\s+|[()[\]{}:,.=+'"])/).forEach((tok) => {
        if (!tok) return;
        let col = T.text;
        if (KW.test(tok)) col = T.accent; else if (/^\d+$/.test(tok)) col = T.good; else if (/^['"]/.test(tok) || g.devanagari(tok)) col = '#FFD166'; else if (/[()[\]{}:=+]/.test(tok)) col = T.primary;
        g.text(tok, cx, ly, { size: 36, family: g.devanagari(tok) ? null : g.MONO, weight: 600, align: 'left', color: col });
        cx += g.measure(tok, 36, 600, g.devanagari(tok) ? null : g.MONO);
      });
      if (left <= 0 && left > -ln.length - 1 && Math.floor(t * 3) % 2 === 0) g.rrect(cx + 2, ly - 22, 18, 44, 2, T.primary);
    });
    if (p.output) {
      const ko = g.prog(t, dur - 1.3, dur - 0.9);
      const oy = y + h - 80;
      g.line(x + 30, oy - 50, x + w - 30, oy - 50, g.rgba(T.muted, 0.3 * ko), 2);
      g.text('▶  ' + p.output, x + 50, oy, { size: 40, weight: 700, align: 'left', color: T.good, alpha: ko, glow: 16, maxWidth: w - 100 });
    }
    c.restore();
  },
});
