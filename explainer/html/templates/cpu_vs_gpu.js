/* cpu_vs_gpu — few big smart cores vs thousands of small cores; or a painting race.
 * params: { phase: "cpu"|"gpu"|"race", cpu_label?: "CPU", gpu_label?: "GPU", cpu_cores?: 4, gpu_grid?: 16 } */
MX.template('cpu_vs_gpu', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const phase = p.phase || 'race';
    const face = (x, y, r, col, mood, k = 1) => {
      c.save(); c.translate(x, y); c.scale(k, k);
      g.sketchCircle(0, 0, r, col, g.ink, Math.max(2.5, r * 0.09));
      const e = r * 0.32; c.fillStyle = g.ink;
      if (mood === 'zzz') { g.line(-e - r * 0.12, -r * 0.1, -e + r * 0.12, -r * 0.1, g.ink, r * 0.08); g.line(e - r * 0.12, -r * 0.1, e + r * 0.12, -r * 0.1, g.ink, r * 0.08); }
      else { c.beginPath(); c.arc(-e, -r * 0.12, r * 0.11, 0, 7); c.arc(e, -r * 0.12, r * 0.11, 0, 7); c.fill(); }
      c.beginPath(); if (mood === 'busy') c.ellipse(0, r * 0.35, r * 0.18, r * 0.14, 0, 0, 7); else c.arc(0, r * 0.18, r * 0.3, 0.2, Math.PI - 0.2);
      c.lineWidth = Math.max(2, r * 0.08); c.strokeStyle = g.ink; mood === 'busy' ? (c.fillStyle = g.ink, c.fill()) : c.stroke();
      c.restore();
    };
    const tasks = ['∑', 'if', 'f(x)', '÷', '√', '⌘'];
    if (phase === 'cpu') {
      const n = p.cpu_cores || 4, cols = 2, cw = 380, ch = Math.min(260, (S.h - 200) / 2);
      g.text(p.cpu_label || 'CPU', S.cx, S.y + 20, { size: 60, family: g.HAND, weight: 800, color: T.primary });
      for (let i = 0; i < n; i++) {
        const x = S.cx - cw - 20 + (i % cols) * (cw + 40), y = S.y + 80 + Math.floor(i / cols) * (ch + 30);
        const k = g.prog(t, 0.1 + i * 0.12, 0.5 + i * 0.12, E.outBack);
        c.save(); c.translate(x + cw / 2, y + ch / 2); c.scale(k, k); c.translate(-(x + cw / 2), -(y + ch / 2));
        g.card(x, y, cw, ch, { color: T.primary });
        // professor core: glasses + mortarboard
        const fx = x + 95, fy = y + ch / 2 + 10;
        face(fx, fy, 62, g.tint(T.primary, 0.35), 'busy');
        c.fillStyle = g.ink; c.beginPath(); c.moveTo(fx - 70, fy - 66); c.lineTo(fx, fy - 92); c.lineTo(fx + 70, fy - 66); c.lineTo(fx, fy - 44); c.closePath(); c.fill();
        g.circle(fx - 20, fy - 8, 17, null, g.ink, 4); g.circle(fx + 20, fy - 8, 17, null, g.ink, 4);
        // task being solved (sequential)
        const per = 1.1, j = Math.floor((t + i * 0.4) / per), u = ((t + i * 0.4) % per) / per;
        const tx = x + 270, ty = y + ch / 2;
        g.sketchRect(tx - 60, ty - 50, 120, 100, 16, '#FFFFFF', g.ink, 4);
        g.text(tasks[(j + i) % tasks.length], tx, ty, { size: 50, weight: 800, family: g.MONO, color: T.accent });
        c.beginPath(); c.arc(tx, ty, 68, -Math.PI / 2, -Math.PI / 2 + u * Math.PI * 2); c.strokeStyle = T.good; c.lineWidth = 8; c.lineCap = 'round'; c.stroke();
        c.restore();
      }
      g.text(p.note || 'हुशार, पण थोडे', S.cx, S.y + S.h - 20, { size: 48, weight: 800, alpha: g.prog(t, 1.2, 1.6) });
      return;
    }
    if (phase === 'gpu') {
      const n = p.gpu_grid || 16, size = Math.min((S.w - 40) / n, (S.h - 250) / n), x0 = S.cx - (n * size) / 2, y0 = S.y + 90;
      g.text(p.gpu_label || 'GPU', S.cx, S.y + 20, { size: 60, family: g.HAND, weight: 800, color: T.accent });
      g.sketchRect(x0 - 16, y0 - 16, n * size + 32, n * size + 32, 22, g.tint(T.accent, 0.12), g.ink, 5);
      const beat = Math.floor((t - 1.0) / 0.5);
      for (let i = 0; i < n * n; i++) {
        const x = x0 + (i % n) * size + size / 2, y = y0 + Math.floor(i / n) * size + size / 2;
        const k = g.prog(t, 0.2 + ((i % n) + Math.floor(i / n)) * 0.025, 0.5 + ((i % n) + Math.floor(i / n)) * 0.025, E.outBack);
        const on = t > 1.0 && ((t - 1.0) % 0.5) < 0.25;
        face(x, y, size * 0.4, on ? g.tint(T.good, 0.6) : g.tint(T.accent, 0.4), on ? 'busy' : 'happy', k);
      }
      if (t > 1.0) g.text(`+ + + ×${n * n}`, S.cx, y0 + n * size + 55, { size: 44, family: g.MONO, weight: 600, color: T.good, alpha: g.prog(t, 1.0, 1.3) });
      g.text(p.note || 'साधे, पण हजारो!', S.cx, y0 + n * size + 125, { size: 48, weight: 800, alpha: g.prog(t, 1.4, 1.8) });
      return;
    }
    // race: paint a 12x16 picture
    const cols = 12, rows = 10, cell = Math.min(34, (S.w / 2 - 80) / cols);
    const pic = (x, y) => { const sun = Math.hypot(x - 8.5, y - 2.5) < 2; const hill = y > 6 - Math.sin(x / 2) * 1.5; return sun ? '#FFC83D' : hill ? '#5CC97A' : '#7EC8FF'; };
    const lanes = [
      { label: p.cpu_label || 'CPU', col: T.primary, x: S.x + 30, speed: (cols * rows * 0.55) / Math.max(1, dur - 0.9), cores: 4 },
      { label: p.gpu_label || 'GPU', col: T.accent, x: S.cx + 30, speed: (cols * rows) / 1.1, cores: 120 },
    ];
    const t0 = 0.6;
    lanes.forEach((ln, li) => {
      const y = S.y + 120, w = cols * cell, h = rows * cell;
      g.text(ln.label, ln.x + w / 2 + 10, S.y + 40, { size: 56, family: g.HAND, weight: 800, color: ln.col });
      g.sketchRect(ln.x - 8, y - 8, w + 16, h + 16, 10, '#FFFFFF', g.ink, 5);
      const done = Math.min(cols * rows, Math.floor(Math.max(0, t - t0) * ln.speed));
      for (let i = 0; i < done; i++) { const x = i % cols, yy = Math.floor(i / cols); c.fillStyle = pic(x, yy); c.fillRect(ln.x + x * cell, y + yy * cell, cell - 1, cell - 1); }
      const pct = Math.round((done / (cols * rows)) * 100);
      g.rrect(ln.x, y + h + 40, w, 34, 17, g.tint(ln.col, 0.15), g.ink, 4);
      g.rrect(ln.x, y + h + 40, Math.max(34, w * pct / 100), 34, 17, ln.col);
      g.text(pct + '%', ln.x + w / 2, y + h + 110, { size: 48, weight: 800, family: g.MONO });
      if (pct >= 100) { g.burst(41 + li, ln.x + w / 2, y + h / 2, t, t0 + (cols * rows) / ln.speed, { n: 50, speed: 380 }); g.icon('star', ln.x + w / 2 + 90, y + h + 108 + Math.sin(t * 6) * 4, 56, '#E0A400'); }
    });
    g.text('VS', S.cx, S.y + 120 + rows * cell / 2, { size: 46, family: g.HAND, weight: 800, color: g.ink });
  },
});
