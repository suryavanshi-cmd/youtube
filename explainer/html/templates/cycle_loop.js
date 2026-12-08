/* cycle_loop — steps on a ring; a comet travels and ticks each step.
 * params: { steps: ["Goal","Plan","Act","Verify"], center?: "Agent", center_icon?: "robot", laps?: 1.5 } */
MX.template('cycle_loop', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const steps = (p.steps || ['Goal', 'Plan', 'Act', 'Verify']).slice(0, 8); const n = steps.length;
    const R = 320, cy = S.cy - 20;
    const kr = g.prog(t, 0, 0.6, E.outCubic);
    g.circle(S.cx, cy, R, null, g.rgba(T.muted, 0.25), 6);
    const laps = p.laps ?? 1.5;
    const u = g.prog(t, 0.6, dur - 0.3, E.inOutSine) * laps; // ring progress in laps
    const a = -Math.PI / 2 + u * Math.PI * 2;
    // comet trail
    c.save(); g.glow(T.accent, 30);
    for (let i = 0; i < 24; i++) { const aa = a - i * 0.04; g.circle(S.cx + Math.cos(aa) * R, cy + Math.sin(aa) * R, 14 * (1 - i / 24), g.rgba(T.accent, 1 - i / 24)); }
    c.restore();
    steps.forEach((s, i) => {
      const sa = -Math.PI / 2 + (i / n) * Math.PI * 2;
      const x = S.cx + Math.cos(sa) * R, y = cy + Math.sin(sa) * R;
      const passed = u * n >= i + 0.02 || (u >= 1);
      const k = g.prog(t, 0.1 + i * 0.1, 0.5 + i * 0.1, E.outBack) * kr;
      const hit = g.pulse(u * n % n, i, 0.25);
      const col = passed ? T.good : T.primary;
      c.save(); c.translate(x, y); c.scale(k * (1 + hit * 0.15), k * (1 + hit * 0.15));
      g.card(-125, -62, 250, 124, { color: col, glow: 20 + hit * 40, r: 62 });
      g.text(s, passed ? 20 : 0, 2, { size: 46, weight: 800, maxWidth: passed ? 150 : 210 });
      if (passed) g.check(-82, 2, 46, T.good, g.prog(u * n, i, i + 0.4));
      c.restore();
    });
    g.icon(p.center_icon || 'robot', S.cx, cy - 30, 150, T.primary, kr);
    if (p.center) g.text(p.center, S.cx, cy + 90, { size: 48, weight: 800, color: T.accent, alpha: kr, maxWidth: 380 });
    g.text(`${p.loop_label || 'LOOP'} ×${Math.floor(u) + 1}`, S.cx, cy + R + 140, { size: 30, family: g.MONO, weight: 600, color: T.muted, alpha: kr });
  },
});
