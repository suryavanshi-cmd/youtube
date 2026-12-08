/* pixel_zoom — a cartoon monitor, its picture splits into pixels, a magnifier zooms into one pixel = 3 numbers.
 * params: { res: "1920 × 1080", total: "20,73,600 पिक्सेल", rgb?: [255,140,0] } */
MX.template('pixel_zoom', {
  fluid: true,
  init(g) {
    const cols = 24, rows = 15, px = [];
    for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
      const sky = g.mix('#7EC8FF', '#CFE9FF', y / rows);
      const sun = Math.hypot(x - 17, y - 4) < 2.6;
      const hill = y > 9 - Math.sin(x / 3.2) * 2.2;
      const hill2 = y > 11 - Math.sin(x / 2.1 + 2) * 1.2;
      px.push(sun ? '#FFC83D' : hill2 ? '#2E9E5B' : hill ? '#5CC97A' : sky);
    }
    return { cols, rows, px };
  },
  render(g, t, dur, p, st) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const { cols, rows, px } = st;
    const mw = Math.min(720, S.w - 20), cell = mw / cols, mh = cell * rows;
    const mx = S.cx - mw / 2, my = S.y + 20;
    const k = g.prog(t, 0, 0.5, E.outBack);
    c.save(); c.translate(S.cx, my + mh / 2); c.scale(k, k); c.translate(-S.cx, -(my + mh / 2));
    g.sketchRect(mx - 22, my - 22, mw + 44, mh + 44, 26, '#2B2D42', g.ink, 6);
    g.sketchRect(S.cx - 60, my + mh + 22, 120, 40, 6, '#9AA0B4', g.ink, 5);
    g.sketchRect(S.cx - 140, my + mh + 58, 280, 22, 10, '#9AA0B4', g.ink, 5);
    const split = g.prog(t, 0.8, 1.6, E.inOutCubic);
    for (let i = 0; i < px.length; i++) {
      const x = i % cols, y = Math.floor(i / cols); const gap = split * cell * 0.12;
      c.fillStyle = px[i]; c.fillRect(mx + x * cell + gap / 2, my + y * cell + gap / 2, cell - gap, cell - gap);
    }
    c.restore();
    // magnifier onto one pixel -> callout
    const tx = 17, ty = 4; const pxX = mx + tx * cell + cell / 2, pxY = my + ty * cell + cell / 2;
    const km = g.prog(t, 1.6, 2.3, E.outCubic);
    if (km > 0) {
      const lx = g.lerp(S.x + S.w + 60, pxX + 40, km), ly = g.lerp(S.y + S.h, pxY + 40, km);
      g.sketchCircle(lx - 20, ly - 20, 44, 'rgba(255,255,255,0.35)', g.ink, 7);
      g.line(lx + 12, ly + 12, lx + 60, ly + 60, g.ink, 14);
    }
    const kc = g.prog(t, 2.3, 2.8, E.outBack);
    if (kc > 0) {
      const rgb = p.rgb || [255, 200, 61]; const bw = 600, bh = 140, bx = S.x + S.w - bw + 20, by = my + mh - 30;
      c.save(); c.translate(S.cx, by + bh / 2); c.scale(kc, kc); c.translate(-S.cx, -(by + bh / 2));
      g.card(bx, by, bw, bh, { color: T.accent, r: 30 });
      g.sketchRect(bx + 24, by + 22, 96, 96, 10, px[ty * cols + tx], g.ink, 5);
      const labs = [['R', rgb[0], '#F0433A'], ['G', rgb[1], '#1FAA59'], ['B', rgb[2], '#2F6BFF']];
      labs.forEach(([l, v, col], i) => {
        const cw = (bw - 170) / 3, x = bx + 140 + i * (cw + 8);
        g.rrect(x, by + 35, cw, 70, 18, g.tint(col, 0.25), g.ink, 4);
        g.text(`${l} ${v}`, x + cw / 2, by + 71, { size: 36, weight: 800, family: g.MONO, color: col });
      });
      c.restore();
    }
    if (p.res) g.text(p.res, S.cx, my - 10 - 34, { size: 50, weight: 800, family: g.HAND, alpha: g.prog(t, 0.4, 0.8) });
    if (p.total) {
      const kt = g.prog(t, 3.0, 3.4, E.outBack);
      const w = g.measure(p.total, 56, 800) + 40;
      g.highlight(S.cx - w / 2, S.y + S.h - 70, w, 64, kt);
      g.text(p.total, S.cx, S.y + S.h - 38, { size: 56, weight: 800, alpha: kt });
    }
  },
});
