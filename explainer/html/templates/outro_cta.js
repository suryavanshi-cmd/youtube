/* outro_cta — channel ring + follow/subscribe pill that gets "pressed".
 * params: { channel: "मराठी सेन्स", line?: "अशाच माहितीसाठी फॉलो करा", button?: "SUBSCRIBE", icon?: "bulb" } */
MX.template('outro_cta', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const sc = Math.min(1, S.h / 900);
    const cy = S.cy - 155 * sc; const k = g.prog(t, 0, 0.6, E.outBack);
    c.save(); g.glow(T.primary, 40);
    c.beginPath(); c.arc(S.cx, cy, 170 * sc * k, t * 1.2, t * 1.2 + Math.PI * 1.6); c.strokeStyle = T.primary; c.lineWidth = Math.max(8, 12 * sc); c.lineCap = 'round'; c.stroke();
    c.beginPath(); c.arc(S.cx, cy, 140 * sc * k, -t * 1.6, -t * 1.6 + Math.PI * 1.2); c.strokeStyle = T.accent; c.lineWidth = Math.max(6, 8 * sc); c.stroke(); c.restore();
    g.icon(p.icon || 'bulb', S.cx, cy, 130 * sc * k, T.text);
    g.text(p.channel || '', S.cx, cy + 250 * sc, { size: Math.round(78 * sc), weight: 800, alpha: g.prog(t, 0.3, 0.7), glow: 20, maxWidth: S.w });
    if (p.line) g.text(p.line, S.cx, cy + 340 * sc, { size: Math.round(44 * sc), weight: 600, color: T.muted, alpha: g.prog(t, 0.5, 0.9), maxWidth: S.w });
    const press = g.pulse(t, Math.min(dur - 0.6, 1.6), 0.15); const kb = g.prog(t, 0.7, 1.1, E.outBack);
    const bw = Math.round(540 * sc), bh = Math.round(114 * sc), by = cy + 465 * sc;
    c.save(); c.translate(S.cx, by); c.scale(kb * (1 - press * 0.08), kb * (1 - press * 0.08));
    g.glow('#FF0033', 30 + press * 40); g.rrect(-bw / 2, -bh / 2, bw, bh, Math.round(bh / 2), t > Math.min(dur - 0.6, 1.6) ? '#333a48' : '#FF0033'); g.noGlow();
    g.text(t > Math.min(dur - 0.6, 1.6) ? '✓ ' + (p.done || 'SUBSCRIBED') : (p.button || 'SUBSCRIBE'), 0, 4, { size: Math.round(48 * sc), family: "'Archivo', 'Mukta'", weight: 800, color: '#FFFFFF' });
    c.restore();
    g.burst(21, S.cx, by, t, Math.min(dur - 0.6, 1.6), { n: 40, speed: 500 });
    g.particles(8, 50, t, { color: T.accent, alpha: 0.35 });
  },
});
