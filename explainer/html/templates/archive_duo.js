/* archive_duo — two 3D-shaded realistic cartoon characters on a rich studio backdrop (archive style),
 * with smooth breathing, squash-and-stretch, articulated 2-joint arms + hands, expressive eyebrows,
 * eye-tracking, blinking, animated lip-sync when speaking, soft floor shadows, and fist-bump sparks.
 * params: { left: { label: "कल्पना", say?: "..." }, right: { label: "शिस्त", say?: "..." },
 *           bump?: 0.72 (fraction of the scene, false = no bump), canvas?: "red" } */
MX.template('archive_duo', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const P = Object.assign({ canvas: 'red' }, p);
    const ink = '#141418', paper = T.bg || '#FAF6EB', gold = T.good || '#FFD400';
    const field = g.canvasOf(P);
    if (!p.canvas) { c.fillStyle = field; c.fillRect(0, 0, g.W, g.H); }
    const t24 = g.step(t, 24);
    const tq = g.step(t, 12);
    const bumpCue = g.cue && g.cue('bump');
    const tb = p.bump === false ? 1e9 : (bumpCue ? Math.min(dur - 0.5, Math.max(0.9, bumpCue.t)) : (p.bump ?? 0.72) * dur);
    const move = g.prog(t24, tb - 0.28, tb, E.inOutCubic), back = g.prog(t24, tb + 0.32, tb + 0.68, E.outCubic);
    const shift = 112 * move * (1 - back * 0.52);
    const blink = (seed) => { const per = 1.9 + (seed % 5) * 0.21; const ph = (t24 + seed * 0.43) % per; return ph < 0.12; };
    const breathe = (seed) => Math.sin(t24 * 3.4 + seed);
    const bob = (seed) => Math.sin(t24 * 5.2 + seed) * 11 + breathe(seed) * 4;
    const sqX = (seed) => 1 + breathe(seed) * 0.032;
    const sqY = (seed) => 1 - breathe(seed) * 0.032;
    const ent = (d) => { const k = g.prog(t24, d, d + 0.28, E.outBack); return k <= 0 ? 0 : k; };
    const lx = S.x + S.w * 0.265 + shift, rx = S.x + S.w * 0.735 - shift, by = S.cy + 115;
    const boil = Math.floor(t * 12);

    const L = p.left || {}, R = p.right || {};
    const lSpeakT = 0.45, rSpeakT = Math.min(dur * 0.38, 1.45);
    const lTalking = Boolean(L.say) && t24 >= lSpeakT && t24 < rSpeakT + 0.35;
    const rTalking = Boolean(R.say) && t24 >= rSpeakT && t24 < tb + 0.2;
    const mouthOpen = (talking, seed) => talking ? (0.35 + 0.65 * Math.abs(Math.sin(t24 * 16 + seed))) : 0;

    // 3D studio ground shadows under each character
    const drawShadow = (x, y, rad, sc) => {
      if (sc <= 0) return;
      c.save();
      const sg = c.createRadialGradient(x, y, 10, x, y, rad * sc);
      sg.addColorStop(0, 'rgba(0,0,0,0.42)'); sg.addColorStop(1, 'rgba(0,0,0,0)');
      c.fillStyle = sg; c.beginPath(); c.ellipse(x, y, rad * sc, 28 * sc, 0, 0, Math.PI * 2); c.fill();
      c.restore();
    };

    // Articulated 2-segment 3D cartoon arm (shoulder -> elbow -> rounded 3D fist/hand)
    const arm3D = (x1, y1, ex, ey, x2, y2, shadeCol) => {
      c.save();
      c.lineCap = 'round'; c.lineJoin = 'round';
      // outer dark stroke
      c.strokeStyle = '#0A0A0D'; c.lineWidth = 24;
      c.beginPath(); c.moveTo(x1, y1); c.quadraticCurveTo(ex, ey, x2, y2); c.stroke();
      // inner 3D lit highlight along arm
      c.strokeStyle = shadeCol; c.lineWidth = 14;
      c.beginPath(); c.moveTo(x1, y1 - 2); c.quadraticCurveTo(ex, ey - 2, x2, y2 - 2); c.stroke();
      // 3D rounded cartoon fist with highlight
      const fg = c.createRadialGradient(x2 - 6, y2 - 6, 3, x2, y2, 26);
      fg.addColorStop(0, '#505262'); fg.addColorStop(0.55, '#1D1E26'); fg.addColorStop(1, '#09090C');
      c.fillStyle = fg; c.strokeStyle = '#09090C'; c.lineWidth = 4;
      c.beginPath(); c.arc(x2, y2, 24, 0, Math.PI * 2); c.fill(); c.stroke();
      c.fillStyle = 'rgba(255,255,255,0.28)'; c.beginPath(); c.ellipse(x2 - 7, y2 - 8, 7, 4, -0.5, 0, Math.PI * 2); c.fill();
      c.restore();
    };

    // ---- LEFT CHARACTER: 3D-shaded realistic cartoon "Idea" character ----
    const sl = ent(0.04);
    drawShadow(lx, by + 195, 165, sl);
    if (sl > 0) {
      const ly = by + bob(1);
      const lean = 0.06 * move + Math.sin(t24 * 2.6) * 0.035;
      // outer left gesturing arm
      const waveY = lTalking ? Math.sin(t24 * 10) * 28 : Math.sin(t24 * 3) * 10;
      arm3D(lx - 115 * sl, ly + 25, lx - 165 * sl, ly + 65 + waveY * 0.5, lx - 185 * sl, ly - 5 + waveY, '#323542');

      c.save(); c.translate(lx, ly); c.rotate(lean); c.scale(sl * sqX(1), sl * sqY(1));
      // 3D clay-cartoon sphere body with key light, rim light, and shadow
      const bg = c.createRadialGradient(-52, -62, 16, 0, 10, 185);
      bg.addColorStop(0, '#494D61'); bg.addColorStop(0.42, '#222430'); bg.addColorStop(0.84, '#111218'); bg.addColorStop(1, '#08080B');
      c.fillStyle = bg; c.strokeStyle = '#09090C'; c.lineWidth = 6;
      c.beginPath(); c.ellipse(0, 0, 152, 158, 0, 0, Math.PI * 2); c.fill(); c.stroke();
      // soft 3D rim light on top-left
      c.strokeStyle = 'rgba(255,255,255,0.22)'; c.lineWidth = 7; c.lineCap = 'round';
      c.beginPath(); c.arc(0, 0, 140, -Math.PI * 0.85, -Math.PI * 0.35); c.stroke();
      // bouncy spring antenna + glowing 3D gold bulb
      const antSway = Math.sin(t24 * 6.5) * 14 + move * 18;
      c.strokeStyle = '#111218'; c.lineWidth = 10; c.lineCap = 'round';
      c.beginPath(); c.moveTo(8, -154); c.bezierCurveTo(38 + antSway, -225, -52 + antSway, -238, -16 + antSway, -288); c.stroke();
      const bk = 1 + 0.25 * g.pulse(tq, tb, 0.25) + 0.06 * Math.sin(t24 * 8);
      const bulbG = c.createRadialGradient(-24 + antSway, -314, 4, -16 + antSway, -304, 30 * bk);
      bulbG.addColorStop(0, '#FFFCE0'); bulbG.addColorStop(0.45, gold); bulbG.addColorStop(1, '#D97706');
      c.fillStyle = bulbG; c.beginPath(); c.arc(-16 + antSway, -304, 28 * bk, 0, Math.PI * 2); c.fill();
      // expressive 3D cartoon eyes + tracking pupils + glossy catchlights
      const lookX = move > 0 ? 12 : Math.sin(t24 * 1.9) * 5;
      const lookY = lTalking ? -4 : Math.cos(t24 * 1.4) * 3;
      const drawEye = (ex, ey, ew, eh) => {
        if (!blink(1)) {
          c.fillStyle = paper; c.strokeStyle = '#09090C'; c.lineWidth = 4;
          c.beginPath(); c.ellipse(ex, ey, ew, eh, 0, 0, Math.PI * 2); c.fill(); c.stroke();
          c.fillStyle = '#0B0B0F'; c.beginPath(); c.arc(ex + lookX * 0.65, ey + lookY, ew * 0.44, 0, Math.PI * 2); c.fill();
          c.fillStyle = '#FFFFFF'; c.beginPath(); c.arc(ex + lookX * 0.65 - 5, ey + lookY - 6, ew * 0.16, 0, Math.PI * 2); c.fill();
        } else {
          c.strokeStyle = paper; c.lineWidth = 7; c.lineCap = 'round';
          c.beginPath(); c.moveTo(ex - ew, ey); c.quadraticCurveTo(ex, ey + 10, ex + ew, ey); c.stroke();
        }
      };
      drawEye(-38, -22, 32, 42); drawEye(42, -18, 24, 33);
      // expressive eyebrows
      const browLift = (lTalking ? -8 : 0) - move * 5;
      c.strokeStyle = gold; c.lineWidth = 7; c.lineCap = 'round';
      c.beginPath(); c.moveTo(-66, -72 + browLift); c.quadraticCurveTo(-38, -84 + browLift, -10, -70 + browLift); c.stroke();
      c.beginPath(); c.moveTo(18, -60 + browLift); c.quadraticCurveTo(42, -70 + browLift, 66, -56 + browLift); c.stroke();
      // animated lip-sync mouth
      const mo = mouthOpen(lTalking, 1);
      c.fillStyle = '#D62828'; c.strokeStyle = paper; c.lineWidth = 5;
      if (mo > 0.1) {
        c.beginPath(); c.ellipse(4, 52, 28, 10 + mo * 22, 0, 0, Math.PI * 2); c.fill(); c.stroke();
      } else {
        c.beginPath(); c.moveTo(-26, 48); c.quadraticCurveTo(4, 68 + move * 10, 34, 48); c.stroke();
      }
      // cute cartoon shoes
      c.fillStyle = '#0B0B0F';
      c.beginPath(); c.ellipse(-52, 162, 34, 18, -0.1, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.ellipse(52, 162, 34, 18, 0.1, 0, Math.PI * 2); c.fill();
      c.restore();

      // inner fist-bump arm
      arm3D(lx + 112 * sl, ly + 35, lx + 148 * sl, ly + 62 - 35 * move, lx + 168 * sl + 74 * move, ly - 6 - 38 * move, '#323542');
    }

    // ---- RIGHT CHARACTER: 3D-shaded realistic cartoon "Logic / Engineer" block ----
    const sr = ent(0.16);
    drawShadow(rx, by + 202, 155, sr);
    if (sr > 0) {
      const ry = by + bob(4);
      const leanR = -0.06 * move + Math.cos(t24 * 2.4) * 0.03;
      // outer right gesturing arm
      const waveR = rTalking ? Math.sin(t24 * 11 + 2) * 26 : Math.cos(t24 * 3) * 8;
      arm3D(rx + 112 * sr, ry + 25, rx + 162 * sr, ry + 60 + waveR * 0.5, rx + 180 * sr, ry - 10 + waveR, '#323542');

      c.save(); c.translate(rx, ry); c.rotate(leanR); c.scale(sr * sqX(4), sr * sqY(4));
      // 3D beveled cartoon block with right-side depth extrusion + key gradient
      c.fillStyle = '#09090C';
      c.beginPath(); c.roundRect(-114, -184, 248, 360, 38); c.fill();
      const rg = c.createLinearGradient(-120, -190, 120, 170);
      rg.addColorStop(0, '#464A5E'); rg.addColorStop(0.35, '#20222E'); rg.addColorStop(0.85, '#111218'); rg.addColorStop(1, '#08080B');
      c.fillStyle = rg; c.strokeStyle = '#09090C'; c.lineWidth = 6;
      c.beginPath(); c.roundRect(-124, -190, 242, 358, 36); c.fill(); c.stroke();
      // top rim highlight
      c.strokeStyle = 'rgba(255,255,255,0.22)'; c.lineWidth = 6; c.lineCap = 'round';
      c.beginPath(); c.moveTo(-92, -176); c.lineTo(86, -176); c.stroke();
      // ruler ticks on right edge
      c.strokeStyle = g.rgba(paper, 0.75); c.lineWidth = 5;
      for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(116, -142 + i * 48); c.lineTo(i % 2 ? 96 : 84, -142 + i * 48); c.stroke(); }
      // expressive 3D cartoon square eyes + tracking pupils
      const lookRX = move > 0 ? -12 : Math.cos(t24 * 1.7) * 5;
      if (!blink(4)) {
        [[-72, -96], [10, -96]].forEach(([ex, ey]) => {
          c.fillStyle = paper; c.strokeStyle = '#09090C'; c.lineWidth = 4;
          c.beginPath(); c.roundRect(ex, ey, 48, 48, 12); c.fill(); c.stroke();
          c.fillStyle = '#0B0B0F'; c.beginPath(); c.roundRect(ex + 15 + lookRX * 0.55, ey + 14, 18, 20, 5); c.fill();
          c.fillStyle = '#FFFFFF'; c.beginPath(); c.arc(ex + 19 + lookRX * 0.55, ey + 18, 4, 0, Math.PI * 2); c.fill();
        });
      } else {
        c.fillStyle = paper; c.fillRect(-72, -74, 48, 8); c.fillRect(10, -74, 48, 8);
      }
      // eyebrows
      const browR = (rTalking ? -7 : 0) - move * 5;
      c.strokeStyle = gold; c.lineWidth = 7; c.lineCap = 'round';
      c.beginPath(); c.moveTo(-74, -112 + browR); c.lineTo(-24, -116 + browR); c.stroke();
      c.beginPath(); c.moveTo(10, -116 + browR); c.lineTo(60, -112 + browR); c.stroke();
      // animated lip-sync mouth
      const moR = mouthOpen(rTalking, 4);
      c.fillStyle = '#D62828'; c.strokeStyle = paper; c.lineWidth = 5;
      if (moR > 0.1) {
        c.beginPath(); c.roundRect(-38, 2, 70, 12 + moR * 24, 10); c.fill(); c.stroke();
      } else {
        c.beginPath(); c.moveTo(-36, 14); c.quadraticCurveTo(-2, 26 + move * 8, 32, 14); c.stroke();
      }
      // shoes
      c.fillStyle = '#0B0B0F';
      c.beginPath(); c.ellipse(-52, 174, 34, 18, -0.08, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.ellipse(52, 174, 34, 18, 0.08, 0, Math.PI * 2); c.fill();
      c.restore();

      // inner fist-bump arm
      arm3D(rx - 114 * sr, ry + 35, rx - 148 * sr, ry + 62 - 35 * move, rx - 168 * sr - 74 * move, ry - 6 - 38 * move, '#323542');
    }

    // Contact sparks + shockwave ring at the fist-bump
    if (t >= tb && t < tb + 0.65) {
      const cx = (lx + rx) / 2, cy = by - 44; const k = (t - tb) / 0.65; const r = g.rng(boil * 5 + 9);
      c.save();
      c.strokeStyle = g.rgba(gold, (1 - k) * 0.8); c.lineWidth = 6 * (1 - k) + 2;
      c.beginPath(); c.arc(cx, cy, 24 + 135 * k, 0, Math.PI * 2); c.stroke();
      c.strokeStyle = gold; c.lineWidth = 9; c.lineCap = 'round';
      for (let i = 0; i < 10; i++) {
        const a = (i / 10) * Math.PI * 2 + r() * 0.25, d0 = 36 + 95 * k, d1 = d0 + 54 * (1 - k);
        c.beginPath(); c.moveTo(cx + Math.cos(a) * d0, cy + Math.sin(a) * d0); c.lineTo(cx + Math.cos(a) * d1, cy + Math.sin(a) * d1); c.stroke();
      }
      c.restore();
    }

    // Character labels (kept cleanly separated)
    const lab = (s, x, d) => { if (s && t >= d) g.text(s, x, by + 262, { size: 58, weight: 800, color: paper }); };
    lab(L.label, S.x + S.w * 0.25, 0.25); lab(R.label, S.x + S.w * 0.75, 0.38);

    // Floating 3D speech bubbles
    const bubble = (s, x, y, d, left, seed) => {
      if (!s || t < d) return;
      const k = g.prog(t24, d, d + 0.22, E.outBack);
      const lines = g.wrap(s, 370, 42, 700);
      const w = Math.min(430, Math.max(...lines.map((ln) => g.measure(ln, 42, 700))) + 56), h = lines.length * 52 + 38;
      const fl = Math.sin(t24 * 4.2 + seed) * 6;
      c.save(); c.translate(x, y + fl); c.scale(k, k);
      c.fillStyle = 'rgba(0,0,0,0.28)'; c.beginPath(); c.roundRect(-w / 2 + 8, -h + 8, w, h, 22); c.fill();
      c.fillStyle = paper; c.strokeStyle = ink; c.lineWidth = 5;
      c.beginPath(); c.roundRect(-w / 2, -h, w, h, 22); c.fill(); c.stroke();
      c.fillStyle = paper; c.beginPath(); c.moveTo(left ? -20 : 20, -2); c.lineTo(left ? 10 : -10, 32); c.lineTo(left ? 30 : -30, -2); c.fill();
      lines.forEach((ln, i) => g.text(ln, 0, -h + 44 + i * 52, { size: 42, weight: 700, color: ink }));
      c.restore();
    };
    bubble(L.say, S.x + S.w * 0.27, by - 365, lSpeakT, true, 1);
    bubble(R.say, S.x + S.w * 0.73, by - 235, rSpeakT, false, 4);
  },
});
