/* qr_scan — an ILLUSTRATIVE QR-style module grid (real finder squares, timing lines, alignment square; the data
 * modules are a seeded hash, so it is NOT scannable). Pure function of (col, row, size): no state, any size 21..177.
 * params: { mode: "plain"|"bits"|"finders"|"sizes"|"repair", label?, sub?, n?: 25, loss?: 0.3 }
 *   bits    — scan band swaps blocks for 1 (black) / 0 (white) digits, with a legend
 *   finders — the code tilts; the three corner squares pulse as "direction" markers
 *   sizes   — grid grows through real QR sizes 21 -> 177 with a live NxN counter
 *   repair  — torn patches rip out up to `loss` of the area (corners stay intact) with a repair meter */
(function () {
  const INK_M = '#14141C', PAPER = '#FFFFFF';
  const SIZES = [21, 29, 41, 57, 77, 101, 133, 177];
  const dv = (s) => String(s).replace(/\d/g, (d) => '०१२३४५६७८९'[d]);
  const hv = (i, j, N) => { let x = Math.imul(i + 1, 374761393) ^ Math.imul(j + 1, 668265263) ^ Math.imul(N, 1442695041); x = Math.imul(x ^ (x >>> 13), 1274126177); x ^= x >>> 16; return (x >>> 0) / 4294967296; };
  const FIND = (N) => [[0, 0], [N - 7, 0], [0, N - 7]];
  /** 1 = dark module at column i, row j of an N x N code */
  function mod(i, j, N) {
    for (const [ox, oy] of FIND(N)) {
      const a = i - ox, b = j - oy;
      if (a >= 0 && a < 7 && b >= 0 && b < 7) { const r = Math.max(Math.abs(a - 3), Math.abs(b - 3)); return r === 2 ? 0 : 1; }
      if (a >= -1 && a <= 7 && b >= -1 && b <= 7) return 0; // separator
    }
    if (j === 6 && i > 7 && i < N - 8) return i % 2 === 0 ? 1 : 0; // timing
    if (i === 6 && j > 7 && j < N - 8) return j % 2 === 0 ? 1 : 0;
    if (N >= 25) { const a = i - (N - 7), b = j - (N - 7); if (Math.abs(a) <= 2 && Math.abs(b) <= 2) return Math.max(Math.abs(a), Math.abs(b)) === 1 ? 0 : 1; }
    return hv(i, j, N) < 0.5 ? 1 : 0;
  }
  // torn patches as fractions of the symbol side: [x, y, w, h]; all stay clear of the three finder corners
  const PATCHES = [[0.42, 0.08, 0.16, 0.14], [0.55, 0.35, 0.2, 0.18], [0.12, 0.42, 0.18, 0.16], [0.4, 0.55, 0.22, 0.2], [0.68, 0.62, 0.14, 0.14], [0.34, 0.8, 0.2, 0.12]];
  const PATCH_AREA = PATCHES.reduce((a, q) => a + q[2] * q[3], 0);

  MX.template('qr_scan', {
    fluid: true,
    render(g, t, dur, p) {
      const { ctx: c, stage: S, theme: T, E } = g;
      const sc = Math.min(1, S.h / 860), mode = p.mode || 'plain';
      let N = p.n || 25;
      if (mode === 'sizes') { const ks = g.prog(t, 0.5, Math.max(1.5, dur - 1.2), E.inOutCubic); N = SIZES[Math.min(SIZES.length - 1, Math.floor(ks * SIZES.length))]; }
      const side = Math.min(S.w - 80, S.h - (mode === 'repair' ? 470 : 250) * sc), cell = side / N; // repair needs room for the meter
      const cx = S.cx, cy = S.y + 30 * sc + side / 2, x0 = cx - side / 2, y0 = cy - side / 2;
      const rv = g.prog(t, 0.05, 0.9, E.outCubic);
      c.save();
      if (mode === 'finders') { const kk = g.prog(t, 1.0, 1.8, E.outCubic); c.translate(cx, cy); c.rotate(Math.sin(t * 1.7) * 0.2 * kk); c.translate(-cx, -cy); }
      // paper card + drop shadow
      c.save(); c.shadowColor = 'rgba(0,0,0,0.28)'; c.shadowBlur = 40; c.shadowOffsetY = 14; c.fillStyle = PAPER;
      c.beginPath(); c.roundRect(x0 - 26, y0 - 26, side + 52, side + 52, 30); c.fill(); c.restore();
      // modules in one path (31k rects at 177x177 is still cheap)
      c.fillStyle = INK_M; c.beginPath();
      for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
        if (!mod(i, j, N)) continue;
        const m = Math.max(0, Math.min(1, rv * 1.6 - ((i + j) / (2 * N)) * 0.9)); if (m <= 0) continue;
        const s = cell * m; c.rect(x0 + i * cell + (cell - s) / 2, y0 + j * cell + (cell - s) / 2, s, s);
      }
      c.fill();
      if (mode === 'bits') {
        const kb = g.prog(t, 0.9, dur - 0.3, E.linear), row = Math.floor(kb * (N + 4)) - 2;
        c.save(); c.fillStyle = g.rgba(T.accent, 0.2); c.fillRect(x0 - 10, y0 + (row - 1) * cell, side + 20, cell * 3);
        c.font = `800 ${Math.max(8, cell * 0.78)}px 'IBM Plex Mono', monospace`; c.textAlign = 'center'; c.textBaseline = 'middle';
        for (let j = Math.max(0, row - 1); j <= Math.min(N - 1, row + 1); j++) for (let i = 0; i < N; i++) {
          const on = mod(i, j, N), px = x0 + i * cell + cell / 2, py = y0 + j * cell + cell / 2;
          c.fillStyle = on ? INK_M : PAPER; c.fillRect(x0 + i * cell, y0 + j * cell, cell, cell);
          c.fillStyle = on ? '#FFFFFF' : T.accent; c.fillText(on ? '1' : '0', px, py + 1);
        }
        c.restore();
      }
      if (mode === 'finders') {
        const kf = g.prog(t, 0.9, 1.5, E.outBack);
        FIND(N).forEach(([ox, oy], n) => {
          const pulse = 1 + 0.06 * Math.sin(t * 6 + n * 2), w = 7 * cell * pulse, px = x0 + ox * cell + 3.5 * cell - w / 2, py = y0 + oy * cell + 3.5 * cell - w / 2;
          c.save(); c.globalAlpha = Math.min(1, kf); c.lineWidth = Math.max(5, cell * 0.5); c.strokeStyle = T.accent; c.shadowColor = T.accent; c.shadowBlur = 24; c.strokeRect(px, py, w, w);
          c.fillStyle = T.accent; c.beginPath(); c.arc(px + w / 2, py - 34 * sc, 22 * sc, 0, Math.PI * 2); c.fill(); c.restore();
          g.text(String(n + 1), px + w / 2, py - 34 * sc, { size: Math.round(30 * sc), weight: 800, color: '#FFFFFF', maxWidth: 60 });
        });
      }
      if (mode === 'repair') {
        const loss = p.loss ?? 0.3, f = Math.sqrt(loss / PATCH_AREA);
        PATCHES.forEach((q, n) => {
          const kp = g.prog(t, 0.9 + n * 0.32, 1.25 + n * 0.32, E.outBack); if (kp <= 0) return;
          const w = q[2] * f * side, h = q[3] * f * side, px = x0 + q[0] * side, py = y0 + q[1] * side;
          c.save(); c.translate(px + w / 2, py + h / 2); c.scale(kp, kp); c.translate(-w / 2, -h / 2);
          c.beginPath();
          for (let s = 0; s <= 12; s++) { const u = s / 12; c.lineTo(u * w, (n % 2 ? 0 : 3) + (s % 2 ? 7 : -5)); }
          for (let s = 1; s <= 8; s++) c.lineTo(w + (s % 2 ? 6 : -4), (s / 8) * h);
          for (let s = 11; s >= 0; s--) c.lineTo((s / 12) * w, h + (s % 2 ? 6 : -6));
          for (let s = 7; s >= 1; s--) c.lineTo(s % 2 ? -5 : 4, (s / 8) * h);
          c.closePath(); c.fillStyle = T.bg; c.shadowColor = 'rgba(0,0,0,0.35)'; c.shadowBlur = 14; c.fill(); c.shadowBlur = 0;
          c.setLineDash([12, 9]); c.lineWidth = 4; c.strokeStyle = T.accent; c.stroke(); c.restore();
        });
      }
      c.restore();
      // text under the code
      let ty = y0 + side + (mode === 'finders' ? 150 : 100) * sc; // tilted card swings its corners lower
      if (mode === 'sizes') g.text(`${dv(N)}×${dv(N)}`, S.cx, ty, { size: Math.round(96 * sc), weight: 800, color: T.accent, family: g.HAND, maxWidth: S.w });
      else if (p.label) g.text(p.label, S.cx, ty, { size: Math.round(66 * sc), weight: 800, color: T.accent, alpha: g.prog(t, 0.5, 0.9), maxWidth: S.w - 20 });
      ty += 86 * sc;
      if (mode === 'bits') {
        const lg = g.prog(t, 0.8, 1.2); c.save(); c.globalAlpha = lg;
        c.fillStyle = INK_M; c.fillRect(S.cx - 330 * sc, ty - 22 * sc, 40 * sc, 40 * sc);
        c.lineWidth = 4; c.strokeStyle = INK_M; c.strokeRect(S.cx + 40 * sc, ty - 22 * sc, 40 * sc, 40 * sc); c.restore();
        g.text('काळा = 1', S.cx - 170 * sc, ty, { size: Math.round(46 * sc), weight: 800, alpha: lg, maxWidth: 260 * sc });
        g.text('पांढरा = 0', S.cx + 230 * sc, ty, { size: Math.round(46 * sc), weight: 800, alpha: lg, maxWidth: 260 * sc });
      } else if (mode === 'repair') {
        const loss = p.loss ?? 0.3, shown = Math.min(PATCHES.length, Math.max(0, (t - 0.9) / 0.32)), part = PATCHES.slice(0, Math.floor(shown)).reduce((a, q) => a + q[2] * q[3], 0) / PATCH_AREA;
        const bw = Math.min(S.w - 160, 700 * sc), bx = S.cx - bw / 2;
        c.save(); c.fillStyle = g.rgba(T.muted, 0.25); c.beginPath(); c.roundRect(bx, ty - 16 * sc, bw, 32 * sc, 16 * sc); c.fill();
        c.fillStyle = T.good; c.beginPath(); c.roundRect(bx, ty - 16 * sc, Math.max(24 * sc, bw * part), 32 * sc, 16 * sc); c.fill(); c.restore();
        g.text(`${dv(Math.round(loss * part * 100))}% नुकसान`, S.cx, ty + 64 * sc, { size: Math.round(48 * sc), weight: 800, color: T.good, maxWidth: S.w - 20 });
        if (shown >= PATCHES.length) g.text('तरीही स्कॅन होतो ✓', S.cx, ty + 130 * sc, { size: Math.round(46 * sc), weight: 800, alpha: g.prog(t, 0.9 + PATCHES.length * 0.32, 0.9 + PATCHES.length * 0.32 + 0.4), maxWidth: S.w - 20 });
      }
      if (p.sub && mode !== 'repair') g.text(p.sub, S.cx, ty, { size: Math.round(44 * sc), weight: 700, color: T.muted, alpha: g.prog(t, 0.9, 1.3), maxWidth: S.w - 20 });
      else if (p.sub) g.text(p.sub, S.cx, ty + 196 * sc, { size: Math.round(40 * sc), weight: 700, color: T.muted, alpha: g.prog(t, 0.9, 1.3), maxWidth: S.w - 20 });
    },
  });
})();
