/* archive_sketch — red-marker construction drawing on paper, stroke by stroke (12fps boil), labels stamped in.
 * The "rules / structure" explainer: a grid, a wheel, a golden spiral or a step flow.
 * params: { mode: "grid"|"wheel"|"spiral"|"steps", title?: "नियम", items: ["...", ...],
 *           mark?: 4 (index to circle), links?: [[0,4],[4,8]] (wheel), loop?: true (steps: red scribble through all),
 *           curve: points?: [{ x: "२० मि", y: 58 }, ...], ymax?: 100, ylabel?: "...", unit?: "%", start?: "शिकलं",
 *                  review?: true (sawtooth: memory resets at each item, each drop slower; original curve faint),
 *           canvas?: "paper"|"void"|"red" }
 * Cue ids it reacts to (optional): "mark" (circle the marked item now). */
MX.template('archive_sketch', {
  fluid: true,
  init(g, p, dur) {
    const S = g.stage, items = (p.items || []).slice(0, 9), strokes = [], labels = [];
    const mode = p.mode || 'grid';
    const extra = []; // faint ink strokes (reference curve)
    const top = S.y + (p.title ? 110 : 20), bot = S.y + S.h - 10, L = S.x + 10, R = S.x + S.w - 10;
    const seg = (x1, y1, x2, y2, n = 18) => Array.from({ length: n + 1 }, (_, i) => [g.lerp(x1, x2, i / n), g.lerp(y1, y2, i / n)]);
    if (mode === 'grid') {
      const w = R - L, h = Math.min(bot - top, w * 1.15), y0 = top + (bot - top - h) / 2;
      strokes.push(seg(L, y0, R, y0), seg(R, y0, R, y0 + h), seg(R, y0 + h, L, y0 + h), seg(L, y0 + h, L, y0));
      for (let i = 1; i < 3; i++) { strokes.push(seg(L + (w * i) / 3, y0 - 30, L + (w * i) / 3, y0 + h + 30)); strokes.push(seg(L - 30, y0 + (h * i) / 3, R + 30, y0 + (h * i) / 3)); }
      items.forEach((s, i) => labels.push({ s, x: L + w * ((i % 3) + 0.5) / 3, y: y0 + h * (Math.floor(i / 3) + 0.5) / 3, r: Math.min(w, h) / 7 }));
    } else if (mode === 'wheel') {
      const cx = S.cx, cy = (top + bot) / 2, rad = Math.min(R - L, bot - top) * 0.34, n = Math.max(3, items.length);
      const circ = []; for (let i = 0; i <= 64; i++) { const a = -Math.PI / 2 + (i / 64) * Math.PI * 2; circ.push([cx + Math.cos(a) * rad, cy + Math.sin(a) * rad]); }
      strokes.push(circ);
      for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + (i / n) * Math.PI * 2; strokes.push(seg(cx + Math.cos(a) * rad * 0.25, cy + Math.sin(a) * rad * 0.25, cx + Math.cos(a) * rad, cy + Math.sin(a) * rad, 8)); }
      items.forEach((s, i) => { const a = -Math.PI / 2 + ((i + 0.5) / n) * Math.PI * 2; labels.push({ s, x: cx + Math.cos(a) * rad * 1.32, y: cy + Math.sin(a) * rad * 1.22, r: 70, ax: cx + Math.cos(a) * rad * 0.68, ay: cy + Math.sin(a) * rad * 0.68 }); });
      (p.links || []).forEach(([a, b]) => { const A = labels[a], B = labels[b]; if (A && B) strokes.push(seg(A.ax, A.ay, B.ax, B.ay, 14)); });
    } else if (mode === 'spiral') {
      const phi = 1.618; let w = R - L, h = w / phi; const y0 = top + Math.max(0, (bot - top - h) / 2);
      let x = L, y = y0; const sq = [];
      for (let i = 0; i < 6; i++) { // carve squares: left, top, right, bottom, ...
        const s = Math.min(w, h), d = i % 4;
        const q = d === 0 ? [x, y, s] : d === 1 ? [x, y, s] : d === 2 ? [x + w - s, y, s] : [x, y + h - s, s];
        if (d === 0) { x += s; w -= s; } else if (d === 1) { y += s; h -= s; } else if (d === 2) { w -= s; } else { h -= s; }
        sq.push([...q, d]);
      }
      strokes.push(seg(L, y0, R, y0), seg(R, y0, R, y0 + (R - L) / phi), seg(R, y0 + (R - L) / phi, L, y0 + (R - L) / phi), seg(L, y0 + (R - L) / phi, L, y0));
      sq.forEach(([qx, qy, s], i) => {
        if (i) strokes.push(seg(qx, qy, qx + s, qy, 10), seg(qx + s, qy, qx + s, qy + s, 10), seg(qx + s, qy + s, qx, qy + s, 10), seg(qx, qy + s, qx, qy, 10));
        if (items[i] != null) labels.push({ s: items[i], x: qx + s / 2, y: qy + s / 2, r: s / 3 });
      });
      const sp = []; const cen = [[1, 1, Math.PI], [0, 1, 1.5 * Math.PI], [0, 0, 0], [1, 0, 0.5 * Math.PI]];
      sq.forEach(([qx, qy, s, d]) => { const [ox, oy, a0] = cen[d]; for (let i = 0; i <= 16; i++) { const a = a0 + (i / 16) * Math.PI / 2; sp.push([qx + ox * s + Math.cos(a) * s, qy + oy * s + Math.sin(a) * s]); } });
      strokes.push(sp);
    } else if (mode === 'curve') {
      const x0 = L + 70, x1 = R - 10, y0 = bot - 110, y1 = top + 110, ymax = p.ymax || 100;
      strokes.push(seg(x0, y0 + 20, x0, y1 - 30, 14), seg(x0 - 20, y0, x1 + 10, y0, 18)); // axes
      const Y = (v) => y0 - (v / ymax) * (y0 - y1);
      if (!p.review) {
        const pts = (p.points || []).slice(0, 7); const n = pts.length; const xs = pts.map((_, i) => x0 + 80 + (i + 1) * (x1 - x0 - 100) / (n + 0.2));
        const P = [[x0 + 4, Y(ymax)]].concat(pts.map((q, i) => [xs[i], Y(q.y)]));
        const cur = [];
        for (let i = 0; i < P.length - 1; i++) { const [ax, ay] = P[i], [bx, by] = P[i + 1]; for (let k = 0; k < 12; k++) { const u = k / 12, e = 1 - Math.pow(1 - u, 2.2); cur.push([g.lerp(ax, bx, u), g.lerp(ay, by, i === 0 ? e : u)]); } }
        cur.push(P[P.length - 1]); strokes.push(cur);
        if (p.start) labels.push({ s: p.start, x: x0 + 40, y: Y(ymax) + 4, r: 60, left: true, wrap: 400 });
        pts.forEach((q, i) => {
          labels.pointIdx = labels.pointIdx || []; labels.pointIdx.push(labels.length);
          labels.push({ s: String(q.label ?? (q.y + (p.unit ?? '%'))), x: xs[i] + 6, y: Y(q.y) - 52, r: 62, dot: [xs[i], Y(q.y)], rx: 70, ry: 50 });
          labels.push({ s: String(q.x), x: xs[i], y: y0 + 52, r: 68, tick: true, wrap: 170 });
        });
      } else { // review sawtooth
        const rv = items.length ? items : ['१', '२', '३']; const n = rv.length; const span = (x1 - x0 - 40) / (n + 1);
        const ref = []; for (let k = 0; k <= 40; k++) { const u = k / 40; ref.push([x0 + 4 + u * (x1 - x0 - 20), Y(ymax * (0.2 + 0.8 * Math.exp(-u * 9)))]); }
        extra.push(ref);
        const saw = []; let tau = 1.6;
        for (let i = 0; i <= n; i++) {
          const xa = x0 + 4 + i * span, xb = i < n ? xa + span : x1 - 10; const floor = Math.min(0.85, 0.2 + i * 0.17);
          for (let k = 0; k <= 12; k++) { const u = k / 12; saw.push([g.lerp(xa, xb, u), Y(ymax * (floor + (1 - floor) * Math.exp(-u * 3.2 / tau)))]); }
          if (i < n) { saw.push([xb, Y(ymax)]); labels.push({ s: String(rv[i]), x: xb, y: y0 + 52, r: 68, tick: true, wrap: 170 }); }
          tau *= 1.7;
        }
        strokes.push(saw);
      }
      if (p.ylabel) labels.push({ s: p.ylabel, x: x0 - 30, y: y1 - 70, r: 66, left: true, wrap: 700 });
    } else { // steps
      const n = Math.max(1, items.length), gap = 36, bh = Math.min(170, (bot - top - gap * (n - 1)) / n), bw = (R - L) * 0.78;
      items.forEach((s, i) => {
        const y = top + i * (bh + gap), x = S.cx - bw / 2 + (i % 2 ? 40 : -40);
        strokes.push(seg(x, y, x + bw, y, 10), seg(x + bw, y, x + bw, y + bh, 6), seg(x + bw, y + bh, x, y + bh, 10), seg(x, y + bh, x, y, 6));
        labels.push({ s, x: x + bw / 2, y: y + bh / 2, r: bh / 2, wrap: bw - 50, rx: bw / 2 + 26, ry: bh / 2 + 22, box: [x, y, bw, bh] });
        if (i < n - 1) { const ax = S.cx + (i % 2 ? 40 : -40) + bw * 0.42, ny = y + bh + gap; strokes.push(seg(ax, y + bh + 4, ax - (i % 2 ? 80 : -80), ny - 4, 8)); }
      });
      if (p.loop && labels.length > 1) { const lp = []; labels.forEach((lb) => { const [x, y, w, h] = lb.box; for (let k = 0; k <= 8; k++) { const u = k / 8; lp.push([x + w + 34 + Math.sin(u * Math.PI) * 50, y + 10 + u * (h - 20)]); } }); strokes.push(lp); labels.loop = strokes.length - 1; }
    }
    // stroke timing: draw all strokes across ~55% of the scene, length-weighted
    const lens = strokes.map((pts) => pts.reduce((a, q, i) => (i ? a + Math.hypot(q[0] - pts[i - 1][0], q[1] - pts[i - 1][1]) : 0), 0));
    const tot = lens.reduce((a, b) => a + b, 0) || 1, span = Math.min(dur * 0.55, 3.2);
    let acc = 0.15; const times = lens.map((l) => { const a = acc; acc += (l / tot) * span; return [a, acc]; });
    const lt0 = Math.min(dur * 0.3, 1.0);
    labels.forEach((lb, i) => { lb.t = lt0 + (i / Math.max(1, labels.length)) * Math.min(dur * 0.5, 0.45 * labels.length + 0.3); });
    return { strokes, times, labels, mode, extra };
  },
  render(g, t, dur, p, st) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const ink = g.inkOn(p), red = p.canvas === 'red' ? ink : T.accent, boil = Math.floor(t * 12);
    const hand = (pts, k, col, lw, seed) => {
      if (k <= 0) return; const r = g.rng(seed + boil * 613); const n = Math.max(2, Math.ceil(pts.length * g.clamp(k)));
      c.save(); c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath();
      for (let i = 0; i < n; i++) { const jx = (r() - 0.5) * 3, jy = (r() - 0.5) * 3; i ? c.lineTo(pts[i][0] + jx, pts[i][1] + jy) : c.moveTo(pts[i][0] + jx, pts[i][1] + jy); }
      c.stroke(); c.globalAlpha *= 0.3; c.lineWidth = lw * 0.5; c.stroke(); c.restore(); // dry-marker double edge
    };
    if (p.title) g.text(p.title, S.cx, S.y + 30, { size: 72, weight: 800, color: red, alpha: t > 0.05 ? 1 : 0 });
    (st.extra || []).forEach((pts, i) => hand(pts, g.prog(t, 0.1, Math.min(dur * 0.3, 1.2), E.linear), g.rgba(ink, 0.28), 5, 900 + i));
    st.strokes.forEach((pts, i) => { const [a, b] = st.times[i]; const isLoop = st.labels.loop === i; hand(pts, g.prog(t, isLoop ? Math.max(b, dur * 0.72) : a, isLoop ? Math.max(b, dur * 0.72) + 0.7 : b, E.linear), isLoop ? red : red, isLoop ? 8 : 6, 101 + i * 7); });
    st.labels.forEach((lb, i) => {
      const k = t >= lb.t ? 1 : 0; if (!k) return;
      const stamp = 1 + 0.25 * (1 - g.clamp((t - lb.t) / 0.1)); // stamp: lands big, settles in 2-3 frames
      if (lb.dot) { c.fillStyle = red; c.beginPath(); c.arc(lb.dot[0], lb.dot[1], 11, 0, Math.PI * 2); c.fill(); }
      const size = lb.box ? Math.min(58, lb.box[3] * 0.36) : Math.max(34, Math.min(56, lb.r * 0.62));
      c.save(); c.translate(lb.x, lb.y); c.scale(stamp, stamp); c.rotate(((g.hashStr(lb.s) % 7) - 3) * 0.008);
      const lines = g.wrap(String(lb.s), lb.wrap || Math.max(160, lb.r * 2.4), size, 800);
      lines.forEach((ln, li) => g.text(ln, 0, (li - (lines.length - 1) / 2) * size * 1.15, { size, weight: lb.tick ? 700 : 800, color: lb.tick ? g.rgba(ink, 0.75) : ink, align: lb.left ? 'left' : 'center' }));
      c.restore();
    });
    const mi = st.labels.pointIdx && p.mark != null ? st.labels.pointIdx[p.mark] : p.mark; // curve: mark = point index
    if (mi != null && st.labels[mi]) {
      const lb = st.labels[mi]; const q = g.cue && g.cue('mark');
      const t0 = q ? q.t : Math.min(dur - 0.8, (st.labels[st.labels.length - 1] || lb).t + 0.5);
      const k = g.prog(t, t0, t0 + 0.45, E.inOutSine);
      const pts = []; for (let i = 0; i <= 70; i++) { const u = i / 70, a = -2.2 + u * Math.PI * 2.2; const ox = lb.dot ? lb.dot[0] : lb.x, oy = lb.dot ? (lb.dot[1] + lb.y) / 2 : lb.y; pts.push([ox + Math.cos(a) * (lb.rx || lb.r * 1.25) * (1 + u * 0.06), oy + Math.sin(a) * (lb.ry ? lb.ry * 1.6 : lb.r * 0.95) * (1 + u * 0.06)]); }
      hand(pts, k, red, 8, 777);
    }
  },
});
