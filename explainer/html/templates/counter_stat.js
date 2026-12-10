/* counter_stat — a big number counts up inside a filling ring.
 * params: { value: 1400000000, prefix?: "₹", suffix?: "+", decimals?: 0, label: "...", sub?: "...", ring?: 0.0-1.0, indian?: true } */
MX.template('counter_stat', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const sc = Math.min(1, S.h / 860);
    const cy = S.cy - 75 * sc, R = Math.round(330 * sc);
    const k = g.prog(t, 0.2, Math.min(2.2, dur * 0.6), E.outExpo);
    g.circle(S.cx, cy, R, null, g.rgba(T.muted, 0.18), Math.max(16, Math.round(26 * sc)));
    c.save(); g.glow(T.primary, 36);
    const gr = c.createLinearGradient(S.cx - R, cy - R, S.cx + R, cy + R); gr.addColorStop(0, T.primary); gr.addColorStop(1, T.accent);
    c.beginPath(); c.arc(S.cx, cy, R, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (p.ring ?? 1) * k);
    c.strokeStyle = gr; c.lineWidth = Math.max(16, Math.round(26 * sc)); c.lineCap = 'round'; c.stroke(); c.restore();
    // ticks
    for (let i = 0; i < 60; i++) { const a = (i / 60) * Math.PI * 2; const on = i / 60 <= (p.ring ?? 1) * k; g.line(S.cx + Math.cos(a) * (R - 46 * sc), cy + Math.sin(a) * (R - 46 * sc), S.cx + Math.cos(a) * (R - 62 * sc), cy + Math.sin(a) * (R - 62 * sc), g.rgba(on ? T.primary : T.muted, on ? 0.8 : 0.25), 3); }
    const v = (p.value || 0) * k;
    const s = (p.prefix || '') + g.fmt(v, p.decimals || 0, p.indian !== false) + (p.suffix || '');
    g.text(s, S.cx, cy, { size: Math.round(150 * sc), weight: 800, glow: 30, maxWidth: R * 1.6, family: "'Archivo', 'Mukta'" });
    g.text(p.label || '', S.cx, cy + R + 92 * sc, { size: Math.round(60 * sc), weight: 800, color: T.accent, alpha: g.prog(t, 0.6, 1.0), maxWidth: S.w - 40 });
    if (p.sub) g.text(p.sub, S.cx, cy + R + 168 * sc, { size: Math.round(42 * sc), weight: 600, color: T.muted, alpha: g.prog(t, 1.0, 1.4), maxWidth: S.w - 40 });
    if (k > 0.98) g.burst(5, S.cx, cy, t, Math.min(2.2, dur * 0.6) - 0.1, { n: 30, speed: 420 });
  },
});
