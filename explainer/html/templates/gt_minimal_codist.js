/* gt_minimal_codist — 10x Minimalistic Luminous Vector Engine for Good Teacher.
 *
 * Visually reverse-engineered directly from real HD frames of:
 *   - Codist (w073xC1JBos @ 0:20 & 19:58): #0C1115 deep slate canvas (>85% negative space),
 *     delicate starfield dust, crisp 2.2px glowing outlines with 14% translucent tinted fills,
 *     animated rounded mini-tile matrices, sweeping gradient Bezier arcs, clean sans-serif.
 *   - Kurzgesagt (ujkD4SxPKOI): velvety multi-stop radial ambient blooms & rich color energy.
 *   - coilbook (NrX9To4bjFk): unmistakable friendly cause-and-effect number clarity.
 *
 * Pure deterministic function of `t`: zero wall-clock calls, seeded PRNG only.
 * Modes: hook_37x | habit_matrix | curve_compare | deep_example | takeaway_minimal
 * Topics: study | gym | sleep | eating | behavior
 */
(function () {
  'use strict';

  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const outCubic = (u) => 1 - Math.pow(1 - clamp(u), 3);
  const outQuart = (u) => 1 - Math.pow(1 - clamp(u), 4);
  const outBack = (u) => {
    const x = clamp(u), c1 = 1.45, c3 = c1 + 1;
    return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
  };
  const prog = (t, a, b, ease = outCubic) => ease(clamp((t - a) / Math.max(1e-6, b - a)));

  function rng(seed) {
    let s = seed >>> 0 || 1;
    return () => {
      s |= 0; s = (s + 0x6D2B79F5) | 0;
      let x = Math.imul(s ^ (s >>> 15), 1 | s);
      x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
      return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
    };
  }

  function hexRgba(hex, a) {
    const n = parseInt(hex.slice(1), 16);
    return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
  }

  // Exact Codist + Kurzgesagt extracted palette
  const PAL = {
    bg: '#0C1115',
    blue: '#4FA8FF',
    cyan: '#38D9E8',
    gold: '#F5B731',
    goldHi: '#FFD97D',
    green: '#34D399',
    violet: '#A78BFA',
    coral: '#F87171',
    white: '#F1F5F9',
    muted: '#7B8A9C',
    dimLine: 'rgba(148,163,184,0.16)',
  };

  const TOPIC_META = {
    study: { tag: 'STUDY · 20 MIN / DAY', sub: '120+ HRS DEEP MASTERY / YR', color: PAL.green },
    gym: { tag: 'GYM · +1 REP / SESSION', sub: 'STRENGTH COMPOUNDS YEARLY', color: PAL.gold },
    sleep: { tag: 'SLEEP · +15 MIN EARLIER', sub: 'SHARPER FOCUS & RECOVERY', color: PAL.violet },
    eating: { tag: 'DIET · 1 CLEAN SWAP / DAY', sub: '365 BETTER MEALS / YR', color: PAL.green },
    behavior: { tag: 'HABIT · 1 TINY SHIFT / DAY', sub: 'IDENTITY REWIRES IN 1 YR', color: PAL.blue },
  };

  // Calm #0C1115 canvas with ultra-delicate Codist floating starfield motes
  function drawCanvasBg(c, W, H, t, stars) {
    c.fillStyle = PAL.bg;
    c.fillRect(0, 0, W, H);
    // Subtle dark vignette at far corners
    const vg = c.createRadialGradient(W / 2, H * 0.46, W * 0.15, W / 2, H * 0.48, H * 0.66);
    vg.addColorStop(0, 'rgba(20, 30, 44, 0.24)');
    vg.addColorStop(1, 'rgba(5, 8, 12, 0.65)');
    c.fillStyle = vg;
    c.fillRect(0, 0, W, H);

    // Delicate drifting dust dots (exact Codist background texture)
    for (const s of stars) {
      const x = ((s.x + t * s.vx) % W + W) % W;
      const y = ((s.y + t * s.vy) % H + H) % H;
      const a = s.a * (0.65 + 0.35 * Math.sin(t * 1.4 + s.ph));
      c.fillStyle = `rgba(210, 226, 245, ${a.toFixed(3)})`;
      c.beginPath();
      c.arc(x, y, s.r, 0, Math.PI * 2);
      c.fill();
    }
  }

  // Velvety Kurzgesagt radial ambient bloom halo
  function drawVelvetHalo(c, x, y, r, hex, alpha = 0.24) {
    if (alpha <= 0.002 || r <= 2) return;
    const g = c.createRadialGradient(x, y, r * 0.04, x, y, r);
    g.addColorStop(0, hexRgba(hex, alpha));
    g.addColorStop(0.45, hexRgba(hex, alpha * 0.38));
    g.addColorStop(1, hexRgba(hex, 0));
    c.fillStyle = g;
    c.beginPath();
    c.arc(x, y, r, 0, Math.PI * 2);
    c.fill();
  }

  // Signature Codist translucent pill node (thin 2.4px luminous outline + 14% fill)
  function drawCodistPill(c, cx, cy, w, h, hex, label, opts = {}) {
    const scale = opts.scale !== undefined ? opts.scale : 1;
    const alpha = opts.alpha !== undefined ? opts.alpha : 1;
    if (alpha <= 0.01 || scale <= 0.01) return;
    const rad = opts.radius !== undefined ? opts.radius : Math.min(20, h * 0.42);
    c.save();
    c.translate(cx, cy);
    c.scale(scale, scale);
    c.globalAlpha = alpha;

    if (opts.halo) {
      drawVelvetHalo(c, 0, 0, Math.max(w, h) * 0.9, hex, opts.halo);
    }
    c.fillStyle = hexRgba(hex, opts.fillAlpha !== undefined ? opts.fillAlpha : 0.13);
    c.strokeStyle = hex;
    c.lineWidth = opts.lw || 2.5;
    c.shadowColor = hexRgba(hex, 0.55);
    c.shadowBlur = opts.glow || 14;
    c.beginPath();
    c.roundRect(-w / 2, -h / 2, w, h, rad);
    c.fill();
    c.stroke();
    c.shadowBlur = 0;

    if (label) {
      const fs = opts.fontSize || 38;
      const ly = opts.labelY !== undefined ? opts.labelY : (opts.sub ? -Math.max(16, fs * 0.28) : 1);
      c.fillStyle = opts.textColor || PAL.white;
      c.font = `${opts.weight || 700} ${fs}px ${opts.mono ? "'IBM Plex Mono', monospace" : "'Archivo', sans-serif"}`;
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillText(label, 0, ly);
    }
    if (opts.sub) {
      const fs = opts.fontSize || 38;
      const sy = opts.subY !== undefined ? opts.subY : Math.max(24, fs * 0.46);
      c.fillStyle = hexRgba(PAL.white, 0.72);
      c.font = `600 ${opts.subSize || 22}px 'IBM Plex Mono', monospace`;
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillText(opts.sub, 0, sy);
    }
    c.restore();
  }

  // Smooth progressive Bezier arc with optional traveling Codist data-pulse bead
  function drawProgressiveArc(c, x0, y0, cx, cy, x1, y1, u, hex, lw = 3.0, arrow = true, pulsePhase = -1) {
    u = clamp(u);
    if (u <= 0.01) return;
    const steps = 36;
    const maxS = Math.max(1, Math.round(steps * u));
    c.save();
    c.strokeStyle = hex;
    c.lineWidth = lw;
    c.lineCap = 'round';
    c.shadowColor = hexRgba(hex, 0.6);
    c.shadowBlur = 12;
    c.beginPath();
    let px = x0, py = y0, prevX = x0, prevY = y0;
    for (let i = 0; i <= maxS; i++) {
      const k = (i / steps);
      const inv = 1 - k;
      const x = inv * inv * x0 + 2 * inv * k * cx + k * k * x1;
      const y = inv * inv * y0 + 2 * inv * k * cy + k * k * y1;
      if (i === 0) c.moveTo(x, y); else c.lineTo(x, y);
      prevX = px; prevY = py; px = x; py = y;
    }
    c.stroke();

    if (arrow && u > 0.15) {
      const ang = Math.atan2(py - prevY, px - prevX);
      const ah = 13;
      c.fillStyle = hex;
      c.beginPath();
      c.moveTo(px, py);
      c.lineTo(px - ah * Math.cos(ang - 0.45), py - ah * Math.sin(ang - 0.45));
      c.lineTo(px - ah * Math.cos(ang + 0.45), py - ah * Math.sin(ang + 0.45));
      c.closePath();
      c.fill();
    }

    if (pulsePhase >= 0 && u >= 0.98) {
      const k = pulsePhase - Math.floor(pulsePhase);
      const inv = 1 - k;
      const bx = inv * inv * x0 + 2 * inv * k * cx + k * k * x1;
      const by = inv * inv * y0 + 2 * inv * k * cy + k * k * y1;
      c.shadowBlur = 14;
      c.shadowColor = hex;
      c.fillStyle = '#FFFFFF';
      c.globalAlpha = Math.sin(k * Math.PI) * 0.9;
      c.beginPath();
      c.arc(bx, by, 4.5, 0, Math.PI * 2);
      c.fill();
    }
    c.restore();
  }

  // Minimalist glowing translucent topic icon (Codist's iconic vector-silhouette charm!)
  function drawTopicIcon(c, topic, cx, cy, r, hex, alpha, t) {
    if (alpha <= 0.01) return;
    c.save();
    c.translate(cx, cy + Math.sin(t * 2.2) * 4);
    c.globalAlpha = alpha;
    drawVelvetHalo(c, 0, 0, r * 2.1, hex, 0.22);
    c.strokeStyle = hex;
    c.fillStyle = hexRgba(hex, 0.15);
    c.lineWidth = 2.8;
    c.lineCap = 'round';
    c.lineJoin = 'round';
    c.shadowColor = hexRgba(hex, 0.55);
    c.shadowBlur = 12;

    if (topic === 'gym') {
      // Minimalist glowing dumbbell
      c.beginPath(); c.roundRect(-r * 0.82, -r * 0.42, r * 0.28, r * 0.84, 7); c.fill(); c.stroke();
      c.beginPath(); c.roundRect(r * 0.54, -r * 0.42, r * 0.28, r * 0.84, 7); c.fill(); c.stroke();
      c.beginPath(); c.moveTo(-r * 0.54, 0); c.lineTo(r * 0.54, 0); c.lineWidth = 6; c.stroke();
    } else if (topic === 'sleep') {
      // Minimalist crescent moon + serene sparkle
      c.beginPath();
      c.arc(0, 0, r * 0.62, 0.55, Math.PI * 1.85);
      c.quadraticCurveTo(-r * 0.1, -r * 0.05, r * 0.52, r * 0.32);
      c.closePath(); c.fill(); c.stroke();
    } else if (topic === 'eating') {
      // Minimalist luminous leaf / clean nutrition
      c.beginPath();
      c.moveTo(-r * 0.55, r * 0.45);
      c.quadraticCurveTo(-r * 0.55, -r * 0.55, r * 0.6, -r * 0.55);
      c.quadraticCurveTo(r * 0.55, r * 0.55, -r * 0.55, r * 0.45);
      c.fill(); c.stroke();
      c.beginPath(); c.moveTo(-r * 0.45, r * 0.38); c.lineTo(r * 0.28, -r * 0.28); c.stroke();
    } else if (topic === 'behavior') {
      // Interconnected neural nodes (Codist style!)
      const pts = [[-r * 0.52, 0], [0, -r * 0.48], [0, r * 0.48], [r * 0.56, 0]];
      c.beginPath();
      c.moveTo(pts[0][0], pts[0][1]); c.lineTo(pts[1][0], pts[1][1]); c.lineTo(pts[3][0], pts[3][1]);
      c.moveTo(pts[0][0], pts[0][1]); c.lineTo(pts[2][0], pts[2][1]); c.lineTo(pts[3][0], pts[3][1]);
      c.stroke();
      for (const [px, py] of pts) { c.beginPath(); c.arc(px, py, 10, 0, Math.PI * 2); c.fill(); c.stroke(); }
    } else {
      // Default 'study': crisp translucent open book + rising idea spark
      c.beginPath();
      c.moveTo(0, -r * 0.32);
      c.quadraticCurveTo(-r * 0.48, -r * 0.52, -r * 0.85, -r * 0.26);
      c.lineTo(-r * 0.85, r * 0.46);
      c.quadraticCurveTo(-r * 0.45, r * 0.25, 0, r * 0.44);
      c.closePath(); c.fill(); c.stroke();

      c.beginPath();
      c.moveTo(0, -r * 0.32);
      c.quadraticCurveTo(r * 0.48, -r * 0.52, r * 0.85, -r * 0.26);
      c.lineTo(r * 0.85, r * 0.46);
      c.quadraticCurveTo(r * 0.45, r * 0.25, 0, r * 0.44);
      c.closePath(); c.fill(); c.stroke();

      // Delicate glowing knowledge spark above the open pages
      const sp = 0.75 + 0.25 * Math.sin(t * 5);
      c.fillStyle = PAL.goldHi;
      c.shadowColor = PAL.gold;
      c.shadowBlur = 16;
      c.beginPath(); c.arc(0, -r * 0.64, 6.5 * sp, 0, Math.PI * 2); c.fill();
    }
    c.restore();
  }

  // Crisp green Codist checkmark badge
  function drawCheck(c, cx, cy, size, alpha) {
    if (alpha <= 0.01) return;
    c.save();
    c.globalAlpha = alpha;
    c.strokeStyle = PAL.green;
    c.lineWidth = 4.5;
    c.lineCap = 'round';
    c.lineJoin = 'round';
    c.shadowColor = hexRgba(PAL.green, 0.7);
    c.shadowBlur = 12;
    c.beginPath();
    c.moveTo(cx - size * 0.45, cy + size * 0.05);
    c.lineTo(cx - size * 0.1, cy + size * 0.42);
    c.lineTo(cx + size * 0.52, cy - size * 0.38);
    c.stroke();
    c.restore();
  }

  // ---------------------------------------------------------------- Mode 1: 5-Second Minimalistic 1% = 37.78x Master Hook
  function renderHook37x(g, c, W, H, t, dur, p, cueBoost) {
    const topic = p.topic || 'study';
    const meta = TOPIC_META[topic] || TOPIC_META.study;
    const cx = W / 2;
    const d = Math.max(2.5, dur);

    // Cue-synced beat anchors with clean normalized fallbacks so animation hits spoken beats
    const cClimax = g.cue && g.cue('climax');
    const cHabit = g.cue && g.cue('habit');
    const tClimax = cClimax ? cClimax.t : d * 0.40;
    const tHabit = cHabit ? cHabit.t : d * 0.78;
    const tCurveEnd = Math.min(d * 0.66, Math.max(d * 0.46, tClimax + 0.55));
    const tPillStart = Math.max(d * 0.24, tClimax - 0.32);

    // 1. Calm Hook Opening: "+1% / DAY" luminous Codist pill + glowing topic icon
    const pTop = prog(t, 0.02 * d, 0.14 * d, outBack);
    const aTop = prog(t, 0.0, 0.08 * d);
    drawCodistPill(c, cx - 105, 310, 336, 98, PAL.blue, '+1% / DAY', {
      scale: lerp(0.86, 1.0, pTop), alpha: aTop, fontSize: 44, weight: 800, halo: 0.24,
    });
    drawTopicIcon(c, topic, cx + 195, 310, 56, PAL.cyan, prog(t, 0.05 * d, 0.16 * d), t);
    drawCheck(c, cx + 258, 254, 24, prog(t, 0.12 * d, 0.22 * d));

    // Smooth curved Codist arrows connecting "+1% / DAY" & icon into the compounding chart
    drawProgressiveArc(c, cx - 105, 368, cx - 180, 444, cx - 285, 514, prog(t, 0.10 * d, 0.24 * d), PAL.blue, 2.8, true, t * 0.65);
    drawProgressiveArc(c, cx + 195, 378, cx + 235, 444, cx + 280, 514, prog(t, 0.13 * d, 0.27 * d), PAL.cyan, 2.8, true, t * 0.65 + 0.35);

    // 2. Minimalistic Compounding Chart + Codist Tile Matrix (Day 1 -> Day 365)
    const boxX = 110, boxY = 530, boxW = W - 220, boxH = 540;
    const chartA = prog(t, 0.14 * d, 0.25 * d);
    if (chartA > 0.01) {
      c.save();
      c.globalAlpha = chartA;
      // Ultra-clean faint axis lines (zero clutter!)
      const axX0 = boxX + 44, axX1 = boxX + boxW - 44;
      const axY0 = boxY + boxH - 68, axY1 = boxY + 64;
      c.strokeStyle = PAL.dimLine;
      c.lineWidth = 2;
      c.beginPath(); c.moveTo(axX0, axY1); c.lineTo(axX0, axY0); c.lineTo(axX1, axY0); c.stroke();

      // Faint dashed linear baseline "0% = 1.0×" positioned cleanly on LEFT dark negative space
      const baseP = prog(t, 0.18 * d, 0.34 * d);
      c.save();
      c.setLineDash([10, 10]);
      c.strokeStyle = 'rgba(148,163,184,0.34)';
      c.lineWidth = 2.4;
      c.beginPath();
      c.moveTo(axX0, axY0 - 26);
      c.lineTo(lerp(axX0, axX1, baseP), axY0 - 26);
      c.stroke();
      c.restore();
      if (baseP > 0.55) {
        const lblA = prog(baseP, 0.55, 1.0);
        c.save();
        c.globalAlpha *= lblA;
        c.fillStyle = PAL.muted;
        c.font = "600 22px 'IBM Plex Mono', monospace";
        c.textAlign = 'left';
        c.textBaseline = 'middle';
        c.fillText('0% = 1.0×', axX0 + 18, axY0 - 90);
        c.strokeStyle = 'rgba(148,163,184,0.36)';
        c.lineWidth = 1.8;
        c.beginPath();
        c.moveTo(axX0 + 54, axY0 - 72);
        c.lineTo(axX0 + 54, axY0 - 38);
        c.stroke();
        c.restore();
      }

      // Codist-style 12-column glowing tile matrix bars beneath the curve (Days 1..365)
      const cols = 12;
      const colSpan = (axX1 - axX0 - 40) / (cols - 1);
      const waveU = prog(t, 0.19 * d, tCurveEnd - 0.10, outCubic);
      for (let i = 0; i < cols; i++) {
        const frac = i / (cols - 1);
        const dayRatio = Math.pow(1.01, frac * 365) / 37.78;
        const maxTiles = Math.max(1, Math.round(dayRatio * 10));
        const colProg = clamp((waveU * 1.25 - frac * 0.75) / 0.35);
        const tx = axX0 + 20 + i * colSpan;
        const colHex = i < 4 ? PAL.blue : (i < 8 ? PAL.green : PAL.gold);
        for (let r = 0; r < maxTiles; r++) {
          const tileA = clamp(colProg * maxTiles - r);
          if (tileA <= 0.02) continue;
          const tw = 34, th = 22, gap = 7;
          const ty = axY0 - 18 - r * (th + gap);
          c.fillStyle = hexRgba(colHex, 0.18 + 0.42 * tileA);
          c.strokeStyle = hexRgba(colHex, 0.85 * tileA);
          c.lineWidth = 1.6;
          c.beginPath();
          c.roundRect(tx - tw / 2, ty - th, tw, th, 5);
          c.fill();
          c.stroke();
        }
      }

      // Silky glowing exponential curve 1.01^n sweeping smoothly over the tile matrix
      const curveU = prog(t, 0.21 * d, tCurveEnd, outQuart);
      if (curveU > 0.01) {
        const N = 60;
        const endN = Math.max(1, Math.round(N * curveU));
        const grad = c.createLinearGradient(axX0, axY0, axX1, axY1);
        grad.addColorStop(0, PAL.blue);
        grad.addColorStop(0.55, PAL.green);
        grad.addColorStop(1, PAL.goldHi);
        c.strokeStyle = grad;
        c.lineWidth = 5.5;
        c.lineCap = 'round';
        c.shadowColor = hexRgba(PAL.gold, 0.72);
        c.shadowBlur = 18;
        c.beginPath();
        let lx = axX0, ly = axY0 - 26;
        for (let i = 0; i <= endN; i++) {
          const u = i / N;
          const x = lerp(axX0 + 14, axX1 - 10, u);
          const normY = (Math.pow(1.01, u * 365) - 1) / 36.78;
          const y = lerp(axY0 - 26, axY1 + 20, normY);
          if (i === 0) c.moveTo(x, y); else c.lineTo(x, y);
          lx = x; ly = y;
        }
        c.stroke();
        c.shadowBlur = 0;

        // Luminous leading spark orb at the curve tip (Kurzgesagt polish!)
        drawVelvetHalo(c, lx, ly, 76 + cueBoost * 28, PAL.gold, 0.45);
        c.fillStyle = '#FFFDF5';
        c.beginPath(); c.arc(lx, ly, 9 + cueBoost * 3, 0, Math.PI * 2); c.fill();
      }

      // Clean minimal X-axis labels
      c.fillStyle = PAL.muted;
      c.font = "600 22px 'IBM Plex Mono', monospace";
      c.textAlign = 'left'; c.fillText('Day 1', axX0 + 6, axY0 + 34);
      c.textAlign = 'center'; c.fillText('Day 180', (axX0 + axX1) / 2, axY0 + 34);
      c.textAlign = 'right'; c.fillStyle = PAL.goldHi; c.fillText('Day 365', axX1 - 4, axY0 + 34);
      c.restore();
    }

    // 3. The Climax Reveal: Velvet Golden Halo + "1.01³⁶⁵ = 37.78×" (generous vertical spacing!)
    const climaxU = prog(t, tPillStart, Math.min(d * 0.72, tPillStart + 0.95), outQuart);
    const val = 1 + 36.78 * climaxU;
    const pillPop = prog(t, tPillStart, tPillStart + 0.50, outBack);
    if (pillPop > 0.01) {
      drawVelvetHalo(c, cx - 80, 685, 330 + cueBoost * 45, PAL.gold, 0.28 * prog(t, tPillStart + 0.1, tPillStart + 0.7));
      drawCodistPill(c, cx - 105, 685, 510, 174, PAL.gold, `${val.toFixed(2)}×`, {
        scale: lerp(0.84, 1.0 + cueBoost * 0.03, pillPop),
        alpha: prog(t, tPillStart, tPillStart + 0.32),
        fontSize: 82,
        labelY: -22,
        weight: 800,
        textColor: PAL.goldHi,
        sub: '1.01³⁶⁵  IN ONE YEAR',
        subSize: 22,
        subY: 46,
        halo: 0.22,
        lw: 3.0,
      });
    }

    // 4. Concrete 1% Real-Life Example Teaser Pill synced to spoken habit word
    const tExArcStart = Math.max(tCurveEnd - 0.15, tHabit - 0.60);
    const exArc = prog(t, tExArcStart, Math.max(tExArcStart + 0.30, tHabit - 0.10));
    drawProgressiveArc(c, cx, 1086, cx, 1142, cx, 1190, exArc, meta.color, 3.0, true, t * 0.8);
    const tExPop = Math.max(tExArcStart + 0.15, tHabit - 0.20);
    const exPop = prog(t, tExPop, Math.min(d - 0.12, tExPop + 0.45), outBack);
    drawCodistPill(c, cx, 1266, 690, 126, meta.color, p.example_tag || meta.tag, {
      scale: lerp(0.88, 1.0 + cueBoost * 0.02, exPop),
      alpha: prog(t, tExPop, tExPop + 0.28),
      fontSize: 34,
      labelY: -18,
      weight: 800,
      sub: p.example_sub || meta.sub,
      subSize: 21,
      subY: 26,
      halo: 0.20,
    });
  }

  // ---------------------------------------------------------------- Mode 2: Deep Example / Habit Matrix (for full episodes)
  function renderDeepExample(c, W, H, t, dur, p, cueBoost) {
    const topic = p.topic || 'study';
    const meta = TOPIC_META[topic] || TOPIC_META.study;
    const cx = W / 2;

    drawTopicIcon(c, topic, cx, 360, 74, meta.color, prog(t, 0.08, 0.65), t);
    drawCodistPill(c, cx, 540, 720, 104, PAL.blue, p.headline || meta.tag, {
      scale: lerp(0.88, 1.0, prog(t, 0.2, 0.75, outBack)),
      alpha: prog(t, 0.15, 0.55),
      fontSize: 38,
      weight: 800,
      halo: 0.22,
    });

    const steps = p.steps || [
      { label: 'Day 1', detail: '20 min focus', color: PAL.blue },
      { label: 'Day 30', detail: 'Automatic trigger', color: PAL.cyan },
      { label: 'Day 180', detail: '60 hrs deep skill', color: PAL.green },
      { label: 'Day 365', detail: '37.78× compounding', color: PAL.gold },
    ];
    for (let i = 0; i < steps.length; i++) {
      const y = 730 + i * 165;
      const st = steps[i];
      const col = st.color || PAL.gold;
      const ap = prog(t, 0.55 + i * 0.45, 1.05 + i * 0.45, outBack);
      if (i > 0) {
        drawProgressiveArc(c, cx, y - 108, cx, y - 78, cx, y - 56, prog(t, 0.45 + i * 0.45, 0.85 + i * 0.45), col, 2.6, true);
      }
      drawCodistPill(c, cx, y, 660, 104, col, `${st.label}  —  ${st.detail}`, {
        scale: lerp(0.88, 1.0 + (i === steps.length - 1 ? cueBoost * 0.03 : 0), ap),
        alpha: prog(t, 0.50 + i * 0.45, 0.90 + i * 0.45),
        fontSize: 32,
        weight: 700,
        halo: i === steps.length - 1 ? 0.26 : 0.12,
      });
    }
  }

  MX.template('gt_minimal_codist', {
    fluid: true,
    init(g, p) {
      const W = g.ctx.canvas.width, H = g.ctx.canvas.height;
      const r = rng(Number(p.seed || 101));
      const stars = [];
      for (let i = 0; i < 95; i++) {
        stars.push({
          x: r() * W, y: r() * H, r: 0.9 + r() * 1.9,
          a: 0.08 + r() * 0.18, vx: (r() - 0.5) * 7, vy: -3 - r() * 8, ph: r() * 6.28,
        });
      }
      return { stars };
    },
    render(g, t, dur, p, st) {
      const c = g.ctx, W = c.canvas.width, H = c.canvas.height;
      const cueBoost = (g.cues || []).reduce((mx, q) => Math.max(mx, g.cueFlash(q.id, t, 0.35)), 0);
      drawCanvasBg(c, W, H, t, st.stars);

      const mode = p.mode || 'hook_37x';
      if (mode === 'deep_example') {
        renderDeepExample(c, W, H, t, dur, p, cueBoost);
      } else {
        renderHook37x(g, c, W, H, t, dur, p, cueBoost);
      }
    },
  });
})();
