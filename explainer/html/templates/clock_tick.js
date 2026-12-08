/* clock_tick — the chip's heartbeat: a ticking clock, a pulse line, and "ticks per second".
 * params: { ghz: 5.4, big: "540 कोटी", label: "ठोके / सेकंद" } */
MX.template('clock_tick', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const cx = S.cx, cy = S.y + 170, R = 150;
    const k = g.prog(t, 0, 0.5, E.outBack);
    c.save(); c.translate(cx, cy); c.scale(k, k);
    g.sketchCircle(0, 0, R, '#FFFFFF', g.ink, 8);
    for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; g.line(Math.cos(a) * (R - 18), Math.sin(a) * (R - 18), Math.cos(a) * (R - 40), Math.sin(a) * (R - 40), g.ink, 6); }
    const speed = 0.5 + g.prog(t, 0.6, dur * 0.6, E.inCubic) * 40; // hand speeds up
    const ang = -Math.PI / 2 + (t * speed) % (Math.PI * 2);
    g.line(0, 0, Math.cos(ang) * (R - 50), Math.sin(ang) * (R - 50), '#D2322A', 8);
    g.circle(0, 0, 12, g.ink);
    c.restore();
    // tick-tick text bounce
    const tk = Math.floor(t * 2) % 2;
    g.text(tk ? 'टिक!' : 'टिक!', cx + (tk ? 230 : -230), cy - 120 + Math.abs(Math.sin(t * 6.3)) * -12, { size: 56, family: g.HAND, weight: 800, color: tk ? T.accent : T.primary, alpha: g.prog(t, 0.4, 0.7) });
    // pulse line (square wave scrolling)
    const py = cy + R + 70, pw = S.w - 40, px = S.x + 20, per = Math.max(14, 90 - g.prog(t, 0.6, dur * 0.6) * 76);
    c.save(); c.beginPath(); c.rect(px, py - 60, pw, 120); c.clip();
    c.beginPath(); const off = (t * 220) % (per * 2);
    for (let x = -per * 2; x < pw + per * 2; x += per) { const hi = Math.round((x + off) / per) % 2 === 0; const yy = hi ? py - 40 : py + 40; c.lineTo(px + x - off, yy); c.lineTo(px + x + per - off, yy); }
    c.strokeStyle = T.primary; c.lineWidth = 7; c.lineJoin = 'round'; c.stroke(); c.restore();
    const kb = g.prog(t, dur * 0.45, dur * 0.45 + 0.4, E.outBack);
    const big = p.big || '540 कोटी'; const bw = g.measure(big, 78, 800) + 50;
    g.highlight(S.cx - 150 - bw / 2, py + 80, bw, 90, kb);
    g.text(big, S.cx - 150, py + 128, { size: 78, weight: 800, alpha: kb });
    g.text(p.label || 'ठोके / सेकंद', S.cx + 40, py + 128, { size: 46, weight: 700, align: 'left', color: g.rgba(g.ink, 0.7), alpha: kb });
    if (p.ghz) g.text(`${p.ghz} GHz`, cx, cy + 70, { size: 40, weight: 800, family: g.MONO, color: g.rgba(g.ink, 0.6), alpha: k });
  },
});
