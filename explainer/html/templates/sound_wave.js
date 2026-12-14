/* sound_wave — voice-AI pipeline pictures, cartoon look. Pure function of time, seeded.
 * params: { mode?: "wave"|"samples"|"spectrogram"|"reverse"|"tokens",
 *           label?, caption?, count_to?: 16000, devanagari?: true,
 *           slices?: "२५ ms", rows_label?: "८० Mel पट्टे", vocoder?: "वोकोडर", next?: "?", chips?: 18 } */
MX.template('sound_wave', {
  init(g) {
    const r = g.rng(2024);
    const sines = [];
    for (let i = 0; i < 6; i++) sines.push({ f: 1.3 + i * 1.7 + r() * 0.8, a: 1 / (1 + i * 0.7), ph: r() * 6.28, sp: 0.6 + r() * 0.9 });
    const heat = [];
    for (let i = 0; i < 40; i++) heat.push(r());
    const chips = [];
    for (let i = 0; i < 40; i++) chips.push(Math.floor(r() * 90) + 10);
    return { sines, heat, chips };
  },
  render(g, t, dur, p, st) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const mode = p.mode || 'wave';
    const dig = p.devanagari === false ? (n) => String(n) : (n) => String(n).replace(/\d/g, (d) => '०१२३४५६७८९'[d]);
    const PAL = [T.primary, T.accent, T.good, '#E0457B', '#8A5CF6', '#14B8C4'];
    const X0 = S.x + 10, W = S.w - 20;
    const kIn = g.prog(t, 0, 0.25, E.outCubic);
    // speech-like envelope: syllable bursts
    const env = (u) => 0.25 + 0.75 * Math.pow(Math.abs(Math.sin(u * 5.2 + 0.4)) * (0.6 + 0.4 * Math.sin(u * 13 + 1)), 0.8);
    const wv = (u, tt) => {
      let s = 0;
      for (const q of st.sines) s += q.a * Math.sin(u * q.f * 6.283 * 1.6 + q.ph + tt * q.sp * 3);
      return (s / 2.2) * env(u);
    };
    const panel = (x, y, w, h) => { g.sketchRect(x, y, w, h, 18, '#FAFCFF', g.ink, 5); };
    const wavePath = (x, y, w, h, k, tt, col, lw) => {
      const n = 120; c.save(); c.beginPath(); c.rect(x, y - 4, w * k + 1, h + 8); c.clip();
      c.beginPath();
      for (let i = 0; i <= n; i++) { const u = i / n, px = x + u * w, py = y + h / 2 - wv(u, tt) * h * 0.46; i ? c.lineTo(px, py) : c.moveTo(px, py); }
      c.strokeStyle = col; c.lineWidth = lw; c.lineJoin = 'round'; c.lineCap = 'round'; c.stroke(); c.restore();
    };
    const axis = (x, y, w, h) => { c.save(); c.strokeStyle = '#C9D2E6'; c.lineWidth = 3; c.setLineDash([10, 10]); c.beginPath(); c.moveTo(x + 12, y + h / 2); c.lineTo(x + w - 12, y + h / 2); c.stroke(); c.restore(); };
    const heatCol = (v) => { // blue -> green -> yellow -> red
      const st2 = [[0.0, [60, 90, 220]], [0.35, [40, 190, 170]], [0.6, [250, 220, 60]], [1, [235, 70, 50]]];
      for (let i = 1; i < st2.length; i++) if (v <= st2[i][0]) { const a = st2[i - 1], b = st2[i], f = (v - a[0]) / (b[0] - a[0]); return `rgb(${a[1].map((q, j) => Math.round(q + (b[1][j] - q) * f)).join(',')})`; }
      return 'rgb(235,70,50)';
    };
    // heat value at column u (0..1), row v (0..1, 0 = bottom)
    const heatAt = (u, v, cols) => {
      const ci = Math.floor(u * cols), e = env((ci + 0.5) / cols);
      const f0 = 0.12 + 0.1 * st.heat[ci % 40], f = [1, 2, 3, 4].map((m) => Math.exp(-Math.pow((v - f0 * m - 0.04 * Math.sin(ci * 0.7)) * 14, 2)) / m);
      const s = f.reduce((a, b) => a + b, 0) * e + 0.12 * st.heat[(ci * 7 + Math.floor(v * 20)) % 40];
      return Math.min(1, s * 1.05);
    };
    const drawHeat = (x, y, w, h, cols, rows, k) => {
      const cw = w / cols, rh = h / rows;
      for (let i = 0; i < cols; i++) {
        const ck = g.clamp(k * cols - i, 0, 1); if (ck <= 0) break;
        for (let j = 0; j < rows; j++) {
          c.fillStyle = heatCol(heatAt((i + 0.5) / cols, 1 - (j + 0.5) / rows, cols));
          c.globalAlpha = ck; c.fillRect(x + i * cw, y + j * rh, cw + 0.8, rh + 0.8);
        }
      }
      c.globalAlpha = 1; g.sketchRect(x - 3, y - 3, w + 6, h + 6, 8, null, g.ink, 5);
    };
    const tag = (txt, x, y, size, col, k = 1, align = 'center') => g.text(txt, x, y, { size, weight: 800, family: g.HAND, color: col, alpha: k, align, maxWidth: W });
    const bottomTexts = (y) => {
      if (p.label) {
        const kt = g.prog(t, 0.6, 1.1, E.outBack), w2 = Math.min(S.w, g.measure(p.label, 50, 800) + 50);
        g.highlight(S.cx - w2 / 2, y, w2, 70, kt);
        g.text(p.label, S.cx, y + 36, { size: 50, weight: 800, alpha: kt, maxWidth: S.w - 40 }); y += 90;
      }
      if (p.caption) {
        const kc = g.prog(t, 1.0, 1.5, E.outCubic);
        g.text(p.caption, S.cx, y + 30, { size: 36, weight: 700, color: T.muted, alpha: kc, maxWidth: S.w - 30 });
      }
    };
    c.save(); c.globalAlpha *= kIn;
    const grow = g.prog(t, 0.05, Math.min(1.6, dur * 0.4), E.inOutCubic);

    if (mode === 'wave') {
      const h = 520, y0 = S.y + 20;
      panel(X0, y0, W, h); axis(X0, y0, W, h);
      // ripples from a speaker dot
      for (let i = 0; i < 3; i++) { const ph = ((t * 0.7 + i / 3) % 1); c.save(); c.globalAlpha *= (1 - ph) * 0.5; g.circle(X0 + 70, y0 + h / 2, 20 + ph * 90, null, T.accent, 5); c.restore(); }
      wavePath(X0 + 20, y0 + 20, W - 40, h - 40, grow, t, T.primary, 10);
      tag('हवेची थरथर', X0 + 30, y0 - 26, 40, T.muted, 1, 'left'); tag('वेळ →', X0 + W - 20, y0 + h + 34, 36, T.muted, 1, 'right');
      bottomTexts(y0 + h + 70);
    } else if (mode === 'samples') {
      const h = 470, y0 = S.y + 20, nS = 22;
      panel(X0, y0, W, h); axis(X0, y0, W, h);
      wavePath(X0 + 20, y0 + 20, W - 40, h - 40, 1, t * 0.3, 'rgba(47,107,255,0.35)', 8);
      const cx0 = X0 + 20, cw = W - 40, ch = h - 40;
      for (let i = 0; i < nS; i++) {
        const u = (i + 0.5) / nS, k = g.prog(t, 0.3 + i * 0.09, 0.55 + i * 0.09, E.outBack); if (k <= 0) continue;
        const px = cx0 + u * cw, py = y0 + 20 + ch / 2 - wv(u, t * 0.3) * ch * 0.46;
        c.save(); c.globalAlpha *= Math.min(1, k); g.line(px, py, px, y0 + 20 + ch / 2, T.accent, 3);
        g.circle(px, py, 13 * k, T.accent, g.ink, 3); c.restore();
      }
      // numbers
      const to = p.count_to == null ? 16000 : p.count_to;
      const cnt = Math.round(to * g.prog(t, 0.3, Math.max(1.5, dur - 1.2), E.inOutCubic));
      const by = y0 + h + 40;
      g.text(dig(g.fmt(cnt)), S.cx, by + 90, { size: 190, weight: 800, family: g.HAND, color: T.accent, maxWidth: W });
      g.text('आकडे', S.cx, by + 215, { size: 52, weight: 800, color: T.ink, maxWidth: W });
      bottomTexts(by + 250);
    } else if (mode === 'spectrogram') {
      const y0 = S.y + 10, hw = 190;
      panel(X0, y0, W, hw); axis(X0, y0, W, hw);
      wavePath(X0 + 16, y0 + 10, W - 32, hw - 20, 1, 0, T.primary, 7);
      const nCols = 30, kb = g.prog(t, 0.4, Math.max(2, dur * 0.6), E.inOutCubic);
      // slice lines
      c.save(); c.strokeStyle = T.accent; c.lineWidth = 3;
      for (let i = 1; i < nCols; i++) { if (i / nCols > kb) break; const px = X0 + 16 + (i / nCols) * (W - 32); c.globalAlpha = 0.8; c.beginPath(); c.moveTo(px, y0 + 8); c.lineTo(px, y0 + hw - 8); c.stroke(); }
      c.restore();
      if (p.slices) tag(p.slices, X0 + W / 2, y0 + hw + 38, 42, T.accent, g.prog(t, 0.4, 0.9, E.outBack));
      // arrow down
      g.arrow(S.cx, y0 + hw + 70, S.cx, y0 + hw + 130, g.ink, 6, g.prog(t, 0.6, 1.0, E.outCubic));
      const hy = y0 + hw + 150, hh = 450;
      drawHeat(X0, hy, W, hh, nCols, 16, kb);
      if (p.rows_label) tag(p.rows_label, X0, hy + hh + 40, 40, T.primary, g.prog(t, 1.0, 1.5, E.outBack), 'left');
      tag('वेळ →', X0 + W, hy + hh + 40, 36, T.muted, 1, 'right');
      bottomTexts(hy + hh + 80);
    } else if (mode === 'reverse') {
      const bw = 640, bx = S.cx - bw / 2, y0 = S.y + 5;
      const k1 = g.prog(t, 0.05, 0.5, E.outBack);
      c.save(); c.globalAlpha *= k1; drawHeat(bx, y0, bw, 190, 24, 12, 1); c.restore();
      tag('चित्र', bx - 20, y0 + 95, 40, T.muted, k1, 'right');
      // vocoder brush
      const k2 = g.prog(t, 0.6, 1.1, E.outBack), ay = y0 + 215;
      g.arrow(S.cx - 150, ay + 5, S.cx - 150, ay + 105, T.accent, 9, g.prog(t, 0.6, 1.1, E.outCubic), 24);
      const vw = 300;
      c.save(); c.globalAlpha *= k2; g.sketchRect(S.cx - 100, ay + 18, vw - 100 + 120, 78, 20, '#FFF1D6', g.ink, 5);
      g.icon('tool', S.cx - 60, ay + 57, 46, T.accent);
      g.text(p.vocoder || 'वोकोडर', S.cx + 70, ay + 58, { size: 42, weight: 800, family: g.HAND, color: T.accent, maxWidth: 190 }); c.restore();
      const wy = ay + 130, k3 = g.prog(t, 1.2, 2.6, E.inOutCubic);
      panel(bx, wy, bw, 190); axis(bx, wy, bw, 190);
      wavePath(bx + 14, wy + 10, bw - 28, 170, k3, t, T.primary, 8);
      tag('आवाज', bx - 20, wy + 95, 40, T.muted, g.prog(t, 1.2, 1.6, E.outCubic), 'right');
      // speaker
      const k4 = g.prog(t, 2.4, 3.0, E.outBack), sy = wy + 270, sp = 1 + 0.06 * Math.sin(t * 10) * k4;
      c.save(); c.translate(S.cx - 60, sy); c.scale(k4 * sp, k4 * sp);
      g.sketchPath([[-50, -22], [-18, -22], [22, -58], [22, 58], [-18, 22], [-50, 22]], true, g.ink, 6, T.primary);
      for (let i = 0; i < 3; i++) { c.beginPath(); c.arc(30, 0, 30 + i * 26, -0.9, 0.9); c.strokeStyle = T.good; c.lineWidth = 8; c.lineCap = 'round'; c.globalAlpha = 0.5 + 0.5 * Math.sin(t * 8 - i * 1.3) ** 2; c.stroke(); }
      c.restore();
      bottomTexts(sy + 90);
    } else { // tokens
      const hw = 210, y0 = S.y + 10;
      panel(X0, y0, W, hw); axis(X0, y0, W, hw);
      wavePath(X0 + 16, y0 + 10, W - 32, hw - 20, 1, 0, T.primary, 7);
      const cols = 6, rows = 3, cwd = 128, gap = 18, tot = cols * cwd + (cols - 1) * gap, cx0 = S.cx - tot / 2;
      const cy0 = y0 + hw + 90, rh = 100, nC = Math.min(cols * rows - 1, p.chips || 17);
      g.arrow(S.cx, y0 + hw + 14, S.cx, y0 + hw + 70, g.ink, 6, g.prog(t, 0.3, 0.7, E.outCubic));
      tag('ऑडिओ टोकन', S.cx + 190, y0 + hw + 42, 38, T.muted, g.prog(t, 0.4, 0.9, E.outBack));
      for (let i = 0; i < nC; i++) {
        const k = g.prog(t, 0.5 + i * 0.14, 0.8 + i * 0.14, E.outBack); if (k <= 0) continue;
        const x = cx0 + (i % cols) * (cwd + gap), y = cy0 + Math.floor(i / cols) * (rh + gap), col = PAL[st.chips[i] % PAL.length];
        c.save(); c.translate(x + cwd / 2, y + rh / 2); c.scale(k, k); c.translate(-cwd / 2, -rh / 2);
        g.sketchRect(0, 0, cwd, rh, 18, g.mix ? g.mix(col, '#FFFFFF', 0.72) : '#EEF', g.ink, 4);
        g.text('#' + dig(st.chips[i]), cwd / 2, rh / 2 + 2, { size: 44, weight: 800, family: g.HAND, color: col }); c.restore();
      }
      // next chip being predicted
      const ni = nC, nx = cx0 + (ni % cols) * (cwd + gap), ny = cy0 + Math.floor(ni / cols) * (rh + gap);
      const kn = g.prog(t, 0.6 + nC * 0.14, 0.9 + nC * 0.14, E.outBack), pl = 0.5 + 0.5 * Math.sin(t * 6);
      if (kn > 0) {
        c.save(); c.globalAlpha *= kn; c.setLineDash([14, 10]); c.lineWidth = 6; c.strokeStyle = T.accent; c.beginPath(); c.roundRect(nx, ny, cwd, rh, 18);
        c.fillStyle = g.rgba(T.accent, 0.12 + 0.18 * pl); c.fill(); c.stroke(); c.setLineDash([]);
        g.text(p.next || '?', nx + cwd / 2, ny + rh / 2, { size: 64, weight: 800, family: g.HAND, color: T.accent }); c.restore();
      }
      bottomTexts(cy0 + rows * (rh + gap) + 10);
    }
    c.restore();
  },
});
