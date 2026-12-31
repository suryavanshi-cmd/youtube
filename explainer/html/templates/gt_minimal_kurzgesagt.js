/* gt_minimal_kurzgesagt — Version 2: 10x Kurzgesagt Cosmic Minimalism x Codist Kinetic Arcs.
 *
 * Designed as a distinct, box-free cinematic minimalist alternative to gt_minimal_codist:
 *   - Deep cosmic indigo-slate canvas (#090C1C -> #14193A) with floating dust & subtle halos.
 *   - ONE iconic centerpiece per beat (true editorial minimalism — zero stacked boxes!).
 *   - Beat 1: 365-day Cosmic Orbital Dial + Kurzgesagt electric +1% spark + shockwave rings.
 *   - Beat 2: Multi-Head Codist luminous rainbow arcs + exponential light spires + blazing
 *             borderless monumental "37.78x" solar corona + drifting embers.
 *   - Beat 3: Volumetric isometric open book (or gym/sleep/eating/behavior hero) projecting a
 *             glowing beam of ascending knowledge sparks into a neural constellation.
 *
 * Pure deterministic function of `t`: seeded PRNG only, zero wall-clock state.
 * Modes: hook_37x_v2 | topic_story_v2
 * Topics: study | gym | sleep | eating | behavior
 */
(function () {
  'use strict';

  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const outCubic = (u) => 1 - Math.pow(1 - clamp(u), 3);
  const inCubic = (u) => { const x = clamp(u); return x * x * x; };
  const outQuart = (u) => 1 - Math.pow(1 - clamp(u), 4);
  const inOutCubic = (u) => {
    const x = clamp(u);
    return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  };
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
    return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${clamp(a, 0, 1).toFixed(4)})`;
  }

  const PAL = {
    bgDeep: '#080B1A',
    bgMid: '#13193B',
    cyan: '#26E8FF',
    blue: '#4D96FF',
    gold: '#FFB81C',
    goldHi: '#FFE599',
    coral: '#FF4D79',
    emerald: '#2CE8A2',
    violet: '#9D7BFF',
    white: '#F6F8FF',
    muted: '#8D9EC2',
  };

  const TOPIC_COPY = {
    study: { title: 'STUDY · 20 MIN / DAY', sub: '1% DAILY  →  120+ HOURS / YEAR', accent: PAL.emerald },
    gym: { title: 'GYM · +1 REP / SESSION', sub: '1% DAILY  →  UNSTOPPABLE STRENGTH', accent: PAL.gold },
    sleep: { title: 'SLEEP · 15 MIN EARLIER', sub: '1% DAILY  →  DEEP BRAIN RECOVERY', accent: PAL.violet },
    eating: { title: 'EAT · 1 CLEAN SWAP / DAY', sub: '1% DAILY  →  365 BETTER MEALS', accent: PAL.emerald },
    behavior: { title: 'HABIT · 1 TINY CUE / DAY', sub: '1% DAILY  →  NEW IDENTITY IN 1 YR', accent: PAL.cyan },
  };

  function drawVelvetBloom(c, x, y, r, hex, alpha) {
    if (alpha <= 0.002 || r <= 2) return;
    const g = c.createRadialGradient(x, y, r * 0.03, x, y, r);
    g.addColorStop(0, hexRgba(hex, alpha));
    g.addColorStop(0.42, hexRgba(hex, alpha * 0.42));
    g.addColorStop(0.75, hexRgba(hex, alpha * 0.12));
    g.addColorStop(1, hexRgba(hex, 0));
    c.fillStyle = g;
    c.beginPath();
    c.arc(x, y, r, 0, Math.PI * 2);
    c.fill();
  }

  function drawCosmicBg(c, W, H, t, stars, warmMix) {
    // Rich Kurzgesagt cosmic indigo backdrop with gentle solar warmth during climax
    const bg = c.createRadialGradient(W / 2, H * 0.42, 40, W / 2, H * 0.46, H * 0.68);
    bg.addColorStop(0, warmMix > 0.05 ? '#1B1A3A' : PAL.bgMid);
    bg.addColorStop(0.55, '#0C1026');
    bg.addColorStop(1, PAL.bgDeep);
    c.fillStyle = bg;
    c.fillRect(0, 0, W, H);

    // Subtle cosmic ambient wash
    if (warmMix > 0.01) {
      drawVelvetBloom(c, W / 2, H * 0.40, W * 0.72, PAL.gold, 0.18 * warmMix);
      drawVelvetBloom(c, W * 0.22, H * 0.52, W * 0.42, PAL.coral, 0.10 * warmMix);
    } else {
      drawVelvetBloom(c, W / 2, H * 0.42, W * 0.55, PAL.blue, 0.11);
    }

    // Ultra-delicate cosmic starfield motes
    for (const s of stars) {
      const x = ((s.x + t * s.vx) % W + W) % W;
      const y = ((s.y + t * s.vy) % H + H) % H;
      const tw = 0.55 + 0.45 * Math.sin(t * 2.1 + s.ph);
      c.fillStyle = `rgba(218, 232, 255, ${(s.a * tw).toFixed(3)})`;
      c.beginPath();
      c.arc(x, y, s.r, 0, Math.PI * 2);
      c.fill();
    }
  }

  // ---------------------------------------------------------------- Beat 1: Kurzgesagt 365-Day Orbital Dial + Lightning Spark
  function drawBeatOrbital(c, cx, cy, t, beatIn, beatOut, orbitProg, boltU, cuePulse) {
    const alpha = beatIn * (1 - beatOut);
    if (alpha <= 0.01) return;
    const sc = lerp(0.90, 1.0, beatIn) * lerp(1.0, 1.16, beatOut);
    c.save();
    c.globalAlpha = alpha;

    // Borderless luxury headline floating cleanly above the dial
    c.save();
    const headY = cy - 445 - beatOut * 45;
    c.shadowColor = hexRgba(PAL.cyan, 0.55);
    c.shadowBlur = 24;
    c.fillStyle = PAL.white;
    c.font = "800 104px 'Archivo', sans-serif";
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText('+1%', cx, headY);
    c.shadowBlur = 0;

    c.fillStyle = PAL.cyan;
    c.font = "600 24px 'IBM Plex Mono', monospace";
    c.fillText('EVERY  SINGLE  DAY', cx, headY + 76);
    c.restore();

    // Centered cosmic orbital dial
    c.save();
    c.translate(cx, cy);
    c.scale(sc, sc);

    const R = 268;
    // Outer faint atmospheric halo rings
    c.strokeStyle = hexRgba(PAL.blue, 0.14);
    c.lineWidth = 1.6;
    c.beginPath(); c.arc(0, 0, R + 46, 0, Math.PI * 2); c.stroke();
    c.beginPath(); c.arc(0, 0, R - 46, 0, Math.PI * 2); c.stroke();

    // 72 crisp radial day ticks around the 365-day dial
    const ticks = 72;
    const litTicks = Math.floor(orbitProg * ticks);
    for (let i = 0; i < ticks; i++) {
      const a = -Math.PI / 2 + (i / ticks) * Math.PI * 2;
      const isLit = i <= litTicks;
      const major = i % 6 === 0;
      const r0 = R - (major ? 16 : 9);
      const r1 = R + (major ? 16 : 9);
      c.strokeStyle = isLit
        ? (i / ticks > 0.65 ? PAL.gold : PAL.cyan)
        : 'rgba(141, 158, 194, 0.24)';
      c.lineWidth = isLit ? (major ? 3.2 : 2.2) : 1.5;
      c.beginPath();
      c.moveTo(Math.cos(a) * r0, Math.sin(a) * r0);
      c.lineTo(Math.cos(a) * r1, Math.sin(a) * r1);
      c.stroke();
    }

    // Active glowing orbital sweep arc
    if (orbitProg > 0.01) {
      const a0 = -Math.PI / 2;
      const a1 = a0 + orbitProg * Math.PI * 2;
      const ag = c.createLinearGradient(-R, -R, R, R);
      ag.addColorStop(0, PAL.cyan);
      ag.addColorStop(0.55, PAL.emerald);
      ag.addColorStop(1, PAL.gold);
      c.strokeStyle = ag;
      c.lineWidth = 5.5;
      c.lineCap = 'round';
      c.shadowColor = hexRgba(PAL.cyan, 0.7);
      c.shadowBlur = 18;
      c.beginPath();
      c.arc(0, 0, R, a0, a1);
      c.stroke();
      c.shadowBlur = 0;

      // Orbiting comet head
      const hx = Math.cos(a1) * R, hy = Math.sin(a1) * R;
      drawVelvetBloom(c, hx, hy, 56, PAL.gold, 0.55);
      c.fillStyle = '#FFFFFF';
      c.beginPath(); c.arc(hx, hy, 8.5, 0, Math.PI * 2); c.fill();
    }

    // Kurzgesagt electric spark bolt striking the core on "+1%" cue!
    if (boltU > 0.01 && boltU < 0.99) {
      const bAlpha = Math.sin(boltU * Math.PI);
      c.save();
      c.globalAlpha *= bAlpha;
      c.strokeStyle = PAL.cyan;
      c.lineWidth = 5;
      c.lineJoin = 'round';
      c.lineCap = 'round';
      c.shadowColor = PAL.cyan;
      c.shadowBlur = 22;
      c.beginPath();
      c.moveTo(0, -R - 20);
      c.lineTo(22, -R * 0.62);
      c.lineTo(-18, -R * 0.30);
      c.lineTo(4, -22);
      c.stroke();
      c.restore();

      // Expanding circular shockwave ripple from core
      const ripR = lerp(28, R * 0.88, outQuart(boltU));
      c.strokeStyle = hexRgba(PAL.cyan, 0.75 * (1 - boltU));
      c.lineWidth = 3.2;
      c.beginPath();
      c.arc(0, 0, ripR, 0, Math.PI * 2);
      c.stroke();
    }

    // Velvety Kurzgesagt Core Orb (grows subtly as +1% accumulates)
    const coreR = lerp(34, 52, orbitProg) + cuePulse * 10;
    drawVelvetBloom(c, 0, 0, coreR * 3.8, PAL.cyan, 0.42);
    const orbG = c.createRadialGradient(-coreR * 0.28, -coreR * 0.28, 3, 0, 0, coreR);
    orbG.addColorStop(0, '#FFFFFF');
    orbG.addColorStop(0.35, PAL.cyan);
    orbG.addColorStop(1, '#1253B8');
    c.fillStyle = orbG;
    c.beginPath();
    c.arc(0, 0, coreR, 0, Math.PI * 2);
    c.fill();

    // Clean live day counter beneath core
    const dayNum = Math.max(1, Math.min(365, Math.round(1 + orbitProg * 364)));
    c.fillStyle = PAL.muted;
    c.font = "600 24px 'IBM Plex Mono', monospace";
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText(`DAY ${dayNum} / 365`, 0, R + 76);

    c.restore();
    c.restore();
  }

  // ---------------------------------------------------------------- Beat 2: Monumental 37.78x Solar Corona + Codist Multi-Head Arcs
  function drawBeatClimax37x(c, W, cx, cy, t, beatIn, beatOut, countU, cuePulse, embers) {
    const alpha = beatIn * (1 - beatOut);
    if (alpha <= 0.01) return;
    c.save();
    c.globalAlpha = alpha;

    // 1. Kurzgesagt Velvety Solar Corona behind the 37.78x monument
    const coronaR = lerp(180, 440, beatIn) + cuePulse * 48;
    drawVelvetBloom(c, cx, cy - 30, coronaR, PAL.gold, 0.44);
    drawVelvetBloom(c, cx, cy - 30, coronaR * 0.55, PAL.goldHi, 0.28);

    // Subtle concentric golden orbital rings rotating gently
    c.save();
    c.translate(cx, cy - 30);
    c.rotate(t * 0.16);
    c.strokeStyle = hexRgba(PAL.gold, 0.22);
    c.lineWidth = 1.8;
    c.setLineDash([12, 16]);
    c.beginPath(); c.arc(0, 0, 315, 0, Math.PI * 2); c.stroke();
    c.setLineDash([]);
    c.strokeStyle = hexRgba(PAL.coral, 0.18);
    c.beginPath(); c.arc(0, 0, 375, 0, Math.PI * 2); c.stroke();
    c.restore();

    // 2. Codist Multi-Head Attention Luminous Sweeping Arcs bridging 1x -> 37.78x below!
    const arcY = cy + 255;
    const xL = 135, xR = W - 135;
    const arcColors = [PAL.cyan, PAL.emerald, PAL.violet, PAL.coral, PAL.gold];
    for (let i = 0; i < arcColors.length; i++) {
      const u = prog(beatIn, i * 0.07, 0.55 + i * 0.08, outCubic);
      if (u <= 0.01) continue;
      const sx = lerp(xL, xL + 210, i / (arcColors.length - 1));
      const ex = lerp(xR - 140, xR, i / (arcColors.length - 1));
      const peakH = 85 + i * 32;
      const steps = 32;
      const maxS = Math.max(1, Math.round(steps * u));
      c.save();
      c.strokeStyle = hexRgba(arcColors[i], 0.72);
      c.lineWidth = i === arcColors.length - 1 ? 3.8 : 2.3;
      c.lineCap = 'round';
      c.shadowColor = hexRgba(arcColors[i], 0.6);
      c.shadowBlur = 10;
      c.beginPath();
      for (let s = 0; s <= maxS; s++) {
        const k = s / steps;
        const inv = 1 - k;
        const x = inv * inv * sx + 2 * inv * k * ((sx + ex) / 2) + k * k * ex;
        const y = inv * inv * arcY + 2 * inv * k * (arcY - peakH) + k * k * arcY;
        if (s === 0) c.moveTo(x, y); else c.lineTo(x, y);
      }
      c.stroke();
      c.restore();
    }

    // Minimalist glowing exponential light-pillar horizon beneath the arcs
    const cols = 16;
    const span = (xR - xL) / (cols - 1);
    for (let i = 0; i < cols; i++) {
      const f = i / (cols - 1);
      const h = lerp(12, 195, (Math.pow(1.01, f * 365) - 1) / 36.78) * outQuart(clamp(beatIn * 1.4 - f * 0.35));
      const bx = xL + i * span;
      const barCol = f < 0.38 ? PAL.cyan : (f < 0.72 ? PAL.emerald : PAL.gold);
      c.fillStyle = hexRgba(barCol, 0.25 + 0.55 * f);
      c.strokeStyle = hexRgba(barCol, 0.9);
      c.lineWidth = 1.5;
      c.beginPath();
      c.roundRect(bx - 12, arcY - h, 24, Math.max(8, h), 6);
      c.fill();
      c.stroke();
    }
    // Crisp micro labels on horizon
    c.fillStyle = PAL.muted;
    c.font = "600 21px 'IBM Plex Mono', monospace";
    c.textAlign = 'left';
    c.fillText('DAY 1  (1.0×)', xL - 6, arcY + 38);
    c.textAlign = 'right';
    c.fillStyle = PAL.goldHi;
    c.fillText('DAY 365  (37.78×)', xR + 6, arcY + 38);

    // 3. Monumental Borderless Golden Typography: 37.78×
    const numVal = 1 + 36.78 * outQuart(countU);
    const numScale = lerp(0.82, 1.0 + cuePulse * 0.04, outBack(beatIn)) * lerp(1.0, 0.92, beatOut);
    c.save();
    c.translate(cx, cy - 68);
    c.scale(numScale, numScale);

    const tg = c.createLinearGradient(0, -75, 0, 75);
    tg.addColorStop(0, '#FFFDF2');
    tg.addColorStop(0.45, PAL.goldHi);
    tg.addColorStop(1, PAL.gold);
    c.fillStyle = tg;
    c.shadowColor = hexRgba(PAL.gold, 0.75);
    c.shadowBlur = 32;
    c.font = "800 156px 'Archivo', sans-serif";
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText(`${numVal.toFixed(2)}×`, 0, 0);
    c.shadowBlur = 0;

    // Clean spaced subtitle below (zero overlap, 108px vertical offset!)
    c.fillStyle = hexRgba(PAL.white, 0.86);
    c.font = "600 25px 'IBM Plex Mono', monospace";
    c.fillText('1.01³⁶⁵   IN  ONE  YEAR', 0, 108);
    c.restore();

    // 4. Gently rising golden embers (Kurzgesagt cosmic energy)
    for (const e of embers) {
      const ex = cx + e.ox + Math.sin(t * 2.2 + e.ph) * 24;
      const ey = cy + 160 - ((t * e.spd + e.oy) % 440);
      const ea = Math.sin(clamp((cy + 160 - ey) / 440) * Math.PI) * 0.85;
      c.fillStyle = hexRgba(e.coral ? PAL.coral : PAL.goldHi, ea);
      c.beginPath();
      c.arc(ex, ey, e.r, 0, Math.PI * 2);
      c.fill();
    }

    c.restore();
  }

  // ---------------------------------------------------------------- Beat 3: Volumetric Isometric Study Hero + Knowledge Constellation
  function drawBeatTopicHero(c, cx, cy, t, topic, p, beatIn, cuePulse) {
    if (beatIn <= 0.01) return;
    const copy = TOPIC_COPY[topic] || TOPIC_COPY.study;
    const sc = lerp(0.86, 1.0 + cuePulse * 0.03, outBack(beatIn));

    c.save();
    c.globalAlpha = beatIn;

    // Ambient volumetric halo behind the hero illustration
    drawVelvetBloom(c, cx, cy - 30, 390, copy.accent, 0.30);
    drawVelvetBloom(c, cx, cy - 110, 260, PAL.gold, 0.22);

    c.save();
    c.translate(cx, cy + Math.sin(t * 2.6) * 6);
    c.scale(sc, sc);

    // 1. Soft Volumetric Light Cone rising from the open book / hero
    const cone = c.createLinearGradient(0, 20, 0, -320);
    cone.addColorStop(0, hexRgba(PAL.cyan, 0.34));
    cone.addColorStop(0.5, hexRgba(copy.accent, 0.16));
    cone.addColorStop(1, hexRgba(PAL.gold, 0));
    c.fillStyle = cone;
    c.beginPath();
    c.moveTo(-88, 12);
    c.lineTo(-245, -310);
    c.lineTo(245, -310);
    c.lineTo(88, 12);
    c.closePath();
    c.fill();

    // 2. Floating Neural Knowledge Constellation inside the light cone (Kurzgesagt x Codist!)
    const nodes = [
      [-125, -185, 11, PAL.cyan],
      [-55, -245, 14, PAL.emerald],
      [18, -165, 16, PAL.goldHi],
      [98, -235, 13, PAL.cyan],
      [135, -145, 10, PAL.coral],
      [0, -285, 18, PAL.gold],
    ];
    const edges = [[0, 1], [0, 2], [1, 2], [1, 5], [2, 3], [2, 4], [3, 5], [3, 4]];
    c.strokeStyle = hexRgba(PAL.cyan, 0.45);
    c.lineWidth = 2.2;
    for (const [a, b] of edges) {
      const na = nodes[a], nb = nodes[b];
      const ya = na[1] + Math.sin(t * 3 + a) * 5;
      const yb = nb[1] + Math.sin(t * 3 + b) * 5;
      c.beginPath();
      c.moveTo(na[0], ya);
      c.lineTo(nb[0], yb);
      c.stroke();
    }
    for (let i = 0; i < nodes.length; i++) {
      const [nx, ny, nr, col] = nodes[i];
      const yy = ny + Math.sin(t * 3 + i) * 5;
      drawVelvetBloom(c, nx, yy, nr * 3.0, col, 0.45);
      c.fillStyle = col;
      c.strokeStyle = '#FFFFFF';
      c.lineWidth = 2;
      c.beginPath();
      c.arc(nx, yy, nr * 0.55, 0, Math.PI * 2);
      c.fill();
      c.stroke();
    }

    // 3. Tactile Kurzgesagt-style Layered Isometric Open Book (clean, vibrant, unmistakable!)
    // Soft floating ground shadow
    c.fillStyle = 'rgba(4, 6, 16, 0.55)';
    c.beginPath();
    c.ellipse(0, 140, 185, 32, 0, 0, Math.PI * 2);
    c.fill();

    // Book outer cover (deep vibrant indigo-teal)
    c.fillStyle = '#1E3A8A';
    c.strokeStyle = PAL.cyan;
    c.lineWidth = 3;
    c.beginPath();
    c.moveTo(0, 96);
    c.lineTo(-185, 36);
    c.lineTo(-155, -24);
    c.lineTo(0, 26);
    c.lineTo(155, -24);
    c.lineTo(185, 36);
    c.closePath();
    c.fill();
    c.stroke();

    // Left crisp curved glowing pages
    const lg = c.createLinearGradient(-160, -20, 0, 60);
    lg.addColorStop(0, '#E2EEFF');
    lg.addColorStop(1, '#9CC2F8');
    c.fillStyle = lg;
    c.beginPath();
    c.moveTo(0, 74);
    c.quadraticCurveTo(-82, 54, -166, 22);
    c.lineTo(-142, -36);
    c.quadraticCurveTo(-68, -6, 0, 14);
    c.closePath();
    c.fill();

    // Right crisp curved glowing pages
    const rg = c.createLinearGradient(0, 60, 160, -20);
    rg.addColorStop(0, '#D8EBFF');
    rg.addColorStop(1, '#FFFFFF');
    c.fillStyle = rg;
    c.beginPath();
    c.moveTo(0, 74);
    c.quadraticCurveTo(82, 54, 166, 22);
    c.lineTo(142, -36);
    c.quadraticCurveTo(68, -6, 0, 14);
    c.closePath();
    c.fill();

    // Subtle clean ink lines on right page
    c.strokeStyle = 'rgba(30, 58, 138, 0.35)';
    c.lineWidth = 3;
    c.lineCap = 'round';
    for (let k = 0; k < 3; k++) {
      const yOff = -8 + k * 17;
      c.beginPath();
      c.moveTo(26, yOff + 22);
      c.lineTo(118 - k * 12, yOff - 2);
      c.stroke();
    }

    // Center golden spine light seam
    c.strokeStyle = PAL.goldHi;
    c.lineWidth = 4;
    c.shadowColor = PAL.gold;
    c.shadowBlur = 16;
    c.beginPath();
    c.moveTo(0, 14);
    c.lineTo(0, 76);
    c.stroke();
    c.shadowBlur = 0;

    c.restore();

    // 4. Borderless Luxury Typography cleanly below the hero (zero overlap with captions!)
    const ty = cy + 255;
    c.fillStyle = PAL.white;
    c.shadowColor = hexRgba(copy.accent, 0.45);
    c.shadowBlur = 18;
    c.font = "800 48px 'Archivo', sans-serif";
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillText(p.example_tag || copy.title, cx, ty);
    c.shadowBlur = 0;

    c.fillStyle = copy.accent;
    c.font = "600 24px 'IBM Plex Mono', monospace";
    c.fillText(p.example_sub || copy.sub, cx, ty + 56);

    c.restore();
  }

  MX.template('gt_minimal_kurzgesagt', {
    fluid: true,
    init(g, p) {
      const W = g.ctx.canvas.width, H = g.ctx.canvas.height;
      const r = rng(Number(p.seed || 202));
      const stars = [];
      for (let i = 0; i < 85; i++) {
        stars.push({
          x: r() * W, y: r() * H, r: 0.9 + r() * 1.8,
          a: 0.08 + r() * 0.22, vx: (r() - 0.5) * 6, vy: -2 - r() * 7, ph: r() * 6.28,
        });
      }
      const embers = [];
      for (let i = 0; i < 26; i++) {
        embers.push({
          ox: (r() - 0.5) * 620, oy: r() * 440,
          r: 2.2 + r() * 3.8, spd: 55 + r() * 90, ph: r() * 6.28, coral: r() > 0.72,
        });
      }
      return { stars, embers };
    },
    render(g, t, dur, p, st) {
      const c = g.ctx, W = c.canvas.width, H = c.canvas.height;
      const cx = W / 2, cy = 835;
      const d = Math.max(2.5, dur);

      // Sync exact visual metamorphosis beats to spoken cue words
      const cPct = g.cue && g.cue('pct');
      const cClimax = g.cue && g.cue('climax');
      const cHabit = g.cue && g.cue('habit');

      const tPct = cPct ? cPct.t : d * 0.06;
      const tClimax = cClimax ? cClimax.t : d * 0.34;
      const tHabit = cHabit ? cHabit.t : d * 0.78;

      const b1End = Math.max(d * 0.26, tClimax - 0.28);
      const b2End = Math.max(b1End + 1.0, tHabit - 0.42);

      // Transition envelopes (clean handoff: only ONE hero visual active at a time!)
      const b1In = prog(t, 0.0, 0.32, outCubic);
      const b1Out = prog(t, b1End - 0.25, b1End + 0.12, inCubic);

      const b2In = prog(t, b1End - 0.05, b1End + 0.42, outCubic);
      const b2Out = prog(t, b2End - 0.22, b2End + 0.15, inCubic);

      const b3In = prog(t, b2End - 0.02, b2End + 0.42, outCubic);

      const warmMix = b2In * (1 - b2Out);
      const cuePulse = (g.cues || []).reduce((mx, q) => Math.max(mx, g.cueFlash(q.id, t, 0.36)), 0);

      drawCosmicBg(c, W, H, t, st.stars, warmMix);

      // Beat 1: 365-Day Cosmic Orbital Dial + Electric +1% Spark
      const orbitProg = inOutCubic(clamp((t - 0.08) / Math.max(0.5, b1End - 0.08)));
      const boltU = clamp((t - Math.max(0.05, tPct)) / 0.65);
      drawBeatOrbital(c, cx, cy, t, b1In, b1Out, orbitProg, boltU, cuePulse);

      // Beat 2: Monumental 37.78x Solar Corona + Codist Multi-Head Arcs
      const countU = clamp((t - (b1End - 0.02)) / Math.max(0.4, 0.88));
      drawBeatClimax37x(c, W, cx, cy, t, b2In, b2Out, countU, cuePulse, st.embers);

      // Beat 3: Volumetric Open Book + Ascending Knowledge Constellation
      drawBeatTopicHero(c, cx, cy + 25, t, p.topic || 'study', p, b3In, cuePulse);
    },
  });
})();
