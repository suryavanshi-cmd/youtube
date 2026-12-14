/* denoise_steps — a cartoon picture on a per-pixel noise grid: picture -> noise (forward), noise -> picture (reverse),
 * or 3 panels with different seeds -> different pictures.
 * params: { mode?: "forward"|"reverse"|"seeds", picture?: "house"|"cat"|"stars", pictures?: [..3],
 *           steps_from?: 1000, steps_to?: 0, label?: "मजकूर", latent?: true }  (pure function of time, seeded) */
MX.template('denoise_steps', {
  init(g) {
    const N = 64, out = {};
    const draw = {
      house(x) {
        x.fillStyle = '#BFE6FF'; x.fillRect(0, 0, N, N);
        x.fillStyle = '#FFC83D'; x.beginPath(); x.arc(50, 12, 7, 0, 7); x.fill();
        x.fillStyle = '#5CC97A'; x.fillRect(0, 46, N, 18);
        x.fillStyle = '#FFB27A'; x.fillRect(10, 27, 28, 21);
        x.fillStyle = '#E8453C'; x.beginPath(); x.moveTo(6, 28); x.lineTo(24, 11); x.lineTo(42, 28); x.fill();
        x.fillStyle = '#7A4A25'; x.fillRect(21, 36, 8, 12);
        x.fillStyle = '#FFFFFF'; x.fillRect(12, 31, 6, 6); x.fillRect(31, 31, 6, 6);
        x.fillStyle = '#7A4A25'; x.fillRect(52, 34, 4, 14);
        x.fillStyle = '#1F9E55'; x.beginPath(); x.arc(54, 30, 9, 0, 7); x.fill();
      },
      cat(x) {
        x.fillStyle = '#FFF3C4'; x.fillRect(0, 0, N, N);
        x.fillStyle = '#FF9A3D';
        x.beginPath(); x.moveTo(10, 28); x.lineTo(13, 6); x.lineTo(27, 18); x.fill();
        x.beginPath(); x.moveTo(54, 28); x.lineTo(51, 6); x.lineTo(37, 18); x.fill();
        x.beginPath(); x.ellipse(32, 36, 24, 20, 0, 0, 7); x.fill();
        x.fillStyle = '#FFFFFF'; x.beginPath(); x.ellipse(24, 32, 5, 6, 0, 0, 7); x.ellipse(40, 32, 5, 6, 0, 0, 7); x.fill();
        x.fillStyle = '#1D1D24'; x.beginPath(); x.arc(25, 33, 2.6, 0, 7); x.arc(41, 33, 2.6, 0, 7); x.fill();
        x.fillStyle = '#FF6B8B'; x.beginPath(); x.moveTo(29, 41); x.lineTo(35, 41); x.lineTo(32, 45); x.fill();
        x.strokeStyle = '#1D1D24'; x.lineWidth = 1.2; x.beginPath();
        x.moveTo(8, 40); x.lineTo(22, 43); x.moveTo(8, 47); x.lineTo(22, 46); x.moveTo(56, 40); x.lineTo(42, 43); x.moveTo(56, 47); x.lineTo(42, 46); x.stroke();
      },
      stars(x) {
        x.fillStyle = '#1E2A5E'; x.fillRect(0, 0, N, N);
        x.fillStyle = '#FFE066'; x.beginPath(); x.arc(46, 18, 9, 0, 7); x.fill();
        x.fillStyle = '#1E2A5E'; x.beginPath(); x.arc(50, 15, 8, 0, 7); x.fill();
        x.fillStyle = '#FFFFFF';
        [[10, 10, 3], [24, 24, 2], [14, 38, 3], [34, 8, 2], [30, 44, 3], [54, 40, 2], [8, 54, 2], [46, 56, 3]].forEach(([sx, sy, r]) => {
          x.beginPath(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 - Math.PI / 2, rr = i % 2 ? r * 0.45 : r * 1.6; x.lineTo(sx + Math.cos(a) * rr, sy + Math.sin(a) * rr); } x.fill();
        });
        x.fillStyle = '#2E9E5B'; x.fillRect(0, 58, N, 6);
      },
    };
    Object.keys(draw).forEach((k) => {
      const cv = document.createElement('canvas'); cv.width = cv.height = N; const x = cv.getContext('2d');
      draw[k](x); out[k] = x.getImageData(0, 0, N, N).data;
    });
    return { N, pics: out };
  },
  render(g, t, dur, p, st) {
    const { ctx: c, stage: S, theme: T, E } = g; const { N, pics } = st;
    const mode = p.mode || 'reverse';
    const dev = (n) => String(n).replace(/\d/g, (d) => '०१२३४५६७८९'[d]);
    const hash = (a) => { a = (a ^ 61) ^ (a >>> 16); a = Math.imul(a, 9); a ^= a >>> 4; a = Math.imul(a, 0x27d4eb2d); a ^= a >>> 15; return (a >>> 0) / 4294967296; };
    const frame = Math.floor(t * 10);
    // draw one grid: data = pic pixels, lvl = 0 (clean) .. 1 (noise)
    const grid = (data, x0, y0, size, lvl, seed) => {
      const cell = size / N;
      for (let i = 0; i < N * N; i++) {
        const n = hash(i * 977 + seed * 131071 + frame * 7919) * 255, o = i * 4, a = lvl;
        const r = data[o] * (1 - a) + n * a, gg = data[o + 1] * (1 - a) + n * a, b = data[o + 2] * (1 - a) + n * a;
        c.fillStyle = `rgb(${r | 0},${gg | 0},${b | 0})`;
        c.fillRect(x0 + (i % N) * cell, y0 + Math.floor(i / N) * cell, cell + 0.7, cell + 0.7);
      }
      g.sketchRect(x0 - 6, y0 - 6, size + 12, size + 12, 8, null, g.ink, 6);
    };
    const kIn = g.prog(t, 0, 0.25, E.outCubic);
    c.save(); c.globalAlpha *= kIn;

    if (mode === 'seeds') {
      const names = p.pictures || ['house', 'cat', 'stars'];
      const w = 270, gap = (S.w - 3 * w) / 2, y0 = S.y + 150;
      names.slice(0, 3).forEach((nm, i) => {
        const x0 = S.x + i * (w + gap);
        const lvl = 1 - g.prog(t, 0.5 + i * 0.7, 1.9 + i * 0.7, E.inOutCubic);
        const pop = g.prog(t, 0.1 + i * 0.15, 0.5 + i * 0.15, E.outBack);
        c.save(); c.translate(x0 + w / 2, y0 + w / 2); c.scale(pop, pop); c.translate(-(x0 + w / 2), -(y0 + w / 2));
        grid(pics[nm] || pics.house, x0, y0, w, lvl, i + 1);
        c.restore();
        const lb = 'सीड ' + dev(i + 1);
        g.text(lb, x0 + w / 2, y0 - 50, { size: 44, weight: 800, family: g.HAND, color: [T.primary, T.accent, T.good][i], alpha: pop });
        const kk = g.prog(t, 1.9 + i * 0.7, 2.4 + i * 0.7, E.outBack);
        g.arrow ? null : null;
        g.text('✓', x0 + w / 2, y0 + w + 52, { size: 54, weight: 800, color: T.good, alpha: kk });
      });
      if (p.label) {
        const kt = g.prog(t, 3.2, 3.7, E.outBack), w2 = Math.min(S.w, g.measure(p.label, 52, 800) + 50);
        g.highlight(S.cx - w2 / 2, y0 + w + 110, w2, 72, kt);
        g.text(p.label, S.cx, y0 + w + 147, { size: 52, weight: 800, alpha: kt, maxWidth: S.w - 40 });
      }
      c.restore(); return;
    }

    const size = p.latent ? 470 : 560, x0 = S.cx - size / 2, y0 = S.y + 50;
    const pk = g.prog(t, 0.2, Math.min(5, Math.max(1.5, dur - 0.8)), E.inOutCubic);
    const lvl = mode === 'forward' ? pk : 1 - pk;
    const pop = g.prog(t, 0, 0.4, E.outBack);
    c.save(); c.translate(S.cx, y0 + size / 2); c.scale(pop, pop); c.translate(-S.cx, -(y0 + size / 2));
    grid(pics[p.picture || 'house'] || pics.house, x0, y0, size, lvl, 7);
    c.restore();
    // end tags
    const l1 = mode === 'forward' ? 'चित्र' : 'खरखर', l2 = mode === 'forward' ? 'खरखर' : 'चित्र';
    g.text(l1, x0 + 10, y0 - 34, { size: 40, weight: 800, family: g.HAND, align: 'left', color: T.muted });
    g.text(l2, x0 + size - 10, y0 - 34, { size: 40, weight: 800, family: g.HAND, align: 'right', color: T.accent });
    let by = y0 + size + 40;
    if (p.steps_from != null && p.steps_to != null) {
      const v = Math.round(g.lerp(p.steps_from, p.steps_to, pk));
      const bw = size, bh = 22;
      g.rrect(x0, by, bw, bh, 11, '#EEF1FA', g.ink, 4);
      g.rrect(x0 + 3, by + 3, Math.max(8, (bw - 6) * pk), bh - 6, 8, T.primary);
      g.text('पायरी ' + dev(v), S.cx, by + 76, { size: 60, weight: 800, family: g.HAND, color: T.ink, maxWidth: S.w });
      by += 130;
    }
    if (p.label) {
      const kt = g.prog(t, 0.8, 1.3, E.outBack), w2 = Math.min(S.w, g.measure(p.label, 48, 800) + 50);
      g.highlight(S.cx - w2 / 2, by - 4, w2, 68, kt);
      g.text(p.label, S.cx, by + 32, { size: 48, weight: 800, alpha: kt, maxWidth: S.w - 40 });
      by += 90;
    }
    if (p.latent) {
      const ky = g.prog(t, 1.2, 2.0, E.outCubic);
      const ty = Math.max(by + 20, y0 + size + 130), s = 110;
      const xs = [S.cx - 340, S.cx - s / 2 + 0, S.cx + 340 - s];
      c.save(); c.globalAlpha *= ky;
      const full = pics[p.picture || 'house'] || pics.house;
      // small big-picture, latent 8x8, decoded picture
      const mini = (x, y, sz, nn, lv) => { const cl = sz / nn, step = N / nn; for (let j = 0; j < nn; j++) for (let i = 0; i < nn; i++) { const o = ((Math.floor(j * step + step / 2)) * N + Math.floor(i * step + step / 2)) * 4; c.fillStyle = `rgb(${full[o]},${full[o + 1]},${full[o + 2]})`; c.fillRect(x + i * cl, y + j * cl, cl + 0.6, cl + 0.6); } g.sketchRect(x - 4, y - 4, sz + 8, sz + 8, 6, null, g.ink, 5); };
      mini(xs[0] - 40, ty, 150, 32);
      mini(xs[1] + 5, ty + 25, 100, 8);
      mini(xs[2] - 30, ty, 150, 32);
      g.arrow(xs[0] + 125, ty + 75, xs[1] - 15, ty + 75, T.primary, 8);
      g.arrow(xs[1] + 125, ty + 75, xs[2] - 70, ty + 75, T.accent, 8);
      g.text('एन्कोडर', (xs[0] + xs[1]) / 2 + 55, ty + 20, { size: 30, weight: 800, color: T.primary, maxWidth: 160 });
      g.text('डीकोडर', (xs[1] + xs[2]) / 2 + 20, ty + 20, { size: 30, weight: 800, color: T.accent, maxWidth: 160 });
      g.text('लेटंट', xs[1] + 55, ty + 160, { size: 34, weight: 800, family: g.HAND, color: T.good });
      c.restore();
    }
    c.restore();
  },
});
