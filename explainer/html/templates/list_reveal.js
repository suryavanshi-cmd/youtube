/* list_reveal — numbered points slide in one by one; the active one glows.
 * params: { title?: "३ कारणं", points: ["...","...","..."], big?: true (taller rows, 62px text), icons?: ["bolt","shield","clock"] } */
MX.template('list_reveal', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const pts = (p.points || []).slice(0, 6); const n = pts.length; if (!n) return;
    let y0 = S.y + 20;
    if (p.title) { g.text(p.title, S.cx, y0 + 40, { size: 70, weight: 800, color: T.accent, glow: 20, glowColor: T.accent, alpha: g.prog(t, 0, 0.4), maxWidth: S.w }); y0 += 140; }
    const rh = Math.min(p.big ? 300 : 170, (S.y + S.h - y0) / n);
    const slot = (dur - 0.6) / n;
    pts.forEach((pt, i) => {
      const t0 = 0.3 + i * slot, k = g.prog(t, t0, t0 + 0.45, E.outBack), act = t >= t0 && t < t0 + slot;
      const y = y0 + i * rh, col = act ? T.accent : T.primary;
      c.save(); c.translate((1 - g.clamp(k)) * 500, 0); c.globalAlpha = g.clamp(k) * (act ? 1 : 0.75);
      g.card(S.x, y, S.w, rh - 22, { color: col, glow: act ? 36 : 12 });
      if (p.icons && p.icons[i]) g.icon(p.icons[i], S.x + (p.big ? 92 : 70), y + (rh - 22) / 2, p.big ? 96 : 70, col);
      else { g.circle(S.x + 70, y + (rh - 22) / 2, 40, col); g.text(String(i + 1), S.x + 70, y + (rh - 22) / 2 + 2, { size: 48, color: T.bg, family: "'Archivo', 'Mukta'" }); }
      if (p.big) {
        const sz = 62, lines = g.wrap(pt, S.w - 290, sz, 800), lh = sz * 1.25, cy = y + (rh - 22) / 2;
        lines.forEach((ln, li) => g.text(ln, S.x + 190, cy + (li - (lines.length - 1) / 2) * lh, { size: sz, weight: 800, align: 'left', maxWidth: S.w - 230 }));
      } else
      g.text(pt, S.x + 140, y + (rh - 22) / 2, { size: Math.min(52, rh * 0.36), weight: 700, align: 'left', maxWidth: S.w - 170 });
      c.restore();
    });
  },
});
