/* macro_zoom — Branch Education-style continuous macro-to-micro zoom across nested hardware/software layers.
 * params: { layers: [{label, sub?, icon, color?}], scale_note?: "१०००× आत" } */
MX.template('macro_zoom', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T } = g;
    const layers = (p.layers || []).slice(0, 5);
    const n = layers.length;
    if (!n) return;

    const compact = !g.wide && S.h < 750;
    const palette = g.cartoon ? [T.primary, T.accent, T.good, '#7C3AED', '#0F766E'] : [T.primary, T.accent, T.good, '#A78BFA', '#FFC83D'];
    const u = g.clamp(t / Math.max(0.5, dur - 0.35)) * (n - 1);
    const viewH = compact ? S.h - 102 : S.h;
    const r = Math.min(S.w, viewH) * 0.35;

    c.save();
    c.beginPath(); c.rect(S.x - 10, S.y - 10, S.w + 20, viewH - 42); c.clip();

    layers.forEach((ly, i) => {
      const d = u - i;
      if (d < -1.1 || d > 0.72) return;
      const sc = Math.pow(2.2, d);
      const alpha = d <= 0 ? g.clamp(1 + d * 0.9) : g.clamp(1 - d * 1.4);
      const col = ly.color || palette[i % palette.length];
      c.save();
      c.translate(S.cx, S.y + viewH * 0.46);
      c.scale(sc, sc);
      c.globalAlpha *= alpha;
      // Expanding outer layer becomes a crisp hollow portal frame so inner layers never look muddy
      if (d > 0.15) {
        g.glow(col, 24);
        g.rrect(-r, -r, r * 2, r * 2, 44, null, col, 6);
        g.noGlow();
      } else {
        g.card(-r, -r, r * 2, r * 2, { color: col, r: 44, glow: 28 });
        g.icon(ly.icon || 'chip', 0, -48, 110, col);
        g.text(ly.label || '', 0, 62, { size: 46, weight: 800, maxWidth: r * 1.7 });
        if (ly.sub) g.text(ly.sub, 0, 118, { size: 28, family: g.MONO, weight: 700, color: col, maxWidth: r * 1.7 });
      }
      c.restore();
    });
    c.restore();

    // Bottom step dots (placed clear of Gappu in half-body host mode)
    const active = Math.min(n - 1, Math.round(u));
    const py = S.y + viewH - 12;
    const stepW = Math.min(180, (S.w - 40) / n);
    layers.forEach((ly, i) => {
      const x = S.cx + (i - (n - 1) / 2) * stepW;
      const on = i === active;
      g.circle(x, py - 24, on ? 12 : 8, on ? (ly.color || palette[i % palette.length]) : g.rgba(T.muted, 0.35));
      g.text(String(i + 1), x, py + 8, { size: 22, family: g.MONO, weight: 700, color: on ? T.text : T.muted });
    });
  },
});
