/* archive_duo — two original silhouette mascots on a flat red field (archive style), for any
 * "two sides of one thing" idea: कल्पना vs शिस्त, theory vs practice, brain vs habit.
 * Left = round "idea" blob with a curly antenna and a gold bulb; right = tall "logic" block with square eyes
 * and ruler ticks. They blink and bob on 2s, may talk in paper bubbles, and fist-bump at `bump`.
 * params: { left: { label: "कल्पना", say?: "..." }, right: { label: "शिस्त", say?: "..." },
 *           bump?: 0.72 (fraction of the scene, false = no bump), canvas?: "red" } */
MX.template('archive_duo', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const P = Object.assign({ canvas: 'red' }, p);
    const ink = '#0D0D0D', paper = T.bg, gold = T.good;
    const field = g.canvasOf(P);
    if (!p.canvas) { c.fillStyle = field; c.fillRect(0, 0, g.W, g.H); } // default canvas is red even if the brief bg is paper
    const tq = g.step(t, 12);
    const bumpCue = g.cue && g.cue('bump');
    const tb = p.bump === false ? 1e9 : (bumpCue ? Math.min(dur - 0.5, Math.max(0.9, bumpCue.t)) : (p.bump ?? 0.72) * dur);
    const move = g.prog(t, tb - 0.26, tb, E.inCubic), back = g.prog(t, tb + 0.3, tb + 0.65, E.outCubic);
    const shift = 120 * move * (1 - back * 0.5);
    const blink = (seed) => { const per = 1.4 + (seed % 5) * 0.17; const ph = (tq + seed * 0.37) % per; return ph < 2 / 12; };
    const bob = (seed) => Math.sin(tq * 7.5 + seed) * 14;
    const sq = (seed) => 1 + Math.sin(tq * 7.5 + seed) * 0.045;
    const ent = (d) => { const k = g.clamp((t - d) / (3 / 12)); return k <= 0 ? 0 : 1 + 0.28 * (1 - k); };
    const lx = S.x + S.w * 0.27 + shift, rx = S.x + S.w * 0.73 - shift, by = S.cy + 120;
    const boil = Math.floor(t * 12);
    const arm = (x1, y1, x2, y2, seed) => { const r = g.rng(seed + boil * 31); c.save(); c.strokeStyle = ink; c.lineWidth = 16; c.lineCap = 'round'; c.beginPath(); c.moveTo(x1, y1); c.quadraticCurveTo((x1 + x2) / 2 + (r() - 0.5) * 8, (y1 + y2) / 2 - 30 + (r() - 0.5) * 8, x2, y2); c.stroke(); c.beginPath(); c.arc(x2, y2, 20, 0, 6.28); c.fillStyle = ink; c.fill(); c.restore(); };
    // left: idea blob
    const sl = ent(0.05);
    if (sl) {
      c.save(); c.translate(lx, by + bob(1)); c.scale(sl * sq(1), sl / sq(1));
      const r = g.rng(11 + boil * 7); const wob = () => (r() - 0.5) * 5;
      c.fillStyle = ink; c.beginPath();
      for (let i = 0; i <= 40; i++) { const a = (i / 40) * Math.PI * 2, rr = 150 + Math.sin(a * 3) * 6; const x = Math.cos(a) * rr + wob(), y = Math.sin(a) * rr * 1.05 + wob(); i ? c.lineTo(x, y) : c.moveTo(x, y); }
      c.closePath(); c.fill();
      c.strokeStyle = ink; c.lineWidth = 9; c.lineCap = 'round'; c.beginPath(); c.moveTo(10, -150); c.bezierCurveTo(40, -230, -60, -240, -20, -290); c.stroke();
      const bk = 1 + 0.25 * g.pulse(tq, tb, 0.25); c.fillStyle = gold; c.beginPath(); c.arc(-20, -305, 26 * bk, 0, 6.28); c.fill();
      c.fillStyle = paper; if (!blink(1)) { c.beginPath(); c.ellipse(-35, -20, 34, 48, 0, 0, 6.28); c.fill(); c.fillStyle = ink; c.beginPath(); c.arc(-25 + (move > 0 ? 12 : 0), -12, 15, 0, 6.28); c.fill(); } else { c.fillRect(-68, -20, 66, 8); }
      c.fillStyle = paper; c.beginPath(); c.ellipse(45, -15, 16, 24, 0, 0, 6.28); c.fill();
      c.restore();
      arm(lx + 120, by + 40 + bob(1), lx + 175 + 70 * move, by - 10 + bob(1) - 40 * move, 3);
    }
    // right: logic block
    const sr = ent(0.2);
    if (sr) {
      c.save(); c.translate(rx, by + bob(4)); c.scale(sr * sq(4), sr / sq(4));
      g.sketchRect(-120, -190, 240, 360, 34, ink, ink, 6);
      c.strokeStyle = paper; c.lineWidth = 5; for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(120, -150 + i * 50); c.lineTo(i % 2 ? 100 : 88, -150 + i * 50); c.stroke(); }
      if (!blink(4)) { c.fillStyle = paper; c.fillRect(-70, -90, 44, 44); c.fillRect(10, -90, 44, 44); c.fillStyle = ink; c.fillRect(-60 - (move > 0 ? 10 : 0), -78, 18, 18); c.fillRect(20 - (move > 0 ? 10 : 0), -78, 18, 18); } else { c.fillStyle = paper; c.fillRect(-70, -70, 44, 7); c.fillRect(10, -70, 44, 7); }
      c.fillStyle = paper; c.fillRect(-40, 10, 70, 10);
      c.restore();
      arm(rx - 115, by + 40 + bob(4), rx - 175 - 70 * move, by - 10 + bob(4) - 40 * move, 5);
    }
    // contact sparks (3-drawing boil) at the bump
    if (t >= tb && t < tb + 0.6) {
      const cx = (lx + rx) / 2, cy = by - 50; const k = (t - tb) / 0.6; const r = g.rng(boil * 5 + 9);
      c.save(); c.strokeStyle = gold; c.lineWidth = 9; c.lineCap = 'round';
      for (let i = 0; i < 8; i++) { const a = (i / 8) * 6.28 + r() * 0.3, d0 = 40 + 90 * k, d1 = d0 + 50 * (1 - k); c.beginPath(); c.moveTo(cx + Math.cos(a) * d0, cy + Math.sin(a) * d0); c.lineTo(cx + Math.cos(a) * d1, cy + Math.sin(a) * d1); c.stroke(); }
      c.restore();
    }
    const L = p.left || {}, R = p.right || {};
    const lab = (s, x, d) => { if (s && t >= d) g.text(s, x, by + 270, { size: 64, weight: 800, color: paper }); };
    lab(L.label, lx, 0.3); lab(R.label, rx, 0.45);
    const bubble = (s, x, y, d, left) => {
      if (!s || t < d) return; const k = g.clamp((t - d) / (2 / 12)); const lines = g.wrap(s, 380, 44, 700);
      const w = Math.min(440, Math.max(...lines.map((ln) => g.measure(ln, 44, 700))) + 60), h = lines.length * 54 + 40;
      c.save(); c.translate(x, y); c.scale(0.85 + 0.15 * k, 0.85 + 0.15 * k);
      g.sketchRect(-w / 2, -h, w, h, 22, paper, ink, 5);
      c.fillStyle = paper; c.beginPath(); c.moveTo(left ? -20 : 20, -2); c.lineTo(left ? 10 : -10, 34); c.lineTo(left ? 30 : -30, -2); c.fill();
      lines.forEach((ln, i) => g.text(ln, 0, -h + 46 + i * 54, { size: 44, weight: 700, color: ink }));
      c.restore();
    };
    bubble(L.say, S.x + S.w * 0.27, by - 380, 0.6, true); bubble(R.say, S.x + S.w * 0.73, by - 230, Math.min(dur * 0.4, 1.6), false);
  },
});
