/* kitchen — CPU vs GPU as a kitchen. phase "cpu": a few smart chefs, each cooking a different dish.
 * phase "gpu": many helpers all rolling chapatis (पोळ्या) at the same time; the pile grows fast.
 * params: { phase: "cpu"|"gpu", title?: "सीपीयू", dishes?: ["वरण","भाजी","भात","आमटी"], helpers?: 48, unit?: "पोळ्या" } */
MX.template('kitchen', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const face = (x, y, r, skin, hat, mood) => {
      if (hat) { // chef hat
        g.sketchRect(x - r * 0.62, y - r * 1.5, r * 1.24, r * 0.7, r * 0.12, '#FFFFFF', g.ink, Math.max(2.5, r * 0.07));
        for (const dx of [-0.45, 0, 0.45]) g.sketchCircle(x + dx * r, y - r * 1.55, r * 0.38, '#FFFFFF', g.ink, Math.max(2.5, r * 0.07));
        c.fillStyle = '#FFFFFF'; c.fillRect(x - r * 0.55, y - r * 1.6, r * 1.1, r * 0.6);
      }
      g.sketchCircle(x, y, r, skin, g.ink, Math.max(2.5, r * 0.08));
      c.fillStyle = g.ink; c.beginPath(); c.arc(x - r * 0.32, y - r * 0.1, r * 0.11, 0, 7); c.arc(x + r * 0.32, y - r * 0.1, r * 0.11, 0, 7); c.fill();
      c.beginPath(); c.arc(x, y + r * 0.18, r * 0.32, 0.2, Math.PI - 0.2); c.lineWidth = Math.max(2, r * 0.08); c.strokeStyle = g.ink; c.stroke();
    };
    const title = p.title || (p.phase === 'gpu' ? 'जीपीयू' : 'सीपीयू');
    g.text(title, S.cx, S.y + 30, { size: 66, family: g.HAND, weight: 800, color: p.phase === 'gpu' ? '#1FAA59' : T.primary, alpha: g.prog(t, 0, 0.3) });
    if (p.phase !== 'gpu') {
      const dishes = (p.dishes || ['वरण', 'भाजी', 'भात', 'आमटी']).slice(0, 4);
      const cw = (S.w - 30) / 2, ch = (S.h - 110) / 2;
      dishes.forEach((d, i) => {
        const x = S.x + (i % 2) * (cw + 30), y = S.y + 90 + Math.floor(i / 2) * (ch + 10);
        const k = g.prog(t, 0.15 + i * 0.15, 0.55 + i * 0.15, E.outBack);
        c.save(); c.translate(x + cw / 2, y + ch / 2); c.scale(k, k); c.translate(-(x + cw / 2), -(y + ch / 2));
        g.card(x, y, cw, ch - 20, { color: T.primary });
        face(x + 95, y + ch * 0.52, 52, '#E0A57A', true);
        // pot with steam + stirring spoon
        const px = x + cw - 120, py = y + ch * 0.58;
        g.sketchRect(px - 75, py - 30, 150, 80, 22, ['#F59E0B', '#22C55E', '#F8FAFC', '#EF4444'][i], g.ink, 5);
        for (let s = 0; s < 3; s++) { const sy = py - 50 - ((t * 40 + s * 22) % 60); c.save(); c.globalAlpha *= 0.5; g.line(px - 30 + s * 30, sy, px - 30 + s * 30 + Math.sin(t * 4 + s) * 8, sy - 22, g.rgba(g.ink, 0.6), 4); c.restore(); }
        const a = t * 4 + i; g.line(px, py - 20, px + Math.cos(a) * 40, py - 70 + Math.sin(a) * 10, '#8B5A2B', 8);
        g.text(d, px, py + 80, { size: 40, weight: 800 });
        c.restore();
      });
      return;
    }
    // gpu: many helpers rolling chapatis
    const n = p.helpers || 48, cols = 8, rows = Math.ceil(n / cols), cell = Math.min((S.w - 20) / cols, (S.h - 230) / rows);
    const x0 = S.cx - (cols * cell) / 2, y0 = S.y + 90, cyc = 0.9;
    const u = ((t - 0.6) % cyc) / cyc, cycles = Math.max(0, Math.floor((t - 0.6) / cyc));
    for (let i = 0; i < n; i++) {
      const x = x0 + (i % cols) * cell + cell / 2, y = y0 + Math.floor(i / cols) * cell + cell / 2;
      const k = g.prog(t, 0.05 + i * 0.008, 0.35 + i * 0.008, E.outBack);
      c.save(); c.translate(x, y); c.scale(k, k);
      face(0, -cell * 0.12, cell * 0.24, '#E0A57A', false);
      const pr = t > 0.6 ? cell * (0.12 + 0.2 * E.outCubic(u)) : cell * 0.1;
      g.circle(0, cell * 0.26, pr, '#F3D3A0', g.ink, 2);
      g.line(-cell * 0.3, cell * 0.26 + Math.sin(u * 20) * 2, cell * 0.3, cell * 0.26 - Math.sin(u * 20) * 2, '#8B5A2B', Math.max(3, cell * 0.06));
      c.restore();
    }
    const made = cycles * n;
    const tx = `${p.unit || 'पोळ्या'}: ${g.fmt(made)}`;
    const tw = g.measure(tx, 60, 800) + 50, ky = y0 + rows * cell + 40;
    g.highlight(S.cx - tw / 2, ky, tw, 76, g.prog(t, 0.8, 1.2));
    g.text(tx, S.cx, ky + 40, { size: 60, weight: 800 });
  },
});
