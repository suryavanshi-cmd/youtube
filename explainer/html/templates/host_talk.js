/* host_talk — presenter scene: big hand-drawn title card (host itself is drawn by the runtime).
 * Best with params.host = {mode:"full", pose:"wave"|"wow"|"talk", say?:"..."}.
 * params: { title: "जीपीयू म्हणजे काय?", sub?: "...", icons?: ["chip","bolt"] } */
MX.template('host_talk', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const k = g.prog(t, 0.1, 0.6, E.outBack);
    const sc = Math.min(1, S.h / 860);
    const titleSz = Math.round(96 * sc);
    const lineH = Math.round(112 * sc);
    const maxLineW = Math.min(860, S.w - 40);
    const y = Math.min(S.y + 40, S.y + (g.wide ? 24 : 50));
    const lines = p.title ? g.wrap(p.title, maxLineW, titleSz, 800, g.HAND) : [];
    lines.forEach((ln, i) => {
      const w = g.measure(ln, titleSz, 800, g.HAND);
      g.highlight(S.cx - w / 2 - 20, y + i * lineH + 10, w + 40, Math.round(70 * sc), g.prog(t, 0.3 + i * 0.15, 0.8 + i * 0.15, E.outCubic));
      c.save(); c.translate(S.cx, y + i * lineH + Math.round(40 * sc)); c.rotate(-0.02); c.scale(k, k);
      g.text(ln, 0, 0, { size: titleSz, family: g.HAND, color: g.ink, maxWidth: S.w });
      c.restore();
    });
    if (p.sub) g.text(p.sub, S.cx, y + (lines.length ? Math.round(130 * sc) * lines.length : 0) + 20, { size: Math.round(48 * sc), weight: 700, color: T.primary, alpha: g.prog(t, 0.7, 1.1), maxWidth: S.w });
    (p.icons || []).forEach((name, i) => {
      const kk = g.prog(t, 0.6 + i * 0.12, 1.0 + i * 0.12, E.outBack);
      const x = i % 2 ? S.x + S.w - 90 : S.x + 90;
      const yy = Math.min(S.y + S.h - 80, (g.wide ? S.cy - 40 : 860) + Math.floor(i / 2) * Math.round(210 * sc) + Math.sin(t * 2 + i) * 8);
      c.save(); c.translate(x, yy); c.scale(kk, kk); c.rotate(Math.sin(t * 1.5 + i) * 0.1);
      g.sketchCircle(0, 0, Math.round(58 * sc), g.tint([T.primary, T.accent, T.good, '#FFC83D'][i % 4], 0.35), g.ink, 5);
      g.icon(name, 0, 0, Math.round(62 * sc), g.ink);
      c.restore();
    });
  },
});
