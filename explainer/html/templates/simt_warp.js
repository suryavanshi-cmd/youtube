/* simt_warp — a warp = 32 threads obeying one instruction together; or branch divergence (half wait).
 * params: { phase: "lockstep"|"diverge", program?: ["LOAD x","x = x * 2","STORE x"], cond?: "if (x > 0)" } */
MX.template('simt_warp', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const div = p.phase === 'diverge';
    const cols = 8, rows = 4, cw = Math.min(92, (S.w - 40) / cols), y0 = S.y + 190, x0 = S.cx - (cols * cw) / 2;
    const prog = div ? [p.cond || 'if (x > 0)', 'A: x = x * 2', 'B: x = 0', 'join'] : (p.program || ['LOAD x', 'x = x * 2', 'STORE x']);
    const step = Math.min(prog.length - 1, Math.floor(Math.max(0, t - 0.6) / ((dur - 1.0) / prog.length)));
    // instruction banner
    g.card(S.x + 60, S.y + 20, S.w - 120, 110, { color: '#8B5CF6' });
    g.text(prog[step], S.cx, S.y + 75, { size: 50, family: g.MONO, weight: 600, color: '#5B2FC9' });
    g.text('1 instruction → 32 threads', S.cx, S.y + 160, { size: 30, weight: 700, color: g.rgba(g.ink, 0.6) });
    const stepT = ((t - 0.6) % ((dur - 1.0) / prog.length)) / ((dur - 1.0) / prog.length);
    for (let i = 0; i < 32; i++) {
      const x = x0 + (i % cols) * cw + cw / 2, y = y0 + Math.floor(i / cols) * cw * 1.05 + cw / 2;
      const k = g.prog(t, 0.1 + i * 0.012, 0.4 + i * 0.012, E.outBack);
      const odd = i % 2 === 1;
      let active = true;
      if (div && (step === 1)) active = !odd;
      if (div && (step === 2)) active = odd;
      const hop = active && t > 0.6 ? -Math.abs(Math.sin(stepT * Math.PI)) * 12 : 0;
      const col = !active ? '#D6D8E0' : div && step >= 1 && step <= 2 ? (odd ? g.tint(T.accent, 0.6) : g.tint(T.primary, 0.55)) : g.tint(T.good, 0.55);
      c.save(); c.translate(x, y + hop); c.scale(k, k);
      g.sketchRect(-cw * 0.36, -cw * 0.36, cw * 0.72, cw * 0.72, 14, col, g.ink, 3.5);
      c.fillStyle = g.ink;
      if (active) { c.beginPath(); c.arc(-cw * 0.12, -cw * 0.06, cw * 0.05, 0, 7); c.arc(cw * 0.12, -cw * 0.06, cw * 0.05, 0, 7); c.fill(); c.beginPath(); c.arc(0, cw * 0.06, cw * 0.11, 0.2, Math.PI - 0.2); c.lineWidth = 3; c.strokeStyle = g.ink; c.stroke(); }
      else { g.line(-cw * 0.17, -cw * 0.06, -cw * 0.07, -cw * 0.06, g.ink, 3); g.line(cw * 0.07, -cw * 0.06, cw * 0.17, -cw * 0.06, g.ink, 3); g.text('z', cw * 0.3, -cw * 0.42 - Math.sin(t * 4 + i) * 6, { size: 26, weight: 800, color: g.rgba(g.ink, 0.6) }); }
      c.restore();
    }
    // timeline cost bar
    const by = y0 + rows * cw * 1.05 + 40, bw = S.w - 300, bx0 = S.x + 280;
    if (div) {
      const kk = g.prog(t, 1.2, dur - 0.5, E.linear);
      g.text('time', bx0 - 20, by + 20, { size: 30, weight: 700, align: 'right', color: g.rgba(g.ink, 0.6) });
      const segs = [[T.good, 0.15], [T.primary, 0.35], [T.accent, 0.35], [T.good, 0.15]];
      let acc = 0; segs.forEach(([col, f]) => { const w = bw * f * g.clamp((kk - acc) / f); if (w > 0) g.rrect(bx0 + bw * acc, by, w, 40, 10, g.tint(col, 0.6), g.ink, 3); acc += f; });
      g.text('×2 time', bx0 + bw / 2, by + 85, { size: 40, weight: 800, family: g.HAND, color: '#D2322A', alpha: g.prog(t, dur * 0.6, dur * 0.6 + 0.4) });
    } else {
      g.text('WARP = 32', S.cx, by + 30, { size: 52, weight: 800, family: g.HAND, color: T.primary, alpha: g.prog(t, 1.0, 1.4) });
    }
  },
});
