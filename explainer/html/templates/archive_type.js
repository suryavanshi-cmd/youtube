/* archive_type — "archive" style kinetic typography (paper or void canvas).
 * Words hard-snap in (no fades), a hand-drawn marker ellipse circles one word twice (boils on 2s),
 * optional red strike / underline / handwritten note with arrow, blinking terminal cursor.
 * params: { lines: ["तुम्ही ते", "सांगत नाही."], circle?: "सांगत", underline?: "ते", strike?: "नाही",
 *           note?: "हेच महत्त्वाचं", cursor?: true, canvas?: "paper"|"void"|"red", align?: "left"|"center", size?: 96 } */
MX.template('archive_type', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const ink = g.inkOn(p), red = p.canvas === 'red' ? ink : T.accent;
    const lines = (p.lines && p.lines.length ? p.lines : [p.text || '']).map(String);
    const left = (p.align || 'left') === 'left';
    let size = p.size || (lines.some((l) => l.length > 16) ? 82 : 100);
    const maxW = S.w - 20;
    lines.forEach((ln) => { const w = g.measure(ln, size, 700); if (w > maxW) size = Math.floor(size * maxW / w); });
    const lh = size * 1.32, y0 = S.cy - ((lines.length - 1) * lh) / 2;
    const words = []; lines.forEach((ln, li) => ln.split(' ').filter(Boolean).forEach((w) => words.push({ w, li })));
    const tIn = Math.min(dur * 0.42, 0.25 + words.length * 0.16);
    const st = g.step(t, 24);
    const boil = Math.floor(t * 12);
    let wi = 0, lastEnd = [S.x, y0];
    const boxes = {};
    // animated boiling corner brackets + subtle floating sparks so the canvas stays alive
    const br = g.rng(boil * 41 + 9);
    const bOff = 18 + Math.sin(g.step(t, 12) * 3.5) * 4;
    c.save(); c.strokeStyle = g.rgba(ink, 0.28); c.lineWidth = 5; c.lineCap = 'round';
    [[S.x + 8, S.y + 40, 1, 1], [S.x + S.w - 8, S.y + S.h - 40, -1, -1]].forEach(([bx, by, dx, dy]) => {
      const jx = (br() - 0.5) * 3, jy = (br() - 0.5) * 3;
      c.beginPath(); c.moveTo(bx + jx, by + dy * (54 + bOff) + jy); c.lineTo(bx + jx, by + jy); c.lineTo(bx + dx * (54 + bOff) + jx, by + jy); c.stroke();
    });
    for (let i = 0; i < 4; i++) {
      const sx = S.x + 90 + ((i * 257) % (S.w - 180)) + Math.sin(g.step(t, 12) * 2.2 + i) * 14;
      const sy = (i % 2 ? S.y + 110 : S.y + S.h - 120) + Math.cos(g.step(t, 12) * 2.6 + i * 2) * 12;
      const sz = 10 + 4 * Math.sin(g.step(t, 12) * 5 + i);
      c.fillStyle = g.rgba(i % 2 ? red : ink, 0.35);
      c.beginPath(); c.moveTo(sx, sy - sz); c.lineTo(sx + sz * 0.35, sy - sz * 0.35); c.lineTo(sx + sz, sy); c.lineTo(sx + sz * 0.35, sy + sz * 0.35); c.lineTo(sx, sy + sz); c.lineTo(sx - sz * 0.35, sy + sz * 0.35); c.lineTo(sx - sz, sy); c.lineTo(sx - sz * 0.35, sy - sz * 0.35); c.closePath(); c.fill();
    }
    c.restore();
    lines.forEach((ln, li) => {
      const lw = g.measure(ln, size, 700); let x = left ? S.x + 10 : S.cx - lw / 2; const y = y0 + li * lh;
      ln.split(' ').filter(Boolean).forEach((w) => {
        const ta = 0.08 + (wi / Math.max(1, words.length)) * tIn; wi++;
        const ww = g.measure(w, size, 700);
        if (st >= ta) {
          const dt = st - ta;
          const pop = 1 + 0.22 * (1 - g.clamp(dt / (3 / 24)));
          const bob = Math.sin(g.step(t, 12) * 3.8 + wi * 1.1) * 2.5;
          const rot = (dt < 3 / 24 ? (wi % 2 ? 0.04 : -0.04) * (1 - dt / (3 / 24)) : 0);
          c.save(); c.translate(x + ww / 2, y + bob); c.rotate(rot); c.scale(pop, pop);
          g.text(w, 0, 0, { size, weight: 700, color: ink, align: 'center' }); c.restore();
          boxes[w.replace(/[.,!?।]/g, '')] = boxes[w.replace(/[.,!?।]/g, '')] || { x, y, w: ww, ta };
          lastEnd = [x + ww, y];
        }
        x += ww + g.measure(' ', size, 700);
      });
    });
    const cueHit = g.cue && (g.cue('wrong') || g.cue('mark') || g.cue('study') || g.cue('c'));
    const after = cueHit ? Math.max(0.25, Math.min(cueHit.t, dur - 0.7)) : tIn + 0.2;
    const hand = (pts, k, col, lw, seed) => { // partial rough polyline, re-jittered every 2 frames
      const r = g.rng(seed + boil * 977); const n = Math.max(2, Math.floor(pts.length * g.clamp(k)));
      if (k <= 0) return;
      c.save(); c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath();
      for (let i = 0; i < n; i++) { const [px, py] = pts[i]; const jx = (r() - 0.5) * 3.2, jy = (r() - 0.5) * 3.2; i ? c.lineTo(px + jx, py + jy) : c.moveTo(px + jx, py + jy); }
      c.stroke(); c.restore();
    };
    const key = (w) => w && boxes[String(w).replace(/[.,!?।]/g, '')];
    const cb = key(p.circle);
    if (cb) { // two loose loops, slightly off-axis, like a quick marker circle
      const k = g.prog(t, after, after + 0.5, E.inOutSine);
      const cx = cb.x + cb.w / 2, cy = cb.y + size * 0.05, rx = cb.w / 2 + 34, ry = size * 0.72;
      const pts = []; for (let i = 0; i <= 90; i++) { const u = i / 90, a = -2.4 + u * Math.PI * 2 * 1.18; const d = 1 + 0.07 * u; pts.push([cx + Math.cos(a) * rx * d, cy + Math.sin(a) * ry * d - u * 8]); }
      hand(pts, k, red, 6, 11);
    }
    const ub = key(p.underline);
    if (ub) { const k = g.prog(t, after + 0.2, after + 0.45); const pts = []; for (let i = 0; i <= 24; i++) { const u = i / 24; pts.push([ub.x - 6 + u * (ub.w + 16), ub.y + size * 0.62 + Math.sin(u * 9) * 3]); } hand(pts, k, red, 7, 23); }
    const sb = key(p.strike);
    if (sb) { const k = g.prog(t, after + 0.1, after + 0.4); const pts = []; for (let i = 0; i <= 30; i++) { const u = i / 30; pts.push([sb.x - 10 + u * (sb.w + 20), sb.y + Math.sin(u * 22) * size * 0.16]); } hand(pts, k, red, 6, 37); }
    if (p.note) {
      const tgt = cb || ub || sb || { x: S.cx, y: y0, w: 0 };
      const k = g.prog(t, after + 0.5, after + 0.9);
      const nx = Math.min(S.x + S.w - 120, tgt.x + tgt.w + 90), ny = tgt.y + size * 1.55; // below-right, arrow up to the word
      if (k > 0) {
        const pts = []; for (let i = 0; i <= 20; i++) { const u = i / 20; pts.push([g.lerp(nx - 60, tgt.x + tgt.w * 0.75, u) + Math.sin(u * 3.1) * 24, g.lerp(ny - 36, tgt.y + size * 0.6, u)]); }
        hand(pts, k, red, 5, 51);
        if (k > 0.95) { const [ex, ey] = pts[pts.length - 1]; const [px, py] = pts[pts.length - 4]; const a = Math.atan2(ey - py, ex - px); hand([[ex - 24 * Math.cos(a - 0.5), ey - 24 * Math.sin(a - 0.5)], [ex, ey], [ex - 24 * Math.cos(a + 0.5), ey - 24 * Math.sin(a + 0.5)]], 1, red, 5, 53); }
        g.text(p.note, nx, ny, { size: 70, weight: 700, family: g.HAND, color: red, align: 'center', alpha: k > 0.3 ? 1 : 0 });
      }
    }
    if (p.cursor !== false && st >= tIn * 0.4) { // terminal cursor, blinks 2x/s once typing is done
      const on = st < after || Math.floor(t * 4) % 2 === 0;
      if (on) { c.fillStyle = ink; c.fillRect(lastEnd[0] + 14, lastEnd[1] - size * 0.5, Math.max(5, size * 0.07), size * 0.95); }
    }
  },
});
