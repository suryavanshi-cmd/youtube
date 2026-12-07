/* quote_card — a key statement reveals word by word; highlight words glow + underline.
 * params: { text: "...", highlight?: ["शब्द"], by?: "— स्रोत" } */
MX.template('quote_card', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const size = (p.text || '').length > 60 ? 64 : 84;
    const lines = g.wrap(p.text || '', S.w - 60, size, 800);
    const hl = new Set(p.highlight || []);
    const words = []; lines.forEach((ln, li) => ln.split(' ').forEach((w) => words.push([w, li])));
    const lh = size * 1.45, y0 = S.cy - ((lines.length - 1) * lh) / 2 - 40;
    g.text('“', S.x + 20, y0 - lh * 0.9, { size: 220, color: g.rgba(T.primary, 0.35), family: "'Archivo', serif", align: 'left' });
    let wi = 0;
    lines.forEach((ln, li) => {
      const ws = ln.split(' '); const lw = g.measure(ln, size, 800); let x = S.cx - lw / 2; const y = y0 + li * lh;
      ws.forEach((w) => {
        const k = g.stagger(t, wi++, words.length, 0.2, Math.min(dur * 0.6, 2.6), 0.35, E.outCubic);
        const ww = g.measure(w, size, 800); const isH = [...hl].some((h) => w.includes(h));
        c.save(); c.translate(0, (1 - k) * 30);
        g.text(w, x, y, { size, align: 'left', alpha: k, color: isH ? T.accent : T.text, glow: isH ? 22 : 0, glowColor: T.accent });
        if (isH) { const ku = g.prog(t, Math.min(dur * 0.6, 2.6) + 0.1, Math.min(dur * 0.6, 2.6) + 0.5); g.line(x, y + size * 0.62, x + ww, y + size * 0.62, T.accent, 8, ku); }
        c.restore();
        x += ww + g.measure(' ', size, 800);
      });
    });
    if (p.by) g.text(p.by, S.x + S.w - 20, y0 + lines.length * lh + 30, { size: 40, weight: 600, align: 'right', color: T.muted, alpha: g.prog(t, dur * 0.65, dur * 0.65 + 0.4) });
  },
});
