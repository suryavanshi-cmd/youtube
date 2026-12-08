/* switches — a transistor is a tiny switch: ON = 1 (bulb lit), OFF = 0; then zoom out to billions of them.
 * params: { count: "९२ अब्ज", on_label?: "चालू = 1", off_label?: "बंद = 0", caption?: "ट्रान्झिस्टर" } */
MX.template('switches', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const zoom = g.prog(t, dur * 0.5, dur * 0.5 + 0.8, E.inOutCubic);
    const on = Math.floor(t / 0.7) % 2 === 0;
    if (zoom < 1) {
      c.save(); c.globalAlpha = 1 - zoom; c.translate(S.cx, S.cy - 40); c.scale(1 - zoom * 0.7, 1 - zoom * 0.7); c.translate(-S.cx, -(S.cy - 40));
      // wall switch
      const sx = S.x + 200, sy = S.cy - 40;
      g.sketchRect(sx - 90, sy - 140, 180, 280, 24, '#FFFFFF', g.ink, 6);
      g.sketchRect(sx - 40, sy - 80, 80, 160, 16, '#EEF1F6', g.ink, 4);
      g.sketchRect(sx - 34, on ? sy - 74 : sy, 68, 74, 12, on ? T.good : '#C9CED8', g.ink, 4);
      // wire + bulb
      g.line(sx + 90, sy, S.x + 560, sy, g.ink, 6);
      const bx = S.x + 660, by = sy - 40;
      if (on) { c.save(); c.fillStyle = 'rgba(255,200,61,0.35)'; c.beginPath(); c.arc(bx, by, 150, 0, 7); c.fill(); c.restore(); for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2; g.line(bx + Math.cos(a) * 110, by + Math.sin(a) * 110, bx + Math.cos(a) * 150, by + Math.sin(a) * 150, '#E0A400', 7); } }
      g.sketchCircle(bx, by, 90, on ? '#FFD84D' : '#E5E7EB', g.ink, 6);
      g.sketchRect(bx - 40, by + 80, 80, 60, 10, '#9AA0B4', g.ink, 5);
      g.text(on ? '1' : '0', bx, by + 4, { size: 110, weight: 800, family: "'Archivo','Baloo 2'", color: on ? '#8A5A00' : '#6B7280' });
      g.text(on ? (p.on_label || 'चालू = 1') : (p.off_label || 'बंद = 0'), S.cx, S.y + S.h - 60, { size: 64, weight: 800, family: g.HAND, color: on ? '#137A3F' : '#6B7280' });
      c.restore();
    }
    if (zoom > 0) {
      // chip full of tiny blinking switches
      const kk = zoom, w = 480, x0 = S.cx - w / 2, y0 = S.y + 30, n = 22, cell = w / n;
      c.save(); c.globalAlpha = kk;
      g.sketchRect(x0 - 20, y0 - 20, w + 40, w + 40, 26, g.tint(T.primary, 0.12), g.ink, 6);
      const r = g.rng(5);
      for (let i = 0; i < n * n; i++) { const ph = r() * 6.28, lit = Math.sin(t * 9 + ph) > 0.2; c.fillStyle = lit ? '#FFC83D' : '#C9CED8'; c.fillRect(x0 + (i % n) * cell + 2, y0 + Math.floor(i / n) * cell + 2, cell - 4, cell - 4); }
      const kt = g.prog(t, dur * 0.5 + 0.7, dur * 0.5 + 1.1, E.outBack);
      const txt = p.count || '९२ अब्ज'; const tw = g.measure(txt, 72, 800) + 50;
      g.highlight(S.cx - tw / 2, y0 + w + 40, tw, 84, kt);
      g.text(txt, S.cx, y0 + w + 84, { size: 72, weight: 800, alpha: kt });
      if (p.caption) g.text(p.caption, S.cx + 120, y0 + w + 160, { size: 44, weight: 700, color: g.rgba(g.ink, 0.7), alpha: kt });
      c.restore();
    }
  },
});
