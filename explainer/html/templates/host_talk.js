/* host_talk — presenter scene: big hand-drawn title card (host itself is drawn by the runtime).
 * Best with params.host = {mode:"full", pose:"wave"|"wow"|"talk", say?:"..."}.
 * params: { title: "जीपीयू म्हणजे काय?", sub?: "...", icons?: ["chip","bolt"] } */
MX.template('host_talk', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const k = g.prog(t, 0.1, 0.6, E.outBack);
    const y = Math.min(S.y + 40, 520);
    if (p.title) {
      const lines = g.wrap(p.title, 860, 96, 800, g.HAND);
      lines.forEach((ln, i) => {
        const w = g.measure(ln, 96, 800, g.HAND);
        g.highlight(540 - w / 2 - 20, y + i * 112 + 10, w + 40, 70, g.prog(t, 0.3 + i * 0.15, 0.8 + i * 0.15, E.outCubic));
        c.save(); c.translate(540, y + i * 112 + 40); c.rotate(-0.02); c.scale(k, k);
        g.text(ln, 0, 0, { size: 96, family: g.HAND, color: g.ink, maxWidth: 940 });
        c.restore();
      });
    }
    if (p.sub) g.text(p.sub, 540, y + (p.title ? 130 * g.wrap(p.title, 860, 96, 800, g.HAND).length : 0) + 20, { size: 48, weight: 700, color: T.primary, alpha: g.prog(t, 0.7, 1.1), maxWidth: 900 });
    (p.icons || []).forEach((name, i, arr) => {
      const kk = g.prog(t, 0.6 + i * 0.12, 1.0 + i * 0.12, E.outBack);
      const x = i % 2 ? 900 : 180, yy = 860 + Math.floor(i / 2) * 230 + Math.sin(t * 2 + i) * 8;
      c.save(); c.translate(x, yy); c.scale(kk, kk); c.rotate(Math.sin(t * 1.5 + i) * 0.1);
      g.sketchCircle(0, 0, 58, g.tint([T.primary, T.accent, T.good, '#FFC83D'][i % 4], 0.35), g.ink, 5);
      g.icon(name, 0, 0, 62, g.ink);
      c.restore();
    });
  },
});
