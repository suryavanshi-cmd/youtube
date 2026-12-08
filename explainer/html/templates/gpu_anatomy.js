/* gpu_anatomy — cartoon cut-away of a GPU. level "chip": many SMs + L2 + memory stacks, one SM highlighted.
 * level "sm": inside one SM — cores, tensor cores, scheduler, registers, shared memory.
 * params: { level: "chip"|"sm", labels?: {sm, l2, vram, core, tensor, sched, reg, shared} } */
MX.template('gpu_anatomy', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const L = Object.assign({ sm: 'SM', l2: 'L2 Cache', vram: 'VRAM', core: 'CUDA Cores', tensor: 'Tensor Core', sched: 'Warp Scheduler', reg: 'Registers', shared: 'Shared Memory / L1' }, p.labels || {});
    const tag = (txt, x, y, col, k) => { const w = g.measure(txt, 34, 800) + 34; c.save(); c.globalAlpha *= k; g.rrect(x - w / 2, y - 26, w, 52, 26, '#FFFFFF', g.ink, 4); g.text(txt, x, y, { size: 34, weight: 800, color: col || g.ink }); c.restore(); };
    if ((p.level || 'chip') === 'chip') {
      const w = Math.min(640, S.w - 220), h = Math.min(560, S.h - 100), x = S.cx - w / 2, y = S.y + 50;
      const k = g.prog(t, 0, 0.5, E.outBack);
      c.save(); c.translate(S.cx, y + h / 2); c.scale(k, k); c.translate(-S.cx, -(y + h / 2));
      // memory stacks
      for (let i = 0; i < 3; i++) for (const side of [-1, 1]) {
        const mx = side < 0 ? x - 95 : x + w + 15, my = y + 30 + i * (h - 60) / 3;
        g.sketchRect(mx, my, 80, (h - 100) / 3, 12, g.tint('#8B5CF6', 0.35), g.ink, 4);
        for (let l = 1; l < 4; l++) g.line(mx + 10, my + l * ((h - 100) / 12), mx + 70, my + l * ((h - 100) / 12), g.rgba(g.ink, 0.35), 2);
      }
      g.sketchRect(x, y, w, h, 28, g.tint('#9AA0B4', 0.25), g.ink, 6);
      const cols = 6, rows = 4, pad = 22, cw = (w - pad * (cols + 1)) / cols, chh = (h - 120 - pad * (rows + 1)) / rows;
      let idx = 0;
      for (let r = 0; r < rows; r++) for (let cc = 0; cc < cols; cc++) {
        const bx = x + pad + cc * (cw + pad), by = y + pad + r * (chh + pad) + (r >= 2 ? 100 : 0);
        const kk = g.prog(t, 0.3 + idx * 0.04, 0.6 + idx * 0.04, E.outBack); idx++;
        const hl = r === rows - 1 && cc === cols - 1 && t > 2.2;
        c.save(); c.translate(bx + cw / 2, by + chh / 2); c.scale(kk * (hl ? 1 + 0.06 * Math.sin(t * 6) : 1), kk * (hl ? 1 + 0.06 * Math.sin(t * 6) : 1)); c.translate(-(bx + cw / 2), -(by + chh / 2));
        g.sketchRect(bx, by, cw, chh, 10, hl ? g.tint(T.accent, 0.6) : g.tint(T.primary, 0.3), g.ink, 3.5);
        for (let d = 0; d < 6; d++) g.circle(bx + 14 + (d % 3) * (cw - 28) / 2, by + chh * (d < 3 ? 0.35 : 0.7), 5, g.ink);
        c.restore();
      }
      // L2 band
      const ly = y + pad + 2 * (chh + pad) + 8;
      g.sketchRect(x + pad, ly, w - pad * 2, 80, 14, g.tint('#FFC83D', 0.5), g.ink, 4);
      g.text(L.l2, S.cx, ly + 42, { size: 36, weight: 800, alpha: g.prog(t, 1.3, 1.7) });
      c.restore();
      tag(L.vram, x - 55, y - 2, '#6D3FD6', g.prog(t, 1.6, 2.0));
      tag(p.count_label || `${L.sm} × 132`, x + w - 60, y + h + 60, T.primary, g.prog(t, 1.9, 2.3));
      if (t > 2.2) g.arrow(x + w - 60, y + h + 32, x + w - pad - cw / 2, y + h - pad + 6, g.ink, 5, g.prog(t, 2.2, 2.6), 16);
      return;
    }
    // ---- inside one SM
    const x = S.x + 10, y = S.y + 20, w = S.w - 20, h = S.h - 40;
    const k = g.prog(t, 0, 0.45, E.outBack);
    c.save(); c.translate(S.cx, y + h / 2); c.scale(k, k); c.translate(-S.cx, -(y + h / 2));
    g.sketchRect(x, y, w, h, 30, g.tint(T.primary, 0.12), g.ink, 6);
    const pw = (w - 60) / 2, ph = (h - 170) / 2;
    for (let q = 0; q < 4; q++) {
      const px = x + 20 + (q % 2) * (pw + 20), py = y + 20 + Math.floor(q / 2) * (ph + 20);
      const kq = g.prog(t, 0.3 + q * 0.15, 0.7 + q * 0.15, E.outBack);
      c.save(); c.globalAlpha *= kq;
      g.sketchRect(px, py, pw, ph, 16, '#FFFFFF', g.ink, 4);
      g.rrect(px + 12, py + 12, pw - 24, 34, 10, g.tint('#8B5CF6', 0.4), g.ink, 3);
      // cores 8x4, blink in lockstep
      const on = ((t * 2) % 1) < 0.5 && t > 1.2;
      const cw = (pw * 0.62 - 20) / 8, ch = (ph - 80) / 4;
      for (let i = 0; i < 32; i++) { const cx = px + 14 + (i % 8) * cw, cy = py + 58 + Math.floor(i / 8) * ch; g.rrect(cx, cy, cw - 6, ch - 6, 5, on ? g.tint(T.good, 0.75) : g.tint(T.primary, 0.45), g.ink, 2); }
      g.sketchRect(px + pw * 0.66, py + 58, pw * 0.3, ph - 76, 12, g.tint(T.accent, 0.55), g.ink, 4);
      g.text(L.tc || 'TC', px + pw * 0.81, py + 58 + (ph - 76) / 2, { size: 32, weight: 800, family: "'Archivo','Mukta'" });
      c.restore();
    }
    const sy = y + h - 130;
    g.sketchRect(x + 20, sy, w - 40, 50, 12, g.tint('#FFC83D', 0.55), g.ink, 4);
    g.sketchRect(x + 20, sy + 62, w - 40, 46, 12, g.tint(T.good, 0.35), g.ink, 4);
    c.restore();
    const kt = (a) => g.prog(t, a, a + 0.35, E.outBack);
    tag(L.sched, S.cx - w / 4, y + 36, '#6D3FD6', kt(1.0));
    tag(L.core, S.cx - w / 4 - 30, y + ph / 2 + 60, T.primary, kt(1.4));
    tag(L.tensor, x + w - 150, y + ph / 2 + 60, T.accent, kt(1.8));
    tag(L.reg, S.cx, sy + 25, g.ink, kt(2.2));
    tag(L.shared, S.cx, sy + 85, '#137A3F', kt(2.5));
  },
});
