/* binary_count — bulbs count in binary (each bulb = place value), or a letter becomes a number and 8 bits.
 * params: { mode: "count"|"show"|"letter", bits?: 4..8, to?: 15, letter?: "A", code?: 65, label?: "दशांश", word?: "अक्षर" } */
MX.template('binary_count', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const n = Math.max(1, Math.min(8, p.bits || (p.mode === 'letter' ? 8 : 4)));
    const bw = Math.min(110, (S.w - 40) / n), x0 = S.cx - (n * bw) / 2, by = S.y + 150;
    let value;
    if (p.mode === 'letter') value = Math.round((p.code ?? 65) * g.prog(t, 1.4, 2.6, E.inOutCubic));
    else if (p.mode === 'show') value = p.to ?? 5;   // one fixed number, no counting through smaller values
    else { const to = p.to ?? 15; value = Math.min(to, Math.floor(Math.max(0, t - 0.6) / Math.max(0.25, (dur - 1.6) / (to + 1)))); }
    if (p.mode === 'letter' && t > 2.6) value = p.code ?? 65;
    for (let i = 0; i < n; i++) {
      const place = n - 1 - i, on = (value >> place) & 1, x = x0 + i * bw + bw / 2;
      const k = g.prog(t, 0.05 + i * 0.05, 0.4 + i * 0.05, E.outBack);
      c.save(); c.translate(x, by); c.scale(k, k);
      if (on) { c.fillStyle = 'rgba(255,200,61,0.35)'; c.beginPath(); c.arc(0, 0, bw * 0.55, 0, 7); c.fill(); }
      g.sketchCircle(0, 0, bw * 0.36, on ? '#FFD84D' : '#E5E7EB', g.ink, 5);
      g.sketchRect(-bw * 0.18, bw * 0.32, bw * 0.36, bw * 0.26, 6, '#9AA0B4', g.ink, 4);
      g.text(on ? '1' : '0', 0, 2, { size: bw * 0.42, weight: 800, family: "'Archivo','Baloo 2'", color: on ? '#8A5A00' : '#6B7280' });
      c.restore();
      g.text(String(1 << place), x, by + bw * 0.95, { size: Math.min(40, bw * 0.38), weight: 800, family: g.MONO, color: T.primary, alpha: g.prog(t, 0.4, 0.8) });
    }
    g.text(p.place_label || 'किंमत', x0 - 20, by + bw * 0.95, { size: 30, weight: 700, align: 'right', color: g.rgba(g.ink, 0.6), alpha: g.prog(t, 0.4, 0.8) });
    // decimal readout
    const ry = by + bw * 1.9;
    const parts = []; for (let i = 0; i < n; i++) { const pl = n - 1 - i; if ((value >> pl) & 1) parts.push(String(1 << pl)); }
    g.text(parts.length ? parts.join(' + ') + ' =' : '0 =', S.cx - 40, ry, { size: 44, weight: 700, family: g.MONO, align: 'right', color: g.rgba(g.ink, 0.75), maxWidth: S.w * 0.6 });
    const vw = g.measure(String(value), 90, 800) + 50;
    g.highlight(S.cx - 10, ry - 52, vw, 100, g.prog(t, 0.6, 1.0));
    g.text(String(value), S.cx + 15, ry, { size: 90, weight: 800, align: 'left' });
    g.text(p.label || 'दशांश संख्या', S.cx, ry + 90, { size: 40, weight: 700, color: g.rgba(g.ink, 0.6) });
    if (p.mode === 'letter') {
      const kl = g.prog(t, 0.2, 0.7, E.outBack);
      const lx = S.cx, ly = S.y + S.h - 110;
      c.save(); c.translate(lx, ly); c.scale(kl, kl);
      g.sketchRect(-260, -70, 160, 140, 24, '#FFFFFF', g.ink, 5);
      g.text(p.letter || 'A', -180, 4, { size: 96, weight: 800, family: g.devanagari(p.letter) ? null : "'Archivo','Baloo 2'" });
      g.arrow(-80, 0, 40, 0, g.ink, 6, g.prog(t, 0.8, 1.3), 18);
      g.sketchRect(60, -70, 200, 140, 24, g.tint(T.primary, 0.3), g.ink, 5);
      g.text(String(p.code ?? 65), 160, 4, { size: 80, weight: 800, family: g.MONO, alpha: g.prog(t, 1.1, 1.5) });
      c.restore();
      g.text(p.word || 'प्रत्येक अक्षराला एक नंबर', S.cx, ly + 110, { size: 38, weight: 700, color: g.rgba(g.ink, 0.65), alpha: kl });
    }
  },
});
