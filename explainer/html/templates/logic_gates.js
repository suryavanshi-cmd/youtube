/* logic_gates — a cartoon gate with input switches cycling through the truth table; output bulb; table row highlights.
 * gate "AND" | "OR" | "NOT" | "XOR" | "adder" (half adder: sum + carry, 1+1 = 10).
 * params: { gate: "AND", title?: "आणि (AND)", rule?: "दोन्ही चालू तरच दिवा" } */
MX.template('logic_gates', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const gate = (p.gate || 'AND').toUpperCase();
    const f = { AND: (a, b) => a & b, OR: (a, b) => a | b, XOR: (a, b) => a ^ b, NOT: (a) => 1 - a, ADDER: (a, b) => a ^ b };
    const single = gate === 'NOT', rows = single ? [[0], [1]] : [[0, 0], [0, 1], [1, 0], [1, 1]];
    const per = Math.max(0.9, (dur - 1.4) / rows.length), ri = Math.min(rows.length - 1, Math.floor(Math.max(0, t - 0.8) / per));
    const [a, b = 0] = rows[ri]; const out = f[gate](a, b), carry = a & b;
    if (p.title) g.text(p.title, S.cx, S.y + 30, { size: 60, family: g.HAND, weight: 800, color: T.primary, alpha: g.prog(t, 0, 0.3) });
    const gx = S.x + 330, gy = S.y + 250, k = g.prog(t, 0.1, 0.5, E.outBack);
    c.save(); c.translate(gx, gy); c.scale(k, k);
    // gate body
    const fill = g.tint(gate === 'ADDER' ? '#8B5CF6' : T.primary, 0.3);
    c.beginPath();
    if (gate === 'AND') { c.moveTo(-80, -90); c.lineTo(10, -90); c.arc(10, 0, 90, -Math.PI / 2, Math.PI / 2); c.lineTo(-80, 90); c.closePath(); }
    else if (gate === 'OR' || gate === 'XOR') { c.moveTo(-80, -90); c.quadraticCurveTo(40, -90, 110, 0); c.quadraticCurveTo(40, 90, -80, 90); c.quadraticCurveTo(-30, 0, -80, -90); }
    else if (gate === 'NOT') { c.moveTo(-70, -80); c.lineTo(70, 0); c.lineTo(-70, 80); c.closePath(); }
    else { c.roundRect(-90, -100, 190, 200, 24); }
    c.fillStyle = fill; c.fill(); c.lineWidth = 6; c.strokeStyle = g.ink; c.lineJoin = 'round'; c.stroke();
    if (gate === 'XOR') { c.beginPath(); c.moveTo(-100, -90); c.quadraticCurveTo(-50, 0, -100, 90); c.stroke(); }
    if (gate === 'NOT') g.sketchCircle(84, 0, 14, '#FFFFFF', g.ink, 5);
    g.text(gate === 'ADDER' ? '+' : gate, gate === 'NOT' ? -20 : 0, 0, { size: gate === 'ADDER' ? 90 : 44, weight: 800, family: "'Archivo','Baloo 2'" });
    // inputs: switches
    const ins = single ? [[-0, a]] : [[-50, a], [50, b]];
    ins.forEach(([dy, v], i) => {
      g.line(-250, dy, -80, dy, v ? '#E0A400' : g.ink, v ? 9 : 5);
      g.sketchRect(-310, dy - 34, 60, 68, 12, '#FFFFFF', g.ink, 4);
      g.sketchRect(-302, v ? dy - 28 : dy, 44, 28, 6, v ? T.good : '#C9CED8', g.ink, 3);
      g.text(String(v), -340, dy, { size: 44, weight: 800, family: g.MONO, align: 'right' });
      g.text(single ? 'A' : 'AB'[i], -280, dy - 58, { size: 32, weight: 800, family: g.MONO, color: g.rgba(g.ink, 0.6) });
    });
    // output bulb(s)
    const outs = gate === 'ADDER' ? [[-50, out, 'बेरीज'], [50, carry, 'हातचा']] : [[0, out, '']];
    outs.forEach(([dy, v, lab]) => {
      const sx = gate === 'NOT' ? 98 : 100;
      g.line(sx, dy, 230, dy, v ? '#E0A400' : g.ink, v ? 9 : 5);
      if (v) { c.fillStyle = 'rgba(255,200,61,0.35)'; c.beginPath(); c.arc(270, dy, 62, 0, 7); c.fill(); }
      g.sketchCircle(270, dy, 38, v ? '#FFD84D' : '#E5E7EB', g.ink, 5);
      g.text(String(v), 270, dy + 2, { size: 40, weight: 800, family: g.MONO });
      if (lab) g.text(lab, 330, dy, { size: 32, weight: 800, align: 'left' });
    });
    c.restore();
    // truth table
    const tx = S.x + 120, ty = S.y + 450, cw = 120, rh = Math.min(64, (S.h - 480) / (rows.length + 1));
    const cols = single ? ['A', 'उत्तर'] : gate === 'ADDER' ? ['A', 'B', 'बेरीज', 'हातचा'] : ['A', 'B', 'उत्तर'];
    const kt = g.prog(t, 0.5, 0.9);
    c.save(); c.globalAlpha *= kt;
    g.sketchRect(tx - 10, ty - 10, cols.length * cw + 20, (rows.length + 1) * rh + 20, 16, '#FFFFFF', g.ink, 4);
    cols.forEach((h, i) => g.text(h, tx + i * cw + cw / 2, ty + rh / 2, { size: 30, weight: 800, color: T.primary }));
    rows.forEach((r, j) => {
      const y = ty + (j + 1) * rh, cur = j === ri && t > 0.8, seen = j <= ri && t > 0.8;
      if (cur) g.highlight(tx, y + 4, cols.length * cw, rh - 8, 1);
      const o = f[gate](r[0], r[1] ?? 0), vals = gate === 'ADDER' ? [...r, o, r[0] & r[1]] : [...r, o];
      vals.forEach((v, i) => g.text(i >= r.length && !seen ? '?' : String(v), tx + i * cw + cw / 2, y + rh / 2, { size: 34, weight: 800, family: g.MONO, alpha: i >= r.length && !seen ? 0.4 : 1 }));
    });
    c.restore();
    if (p.rule) { const kr = g.prog(t, dur * 0.55, dur * 0.55 + 0.4, E.outBack); g.text(p.rule, tx + cols.length * cw + 40, ty + ((rows.length + 1) * rh) / 2, { size: 40, weight: 800, align: 'left', family: g.HAND, color: '#C2410C', alpha: kr, maxWidth: S.x + S.w - (tx + cols.length * cw + 40) }); }
  },
});
