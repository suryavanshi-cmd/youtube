/* gt_viral_minimal — 10x High-Retention Viral Shorts Visual Engine for Good Teacher.
 *
 * Supports 3 distinct art-direction themes on the exact same razor-aligned Swiss grid:
 *   - "white"  : Swiss Minimalist Gallery White (#FAFAFA) + Crisp Jet-Black (#0B0D12) writing,
 *                text, icons, hairlines, and bold inverted black climax plates.
 *   - "black"  : Apple-Noir Pure Pitch Black (#07080B) + Pure White (#FFFFFF) writing,
 *                text, icons, hairlines, and bold inverted white climax plates.
 *   - "cosmic" : Kurzgesagt Cosmic Indigo (#080B1A) x Codist Luminous Multi-Color with
 *                velvety radial halos, electric cyan, solar gold, emerald & coral accents.
 *
 * 6 High-Value Viral Scenes (modes):
 *   1. hook_37x_split        — 1.01^365 = 37.78x vs 0.99^365 = 0.03x (1,259x gap)
 *   2. ice_threshold         — The Invisible Zone (25° -> 31° -> 32°F melting breakthrough)
 *   3. step1_floor_cue       — Step 01: Shrink the Floor (20 min) + Fixed Trigger + Streak
 *   4. step2_upgrade_1pct    — Step 02: Active Recall vs Passive + 4 Life Domains (Study/Gym/Sleep/Diet)
 *   5. step3_never_miss_twice— Step 03: 14-Day Streak Grid + 30-Second Nightly Audit
 *   6. proof_120hrs_loop     — 20 min x 365 = 121 Deep Hours/Year + Seamless Infinite Loop
 *
 * Pure deterministic function of `t`: seeded PRNG only, zero wall-clock calls.
 */
(function () {
  'use strict';

  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const outCubic = (u) => 1 - Math.pow(1 - clamp(u), 3);
  const outQuart = (u) => 1 - Math.pow(1 - clamp(u), 4);
  const inOutCubic = (u) => {
    const x = clamp(u);
    return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  };
  const outBack = (u) => {
    const x = clamp(u), c1 = 1.4, c3 = c1 + 1;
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

  // ---------------------------------------------------------------- Theme Palettes
  const THEMES = {
    white: {
      name: 'white',
      light: true,
      cosmic: false,
      bg: '#FAFAFA',
      bg2: '#F2F4F7',
      ink: '#0B0D12',
      ink2: '#344054',
      muted: '#667085',
      faint: '#F2F4F7',
      cardBg: '#FFFFFF',
      line: '#D0D5DD',
      grid: 'rgba(11,13,18,0.055)',
      accent: '#0B0D12',
      accentText: '#FFFFFF',
      primary: '#0B0D12',
      good: '#0B0D12',
      bad: '#667085',
      highlight: '#0B0D12',
      violet: '#344054',
    },
    black: {
      name: 'black',
      light: false,
      cosmic: false,
      bg: '#07080B',
      bg2: '#0E1016',
      ink: '#FFFFFF',
      ink2: '#D0D5DD',
      muted: '#8A94A6',
      faint: '#11131A',
      cardBg: '#0E1016',
      line: 'rgba(255,255,255,0.18)',
      grid: 'rgba(255,255,255,0.05)',
      accent: '#FFFFFF',
      accentText: '#07080B',
      primary: '#FFFFFF',
      good: '#FFFFFF',
      bad: '#64748B',
      highlight: '#FFFFFF',
      violet: '#CBD5E1',
    },
    cosmic: {
      name: 'cosmic',
      light: false,
      cosmic: true,
      pop: false,
      bg: '#080B1A',
      bg2: '#13193B',
      ink: '#F6F8FF',
      ink2: '#CBD5E1',
      muted: '#8D9EC2',
      faint: 'rgba(38,232,255,0.09)',
      cardBg: 'rgba(18,25,58,0.72)',
      line: 'rgba(141,158,194,0.24)',
      grid: 'rgba(141,158,194,0.06)',
      accent: '#FFB81C',
      accentText: '#080B1A',
      primary: '#26E8FF',
      good: '#2CE8A2',
      bad: '#FF4D79',
      highlight: '#FFE599',
      violet: '#9D7BFF',
    },
    black_pop: {
      name: 'black_pop',
      light: false,
      cosmic: false,
      pop: true,
      bg: '#07080B',
      bg2: '#0E1117',
      ink: '#FFFFFF',
      ink2: '#E2E8F0',
      muted: '#94A3B8',
      faint: '#141923',
      cardBg: '#0E1118',
      line: 'rgba(255,255,255,0.16)',
      grid: 'rgba(255,255,255,0.05)',
      accent: '#FFD60A',
      accentText: '#07080B',
      primary: '#3B82F6',
      good: '#22C55E',
      bad: '#FF3B30',
      highlight: '#FFD60A',
      violet: '#3B82F6',
    },
  };

  function getTheme(p) {
    return THEMES[p.palette] || THEMES.white;
  }

  // ---------------------------------------------------------------- Shared Swiss / Cosmic Helpers
  function drawHalo(c, x, y, r, hex, alpha) {
    if (alpha <= 0.003 || r <= 2) return;
    const g = c.createRadialGradient(x, y, r * 0.04, x, y, r);
    g.addColorStop(0, hexRgba(hex, alpha));
    g.addColorStop(0.45, hexRgba(hex, alpha * 0.36));
    g.addColorStop(1, hexRgba(hex, 0));
    c.fillStyle = g;
    c.beginPath();
    c.arc(x, y, r, 0, Math.PI * 2);
    c.fill();
  }

  function drawStageBackdrop(c, W, H, t, th, stars) {
    if (th.cosmic) {
      const bg = c.createRadialGradient(W / 2, H * 0.42, 40, W / 2, H * 0.46, H * 0.68);
      bg.addColorStop(0, th.bg2);
      bg.addColorStop(0.55, '#0C1026');
      bg.addColorStop(1, th.bg);
      c.fillStyle = bg;
      c.fillRect(0, 0, W, H);
      drawHalo(c, W * 0.5, H * 0.38, W * 0.62, th.primary, 0.11);
      for (const s of stars) {
        const x = ((s.x + t * s.vx) % W + W) % W;
        const y = ((s.y + t * s.vy) % H + H) % H;
        const a = s.a * (0.55 + 0.45 * Math.sin(t * 2.0 + s.ph));
        c.fillStyle = `rgba(218,232,255,${a.toFixed(3)})`;
        c.beginPath(); c.arc(x, y, s.r, 0, Math.PI * 2); c.fill();
      }
    } else {
      // Crisp Swiss gallery white or obsidian noir with razor-aligned drafting ticks
      c.fillStyle = th.bg;
      c.fillRect(0, 0, W, H);

      // Subtle architectural vertical alignment rails (x = 110 and x = 970)
      c.strokeStyle = th.grid;
      c.lineWidth = 1.2;
      c.beginPath();
      c.moveTo(110, 185); c.lineTo(110, 1380);
      c.moveTo(W - 110, 185); c.lineTo(W - 110, 1380);
      c.stroke();

      // Subtle corner drafting crosshairs (+) for editorial Swiss precision
      const corners = [[110, 195], [W - 110, 195], [110, 1370], [W - 110, 1370]];
      c.strokeStyle = th.line;
      c.lineWidth = 1.6;
      for (const [qx, qy] of corners) {
        c.beginPath();
        c.moveTo(qx - 8, qy); c.lineTo(qx + 8, qy);
        c.moveTo(qx, qy - 8); c.lineTo(qx, qy + 8);
        c.stroke();
      }
    }
  }

  // Crisp Swiss chapter header: optional numbered square badge + bold title + bottom rule
  function drawHeader(c, W, th, stepNum, eyebrow, title, u) {
    const xL = 110, xR = W - 110;
    const a = prog(u, 0, 0.35);
    const dy = lerp(18, 0, outCubic(a));
    c.save();
    c.globalAlpha = a;
    c.translate(0, dy);

    if (stepNum) {
      // Inverted crisp step badge (solid black on white, solid white on black, vibrant blue/yellow on black_pop)
      const bx = xL, by = 224, bs = 64;
      c.fillStyle = th.cosmic ? hexRgba(th.primary, 0.16) : (th.pop ? th.accent : th.accent);
      c.strokeStyle = th.cosmic ? th.primary : th.accent;
      c.lineWidth = 2.4;
      c.beginPath(); c.roundRect(bx, by, bs, bs, 12); c.fill(); c.stroke();

      c.fillStyle = th.cosmic ? th.primary : th.accentText;
      c.font = "800 30px 'IBM Plex Mono', monospace";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(stepNum, bx + bs / 2, by + bs / 2 + 1);

      c.fillStyle = th.muted;
      c.font = "600 20px 'IBM Plex Mono', monospace";
      c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillText(eyebrow, bx + bs + 24, by + 16);

      c.fillStyle = th.ink;
      c.font = "800 44px 'Archivo', sans-serif";
      c.fillText(title, bx + bs + 24, by + 50);
    } else {
      c.fillStyle = th.muted;
      c.font = "600 22px 'IBM Plex Mono', monospace";
      c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillText(eyebrow, xL, 232);

      c.fillStyle = th.ink;
      c.font = "800 48px 'Archivo', sans-serif";
      c.fillText(title, xL, 282);
    }

    // Animated precision horizontal rule
    const ruleU = prog(u, 0.08, 0.55, outQuart);
    c.strokeStyle = th.line;
    c.lineWidth = 2;
    c.beginPath();
    c.moveTo(xL, 326);
    c.lineTo(lerp(xL, xR, ruleU), 326);
    c.stroke();
    c.restore();
  }

  // Crisp card box respecting all 3 themes
  function drawCard(c, x, y, w, h, th, opts = {}) {
    const r = opts.radius !== undefined ? opts.radius : 18;
    const inv = !!opts.inverted;
    const col = opts.color || th.accent;
    c.save();
    if (inv) {
      if (th.cosmic) {
        drawHalo(c, x + w / 2, y + h / 2, Math.max(w, h) * 0.75, col, 0.28);
        c.fillStyle = hexRgba(col, 0.16);
        c.strokeStyle = col;
        c.lineWidth = 3;
      } else if (th.pop) {
        c.fillStyle = col;
        c.strokeStyle = col;
        c.lineWidth = 2.5;
      } else {
        c.fillStyle = th.accent;
        c.strokeStyle = th.accent;
        c.lineWidth = 2.5;
      }
    } else {
      c.fillStyle = opts.fill || th.cardBg;
      c.strokeStyle = opts.stroke || ((th.cosmic || th.pop) ? hexRgba(col, 0.75) : th.line);
      c.lineWidth = opts.lw || ((th.cosmic || th.pop) ? 2.4 : 2.0);
    }
    if (opts.dashed) c.setLineDash([8, 8]);
    c.beginPath();
    c.roundRect(x, y, w, h, r);
    c.fill();
    c.stroke();
    c.restore();
  }

  function drawCheckMark(c, cx, cy, size, color, lw = 4.5) {
    c.save();
    c.strokeStyle = color;
    c.lineWidth = lw;
    c.lineCap = 'round';
    c.lineJoin = 'round';
    c.beginPath();
    c.moveTo(cx - size * 0.44, cy + size * 0.04);
    c.lineTo(cx - size * 0.10, cy + size * 0.38);
    c.lineTo(cx + size * 0.48, cy - size * 0.36);
    c.stroke();
    c.restore();
  }

  function drawCrossMark(c, cx, cy, size, color, lw = 4.5) {
    c.save();
    c.strokeStyle = color;
    c.lineWidth = lw;
    c.lineCap = 'round';
    c.beginPath();
    c.moveTo(cx - size * 0.36, cy - size * 0.36);
    c.lineTo(cx + size * 0.36, cy + size * 0.36);
    c.moveTo(cx + size * 0.36, cy - size * 0.36);
    c.lineTo(cx - size * 0.36, cy + size * 0.36);
    c.stroke();
    c.restore();
  }

  // ---------------------------------------------------------------- SCENE 1: 37.78x vs 0.03x Split Shock
  function renderHookSplit(g, c, W, H, t, dur, th, cueBoost, p) {
    const d = Math.max(3.0, dur);
    const simple = !!(p && p.simple);
    const cUp = g.cue && g.cue('up');
    const cDown = g.cue && g.cue('down');
    const tUp = cUp ? cUp.t : d * 0.28;
    const tDown = cDown ? cDown.t : d * 0.62;

    drawHeader(c, W, th, null, simple ? 'THE 1% RULE' : 'COMPOUND MATHEMATICS', simple ? '1% BETTER EVERY DAY' : '1% EVERY SINGLE DAY', t / Math.max(1, d * 0.4));

    const xL = 110, xR = W - 110, fullW = xR - xL;
    const cardW = (fullW - 28) / 2;
    const cardY = 365, cardH = 210;

    // Left Hero Card: +1% / DAY -> 37.78x
    const upPop = prog(t, 0.08, Math.max(0.55, tUp + 0.15), outBack);
    const upCount = prog(t, 0.18, Math.max(0.85, tUp + 0.65), outQuart);
    const upVal = 1 + 36.78 * upCount;
    c.save();
    c.globalAlpha = prog(t, 0.05, 0.32);
    c.translate(xL + cardW / 2, cardY + cardH / 2);
    const scUp = lerp(0.90, 1.0 + cueBoost * 0.025, clamp(upPop, 0, 1.06));
    c.scale(scUp, scUp);
    drawCard(c, -cardW / 2, -cardH / 2, cardW, cardH, th, { inverted: true, color: th.accent, radius: 22 });

    const invText = th.cosmic ? th.highlight : th.accentText;
    const invSub = th.cosmic ? hexRgba(th.ink, 0.78) : hexRgba(th.accentText, 0.76);
    c.fillStyle = invSub;
    c.font = "600 22px 'IBM Plex Mono', monospace";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('+1% DAILY  (1.01³⁶⁵)', 0, -56);

    c.fillStyle = invText;
    c.font = "800 84px 'Archivo', sans-serif";
    c.fillText(`${upVal.toFixed(2)}×`, 0, 12);

    c.fillStyle = invSub;
    c.font = "600 20px 'IBM Plex Mono', monospace";
    c.fillText('STRONGER IN 1 YEAR', 0, 72);
    c.restore();

    // Right Contrast Card: -1% / DAY -> 0.03x
    const dnA = prog(t, Math.max(0.4, tDown - 0.55), Math.max(0.8, tDown - 0.15));
    const dnCount = prog(t, Math.max(0.45, tDown - 0.45), Math.max(1.1, tDown + 0.45), outQuart);
    const dnVal = lerp(1.0, 0.03, dnCount);
    if (dnA > 0.01) {
      c.save();
      c.globalAlpha = dnA;
      drawCard(c, xL + cardW + 28, cardY, cardW, cardH, th, {
        dashed: true, color: th.bad, stroke: (th.cosmic || th.pop) ? th.bad : th.muted, radius: 22,
      });
      const rcx = xL + cardW + 28 + cardW / 2;
      c.fillStyle = (th.cosmic || th.pop) ? th.bad : th.muted;
      c.font = "600 22px 'IBM Plex Mono', monospace";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('-1% DAILY  (0.99³⁶⁵)', rcx, cardY + 49);

      c.fillStyle = (th.cosmic || th.pop) ? th.bad : th.ink2;
      c.font = "800 84px 'Archivo', sans-serif";
      c.fillText(`${dnVal.toFixed(2)}×`, rcx, cardY + 117);

      c.fillStyle = th.muted;
      c.font = "600 20px 'IBM Plex Mono', monospace";
      c.fillText('ALMOST ZERO', rcx, cardY + 177);
      c.restore();
    }

    // Center Dual-Curve Architectural Chart (y = 620 .. 1150)
    const chX0 = xL, chX1 = xR, chYTop = 650, chYBase = 1015, chYBot = 1125;
    const chA = prog(t, 0.25, 0.65);
    c.save();
    c.globalAlpha = chA;

    // Clean baseline rail (1.0x)
    c.strokeStyle = th.line;
    c.lineWidth = 2;
    c.setLineDash([8, 8]);
    c.beginPath(); c.moveTo(chX0, chYBase); c.lineTo(chX1, chYBase); c.stroke();
    c.setLineDash([]);

    // 14 crisp vertical compounding bars beneath the +1% curve
    const bars = 14;
    const bSpan = (chX1 - chX0 - 40) / (bars - 1);
    const curveU = prog(t, 0.35, Math.max(1.6, tUp + 0.75), outQuart);
    for (let i = 0; i < bars; i++) {
      const f = i / (bars - 1);
      const norm = (Math.pow(1.01, f * 365) - 1) / 36.78;
      const bProg = clamp((curveU * 1.2 - f * 0.85) / 0.28);
      const bh = Math.max(6, norm * (chYBase - chYTop - 20) * bProg);
      const bx = chX0 + 20 + i * bSpan;
      if (th.cosmic || th.pop) {
        const col = f < 0.4 ? th.primary : (f < 0.75 ? th.good : th.accent);
        c.fillStyle = hexRgba(col, th.pop ? (0.35 + 0.55 * f) : (0.22 + 0.45 * f));
        c.strokeStyle = hexRgba(col, 0.95);
      } else {
        c.fillStyle = hexRgba(th.ink, 0.08 + 0.65 * Math.pow(f, 1.4));
        c.strokeStyle = hexRgba(th.ink, 0.35 + 0.55 * f);
      }
      c.lineWidth = 1.5;
      c.beginPath();
      c.roundRect(bx - 13, chYBase - bh, 26, bh, 5);
      c.fill(); c.stroke();
    }

    // Upper +1% exponential curve
    if (curveU > 0.01) {
      const N = 54, endN = Math.max(1, Math.round(N * curveU));
      c.save();
      c.strokeStyle = (th.cosmic || th.pop) ? th.accent : th.ink;
      c.lineWidth = 5.5;
      c.lineCap = 'round';
      if (th.cosmic) { c.shadowColor = hexRgba(th.accent, 0.75); c.shadowBlur = 16; }
      c.beginPath();
      let lx = chX0, ly = chYBase;
      for (let i = 0; i <= endN; i++) {
        const u = i / N;
        const x = lerp(chX0 + 10, chX1 - 12, u);
        const y = lerp(chYBase, chYTop + 12, (Math.pow(1.01, u * 365) - 1) / 36.78);
        if (i === 0) c.moveTo(x, y); else c.lineTo(x, y);
        lx = x; ly = y;
      }
      c.stroke();
      c.shadowBlur = 0;
      if (th.cosmic) drawHalo(c, lx, ly, 60, th.accent, 0.5);
      c.fillStyle = (th.cosmic || th.pop) ? '#FFFFFF' : th.ink;
      c.beginPath(); c.arc(lx, ly, 9, 0, Math.PI * 2); c.fill();
      c.restore();
    }

    // Lower -1% decay curve
    const dnCurveU = prog(t, Math.max(0.5, tDown - 0.5), Math.max(1.4, tDown + 0.45), outCubic);
    if (dnCurveU > 0.01) {
      const N = 40, endN = Math.max(1, Math.round(N * dnCurveU));
      c.save();
      c.strokeStyle = th.bad;
      c.lineWidth = 4.0;
      c.setLineDash([10, 8]);
      c.beginPath();
      let dx = chX0, dy = chYBase;
      for (let i = 0; i <= endN; i++) {
        const u = i / N;
        const x = lerp(chX0 + 10, chX1 - 12, u);
        const decay = 1 - Math.pow(0.99, u * 365);
        const y = lerp(chYBase, chYBot, decay);
        if (i === 0) c.moveTo(x, y); else c.lineTo(x, y);
        dx = x; dy = y;
      }
      c.stroke();
      c.setLineDash([]);
      c.fillStyle = th.bad;
      c.beginPath(); c.arc(dx, dy, 6.5, 0, Math.PI * 2); c.fill();
      c.restore();
    }

    // Clean axis labels
    c.fillStyle = th.muted;
    c.font = "600 22px 'IBM Plex Mono', monospace";
    c.textAlign = 'left'; c.fillText('DAY 1 (1.0×)', chX0, chYBase - 24);
    c.textAlign = 'right'; c.fillStyle = (th.cosmic || th.pop) ? th.accent : th.ink;
    c.fillText('DAY 365', chX1, chYBot + 42);
    c.restore();

    // Bottom punchline alignment strip (y = 1225 .. 1320)
    const gapA = prog(t, Math.max(1.2, tDown + 0.25), Math.max(1.7, tDown + 0.75));
    if (gapA > 0.01) {
      c.save();
      c.globalAlpha = gapA;
      drawCard(c, xL, 1220, fullW, 96, th, { radius: 16, color: th.primary });
      c.fillStyle = th.ink;
      c.font = "800 30px 'IBM Plex Mono', monospace";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('SAME 365 DAYS   ·   1,259× GAP', W / 2, 1268);
      c.restore();
    }
  }

  // ---------------------------------------------------------------- SCENE 2: Ice Cube Threshold (25° -> 32°F)
  function renderIceThreshold(g, c, W, H, t, dur, th, cueBoost, p) {
    const d = Math.max(3.5, dur);
    const simple = !!(p && p.simple);
    const cMelt = g.cue && g.cue('melt');
    const tMelt = cMelt ? cMelt.t : d * 0.62;

    drawHeader(c, W, th, null, simple ? 'MONTH ONE' : 'LATENT POTENTIAL', simple ? "DON'T QUIT TOO EARLY" : 'SURVIVE THE INVISIBLE ZONE', t / Math.max(1, d * 0.35));

    const xL = 110, xR = W - 110;
    const heatU = prog(t, 0.25, tMelt + 0.10, inOutCubic);
    const melted = prog(t, tMelt - 0.05, tMelt + 0.65, outQuart);
    const invNow = melted >= 0.18;
    const tempF = invNow ? 32 : Math.min(31, Math.floor(25 + heatU * 6.99));

    // Top Split: Minimalist Isometric Ice Cube (Left) + Crisp Thermal Meter (Right)
    const cubeCx = 315, cubeCy = 575;
    c.save();
    c.translate(cubeCx, cubeCy);

    // Melt puddle ripples expanding cleanly once temp hits 32°F!
    if (melted > 0.01) {
      const rCol = (th.cosmic || th.pop) ? th.primary : th.ink;
      for (let k = 0; k < 2; k++) {
        const rk = clamp(melted * 1.3 - k * 0.25);
        c.strokeStyle = hexRgba(rCol, (1 - rk) * 0.72);
        c.lineWidth = 3;
        c.beginPath();
        c.ellipse(0, 84, lerp(55, 185, rk), lerp(18, 52, rk), 0, 0, Math.PI * 2);
        c.stroke();
      }
      c.fillStyle = hexRgba(rCol, 0.18 * melted);
      c.beginPath();
      c.ellipse(0, 84, lerp(40, 155, melted), lerp(12, 36, melted), 0, 0, Math.PI * 2);
      c.fill();
    }

    // Isometric geometric ice cube (shrinks slightly & splits as it melts at 32°F)
    const sz = lerp(96, 56, melted);
    const jitter = tempF > 29.5 && melted < 0.2 ? Math.sin(t * 48) * 2.5 : 0;
    c.translate(jitter, melted * 26);

    const isColorIce = th.cosmic || th.pop;
    const topCol = isColorIce ? hexRgba(th.primary, 0.36) : (th.light ? '#E4E7EC' : 'rgba(255,255,255,0.20)');
    const leftCol = isColorIce ? hexRgba(th.primary, 0.20) : (th.light ? '#D0D5DD' : 'rgba(255,255,255,0.10)');
    const rightCol = isColorIce ? hexRgba(th.primary, 0.12) : (th.light ? '#F2F4F7' : 'rgba(255,255,255,0.05)');
    const edgeCol = isColorIce ? th.primary : th.ink;

    if (th.cosmic) drawHalo(c, 0, 0, 180, melted > 0.3 ? th.good : th.primary, 0.28);

    // Top face
    c.fillStyle = topCol; c.strokeStyle = edgeCol; c.lineWidth = 3; c.lineJoin = 'round';
    c.beginPath();
    c.moveTo(0, -sz); c.lineTo(sz * 0.9, -sz * 0.5); c.lineTo(0, 0); c.lineTo(-sz * 0.9, -sz * 0.5);
    c.closePath(); c.fill(); c.stroke();
    // Left face
    c.fillStyle = leftCol;
    c.beginPath();
    c.moveTo(-sz * 0.9, -sz * 0.5); c.lineTo(0, 0); c.lineTo(0, sz); c.lineTo(-sz * 0.9, sz * 0.5);
    c.closePath(); c.fill(); c.stroke();
    // Right face
    c.fillStyle = rightCol;
    c.beginPath();
    c.moveTo(sz * 0.9, -sz * 0.5); c.lineTo(0, 0); c.lineTo(0, sz); c.lineTo(sz * 0.9, sz * 0.5);
    c.closePath(); c.fill(); c.stroke();

    // Crisp phase-change fracture line right before melt
    if (tempF >= 31) {
      c.strokeStyle = isColorIce ? th.accent : th.ink;
      c.lineWidth = 3.2;
      c.beginPath();
      c.moveTo(-sz * 0.28, -sz * 0.35);
      c.lineTo(sz * 0.08, 0);
      c.lineTo(-sz * 0.14, sz * 0.48);
      c.stroke();
    }
    c.restore();

    // Right Temperature Card + Phase Status (x = 520 .. 970, y = 390 .. 735)
    const rx = 520, rw = xR - rx;
    drawCard(c, rx, 390, rw, 330, th, { inverted: invNow, color: invNow ? th.good : th.primary, radius: 22 });
    const tMain = invNow ? (th.cosmic ? th.good : th.accentText) : th.ink;
    const tSub = invNow ? (th.cosmic ? th.ink : hexRgba(th.accentText, 0.78)) : th.muted;

    c.fillStyle = tSub;
    c.font = "600 21px 'IBM Plex Mono', monospace";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('ROOM TEMPERATURE', rx + rw / 2, 444);

    c.fillStyle = tMain;
    c.font = "800 112px 'Archivo', sans-serif";
    c.fillText(`${Math.round(tempF)}°F`, rx + rw / 2, 548);

    // Sleek thermal progress track inside card
    const barX = rx + 42, barW = rw - 84, barY = 632;
    c.fillStyle = invNow ? hexRgba(tMain, 0.22) : th.line;
    c.beginPath(); c.roundRect(barX, barY, barW, 12, 6); c.fill();
    c.fillStyle = invNow ? tMain : (th.pop ? th.primary : tMain);
    c.beginPath(); c.roundRect(barX, barY, barW * heatU, 12, 6); c.fill();

    c.fillStyle = tMain;
    c.font = "700 23px 'IBM Plex Mono', monospace";
    const statusTxt = simple
      ? (invNow ? 'MELTS RIGHT AWAY!' : 'STILL HARD  ·  BUILDING UP')
      : (invNow ? 'BREAKTHROUGH  ·  MELTED' : 'FROZEN  ·  STORING ENERGY');
    c.fillText(statusTxt, rx + rw / 2, 682);

    // Bottom: Plateau of Latent Potential Chart (y = 785 .. 1315)
    const gX0 = xL, gX1 = xR, gY0 = 1235, gY1 = 835;
    const gA = prog(t, 0.45, 0.95);
    c.save();
    c.globalAlpha = gA;

    // Axes
    c.strokeStyle = th.line;
    c.lineWidth = 2;
    c.beginPath(); c.moveTo(gX0, gY1); c.lineTo(gX0, gY0); c.lineTo(gX1, gY0); c.stroke();

    // Dashed linear expectation diagonal
    c.save();
    c.strokeStyle = th.muted;
    c.lineWidth = 2.2;
    c.setLineDash([9, 9]);
    c.beginPath(); c.moveTo(gX0, gY0); c.lineTo(gX1, gY1 + 20); c.stroke();
    c.restore();

    // Shaded Valley of Disappointment (Days 1..30)
    const curU = prog(t, 0.65, d * 0.86, outQuart);
    const crossX = lerp(gX0, gX1, 0.56);
    c.fillStyle = isColorIce ? hexRgba(th.primary, 0.10) : hexRgba(th.ink, 0.05);
    c.beginPath();
    c.moveTo(gX0, gY0);
    c.lineTo(crossX, lerp(gY0, gY1 + 20, 0.56));
    c.quadraticCurveTo(lerp(gX0, crossX, 0.55), gY0 - 20, gX0, gY0);
    c.closePath();
    c.fill();

    // Real exponential curve breaking out past expectation!
    const N = 50, endN = Math.max(1, Math.round(N * curU));
    c.strokeStyle = isColorIce ? th.accent : th.ink;
    c.lineWidth = 5.5;
    c.lineCap = 'round';
    if (th.cosmic) { c.shadowColor = hexRgba(th.accent, 0.7); c.shadowBlur = 14; }
    c.beginPath();
    let ex = gX0, ey = gY0;
    for (let i = 0; i <= endN; i++) {
      const u = i / N;
      const x = lerp(gX0, gX1, u);
      const y = lerp(gY0, gY1, Math.pow(u, 2.7));
      if (i === 0) c.moveTo(x, y); else c.lineTo(x, y);
      ex = x; ey = y;
    }
    c.stroke();
    c.shadowBlur = 0;

    c.fillStyle = isColorIce ? '#FFFFFF' : th.ink;
    c.beginPath(); c.arc(ex, ey, 9 + cueBoost * 2.5, 0, Math.PI * 2); c.fill();

    // Clean labels with generous breathing room (zero curve overlap)
    c.fillStyle = th.muted;
    c.font = "600 22px 'IBM Plex Mono', monospace";
    c.textAlign = 'left'; c.fillText('WHAT YOU EXPECT', gX0 + 22, gY1 + 58);
    c.fillStyle = th.ink2;
    c.font = "700 20px 'IBM Plex Mono', monospace";
    c.fillText(simple ? 'BUILDING UP' : 'STORED ENERGY', gX0 + 24, gY0 - 62);
    c.fillStyle = th.muted;
    c.font = "600 18px 'IBM Plex Mono', monospace";
    c.fillText('(DAYS 1–30)', gX0 + 24, gY0 - 34);
    c.textAlign = 'right'; c.fillStyle = isColorIce ? th.accent : th.ink;
    c.font = "800 24px 'IBM Plex Mono', monospace";
    c.fillText(simple ? 'BIG JUMP ↗' : 'BREAKTHROUGH ↗', gX1 - 8, gY1 - 24);

    c.fillStyle = th.muted;
    c.font = "600 21px 'IBM Plex Mono', monospace";
    c.textAlign = 'left'; c.fillText('DAY 1', gX0, gY0 + 38);
    c.textAlign = 'right'; c.fillText('TIME →', gX1, gY0 + 38);
    c.restore();
  }

  // ---------------------------------------------------------------- SCENE 3: Step 01 — Shrink the Floor + Trigger
  function renderStep1Floor(g, c, W, H, t, dur, th, cueBoost, p) {
    const d = Math.max(3.5, dur);
    const simple = !!(p && p.simple);
    drawHeader(c, W, th, '01', simple ? 'STEP ONE  ·  KEEP IT EASY' : 'STEP ONE  ·  MAKE IT AUTOMATIC', simple ? 'START SMALL, NEVER SKIP' : 'SHRINK THE FLOOR', t / Math.max(1, d * 0.3));

    const xL = 110, xR = W - 110, fullW = xR - xL;

    // 1. Struck-through Bloated Goal Row (y = 365 .. 465)
    const trapA = prog(t, 0.15, 0.55);
    const strikeU = prog(t, 0.55, 1.15, outQuart);
    c.save();
    c.globalAlpha = trapA;
    drawCard(c, xL, 365, fullW, 98, th, { dashed: true, stroke: (th.cosmic || th.pop) ? th.bad : th.muted, radius: 16 });
    c.fillStyle = th.muted;
    c.font = "700 32px 'Archivo', sans-serif";
    c.textAlign = 'left'; c.textBaseline = 'middle';
    c.fillText(simple ? 'OLD PLAN: Study 2 Hours / Day' : 'OLD GOAL: Study 2 Hours / Day', xL + 32, 414);
    c.fillStyle = (th.cosmic || th.pop) ? th.bad : th.muted;
    c.font = "700 21px 'IBM Plex Mono', monospace";
    c.textAlign = 'right';
    c.fillText('QUIT DAY 4', xR - 28, 414);

    // Crisp animated strikethrough across the failed goal
    if (strikeU > 0.01) {
      c.strokeStyle = (th.cosmic || th.pop) ? th.bad : th.ink;
      c.lineWidth = 4.5;
      c.beginPath();
      c.moveTo(xL + 24, 414);
      c.lineTo(lerp(xL + 24, xR - 24, strikeU), 414);
      c.stroke();
    }
    c.restore();

    // 2. Three Crisp Aligned Habit Architecture Rows (Cue -> Floor -> Streak)
    const rows = simple
      ? [
          { tag: 'TIME', title: 'After Morning Tea or Coffee', sub: 'Same time, same spot every single day', col: th.primary, inv: false, t0: 0.95 },
          { tag: 'GOAL', title: 'Just 20 Minutes (or 2 Pages)', sub: 'So small you can do it even on tired days', col: th.accent, inv: true, t0: 2.15 },
          { tag: 'WIN', title: 'Easy Habit Every Day', sub: 'Never skip — grow your time later', col: th.good, inv: false, t0: 3.45 },
        ]
      : [
          { tag: 'TRIGGER', title: 'Right After Morning Coffee', sub: 'Same cue, same desk — zero decision fatigue', col: th.primary, inv: false, t0: 0.95 },
          { tag: 'FLOOR', title: '20 Minutes (or 2 Pages)', sub: 'Too small to skip, even on your worst day', col: th.accent, inv: true, t0: 2.15 },
          { tag: 'RESULT', title: 'Zero Willpower Burned', sub: 'Protect the streak first — expand volume later', col: th.good, inv: false, t0: 3.45 },
        ];
    for (let i = 0; i < rows.length; i++) {
      const rw = rows[i];
      const ry = 515 + i * 204;
      const rh = 156;
      const pRow = prog(t, rw.t0, rw.t0 + 0.55, outBack);
      const aRow = prog(t, rw.t0, rw.t0 + 0.35);

      // Connecting alignment arrow from previous row
      if (i > 0) {
        const arU = prog(t, rw.t0 - 0.30, rw.t0 + 0.05);
        if (arU > 0.01) {
          c.save();
          c.strokeStyle = (th.cosmic || th.pop) ? rw.col : th.ink;
          c.lineWidth = 3;
          c.beginPath();
          c.moveTo(W / 2, ry - 48);
          c.lineTo(W / 2, lerp(ry - 48, ry - 8, arU));
          c.stroke();
          c.restore();
        }
      }

      if (aRow <= 0.01) continue;
      c.save();
      c.globalAlpha = aRow;
      c.translate(W / 2, ry + rh / 2);
      const sc = lerp(0.92, 1.0 + (rw.inv ? cueBoost * 0.02 : 0), clamp(pRow, 0, 1.04));
      c.scale(sc, sc);
      drawCard(c, -fullW / 2, -rh / 2, fullW, rh, th, { inverted: rw.inv, color: rw.col, radius: 20 });

      const fg = rw.inv ? (th.cosmic ? th.highlight : th.accentText) : th.ink;
      const fgSub = rw.inv ? (th.cosmic ? hexRgba(th.ink, 0.8) : hexRgba(th.accentText, 0.78)) : th.muted;

      // Left aligned tag column
      c.fillStyle = rw.inv ? fg : ((th.cosmic || th.pop) ? rw.col : th.ink);
      c.font = "800 22px 'IBM Plex Mono', monospace";
      c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillText(rw.tag, -fullW / 2 + 34, -34);

      c.fillStyle = fg;
      c.font = "800 38px 'Archivo', sans-serif";
      c.fillText(rw.title, -fullW / 2 + 34, 12);

      c.fillStyle = fgSub;
      c.font = "500 23px 'Archivo', sans-serif";
      c.fillText(rw.sub, -fullW / 2 + 34, 52);

      // Right check badge
      drawCheckMark(c, fullW / 2 - 52, 0, 28, rw.inv ? fg : ((th.cosmic || th.pop) ? rw.col : th.ink), 4.5);
      c.restore();
    }

    // 3. Crisp 7-Day Streak Bar cleanly aligned at bottom (y = 1155 .. 1310)
    const days = ['M', 'T', 'W', 'T', 'F', 'S', 'S'];
    const gap = 16;
    const bw = (fullW - gap * 6) / 7;
    const by = 1185, bh = 104;
    const barA = prog(t, d * 0.56, d * 0.68);
    if (barA > 0.01) {
      c.save();
      c.globalAlpha = barA;
      c.fillStyle = th.muted;
      c.font = "600 20px 'IBM Plex Mono', monospace";
      c.textAlign = 'left'; c.fillText('WEEK 1 STREAK  ·  DONE', xL, by - 22);
      for (let i = 0; i < 7; i++) {
        const bx = xL + i * (bw + gap);
        const lit = prog(t, d * 0.60 + i * 0.14, d * 0.60 + i * 0.14 + 0.25, outBack);
        const active = lit > 0.1;
        drawCard(c, bx, by, bw, bh, th, { inverted: active, color: th.good, radius: 14 });
        const txtCol = active ? (th.cosmic ? th.good : th.accentText) : th.muted;
        c.fillStyle = txtCol;
        c.font = "700 22px 'IBM Plex Mono', monospace";
        c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(days[i], bx + bw / 2, by + 30);
        if (active) drawCheckMark(c, bx + bw / 2, by + 68, 22 * clamp(lit), txtCol, 4);
      }
      c.restore();
    }
  }

  // ---------------------------------------------------------------- SCENE 4: Step 02 — Active Recall + 4 Life Domains
  function renderStep2Upgrade(g, c, W, H, t, dur, th, cueBoost, p) {
    const d = Math.max(3.5, dur);
    const simple = !!(p && p.simple);
    drawHeader(c, W, th, '02', simple ? 'STEP TWO  ·  LEARN BETTER' : 'STEP TWO  ·  QUALITY OVER HOURS', simple ? 'TEST YOURSELF DAILY' : 'UPGRADE BY 1% DAILY', t / Math.max(1, d * 0.3));

    const xL = 110, xR = W - 110, fullW = xR - xL;
    const isColor = th.cosmic || th.pop;

    // 1. Passive vs Active Recall Comparison Bars (y = 365 .. 615)
    const compA = prog(t, 0.15, 0.55);
    c.save();
    c.globalAlpha = compA;
    // Bar 1: Passive Rereading (dim, low retention)
    c.fillStyle = th.muted;
    c.font = "600 22px 'IBM Plex Mono', monospace";
    c.textAlign = 'left'; c.textBaseline = 'middle';
    c.fillText(simple ? 'JUST READING' : 'PASSIVE REREADING', xL, 388);
    c.textAlign = 'right';
    c.fillStyle = isColor ? th.bad : th.muted;
    c.fillText(simple ? 'FORGET FAST' : 'LOW RETENTION', xR, 388);

    c.fillStyle = th.faint;
    c.strokeStyle = isColor ? hexRgba(th.bad, 0.55) : th.line;
    c.lineWidth = 1.6;
    c.beginPath(); c.roundRect(xL, 412, fullW, 46, 12); c.fill(); c.stroke();
    const p1 = prog(t, 0.25, 0.95, outQuart);
    c.fillStyle = isColor ? th.bad : th.muted;
    c.beginPath(); c.roundRect(xL, 412, fullW * 0.28 * p1, 46, 12); c.fill();

    // Bar 2: Active Recall (blazing high contrast!)
    c.fillStyle = th.ink;
    c.font = "800 24px 'IBM Plex Mono', monospace";
    c.textAlign = 'left';
    c.fillText(simple ? 'SAY ONE IDEA OUT LOUD' : 'ACTIVE RECALL · EXPLAIN FROM MEMORY', xL, 504);
    c.textAlign = 'right';
    c.fillStyle = isColor ? th.good : th.ink;
    c.fillText(simple ? 'REMEMBER MORE' : 'DEEP MASTERY', xR, 504);

    c.fillStyle = th.faint;
    c.strokeStyle = isColor ? th.good : th.ink;
    c.lineWidth = 2.2;
    c.beginPath(); c.roundRect(xL, 528, fullW, 56, 14); c.fill(); c.stroke();
    const p2 = prog(t, 0.75, 1.85, outQuart);
    c.fillStyle = isColor ? th.good : th.accent;
    c.beginPath(); c.roundRect(xL, 528, fullW * 0.92 * p2, 56, 14); c.fill();
    if (p2 > 0.65) {
      c.fillStyle = th.accentText;
      c.font = "800 24px 'IBM Plex Mono', monospace";
      c.textAlign = 'left';
      c.fillText(simple ? 'CLOSE BOOK  →  SAY IT IN YOUR WORDS' : 'CLOSE BOOK  →  TEACH 1 IDEA (5 MIN)', xL + 24, 556);
    }
    c.restore();

    // Divider + Subheader (y = 636 .. 692)
    c.save();
    c.globalAlpha = prog(t, 1.6, 2.1);
    c.strokeStyle = th.line;
    c.lineWidth = 1.6;
    c.beginPath(); c.moveTo(xL, 636); c.lineTo(xR, 636); c.stroke();
    c.fillStyle = th.muted;
    c.font = "600 21px 'IBM Plex Mono', monospace";
    c.textAlign = 'left';
    c.fillText(simple ? 'PUSH 1% MORE IN ANY AREA' : 'ADD +1% DIFFICULTY IN ANY HABIT', xL, 676);
    c.restore();

    // 2. Four Aligned Real-Life 1% Examples (Study / Gym / Sleep / Diet) (y = 710 .. 1315)
    const domains = simple
      ? [
          { k: 'STUDY', v: 'Solve 1 harder question each day', col: th.primary, t0: 2.0 },
          { k: 'GYM', v: 'Do 1 extra push-up or rep', col: th.accent, t0: 3.1 },
          { k: 'SLEEP', v: 'Go to bed 15 minutes early', col: th.primary, t0: 4.1 },
          { k: 'FOOD', v: 'Swap 1 junk snack for real food', col: th.good, t0: 4.9 },
        ]
      : [
          { k: 'STUDY', v: '1 harder problem or 5-min blank-page recall', col: th.primary, t0: 2.0 },
          { k: 'GYM', v: '+1 clean rep or +1% progressive load', col: th.accent, t0: 3.1 },
          { k: 'SLEEP', v: 'Phone away & lights out 15 min earlier', col: th.violet, t0: 4.1 },
          { k: 'DIET', v: '1 clean meal swap  →  365 upgrades / yr', col: th.good, t0: 4.9 },
        ];
    for (let i = 0; i < domains.length; i++) {
      const dm = domains[i];
      const ry = 712 + i * 148;
      const rh = 122;
      const a = prog(t, dm.t0, dm.t0 + 0.40);
      const slide = lerp(34, 0, outCubic(a));
      if (a <= 0.01) continue;
      c.save();
      c.globalAlpha = a;
      c.translate(slide, 0);
      const isHighlight = i === 0;
      drawCard(c, xL, ry, fullW, rh, th, { inverted: false, color: dm.col, lw: isHighlight ? 2.6 : 2.0, radius: 18 });

      // Crisp left index pill
      const pw = 148, ph = 54;
      c.fillStyle = th.cosmic ? hexRgba(dm.col, 0.2) : (th.pop ? dm.col : th.accent);
      c.strokeStyle = (th.cosmic || th.pop) ? dm.col : th.accent;
      c.lineWidth = 2;
      c.beginPath(); c.roundRect(xL + 24, ry + (rh - ph) / 2, pw, ph, 12); c.fill(); c.stroke();

      c.fillStyle = th.cosmic ? dm.col : th.accentText;
      c.font = "800 24px 'IBM Plex Mono', monospace";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(dm.k, xL + 24 + pw / 2, ry + rh / 2 + 1);

      // Clean aligned description
      c.fillStyle = th.ink;
      c.font = "700 29px 'Archivo', sans-serif";
      c.textAlign = 'left';
      c.fillText(dm.v, xL + 200, ry + rh / 2 + 1);
      c.restore();
    }
  }

  // ---------------------------------------------------------------- SCENE 5: Step 03 — Never Miss Twice + Nightly Audit
  function renderStep3Audit(g, c, W, H, t, dur, th, cueBoost, p) {
    const d = Math.max(3.5, dur);
    const simple = !!(p && p.simple);
    const cAudit = g.cue && g.cue('audit');
    const tAudit = cAudit ? cAudit.t : d * 0.56;
    const isColor = th.cosmic || th.pop;

    drawHeader(c, W, th, '03', simple ? 'STEP THREE  ·  STAY ON TRACK' : 'STEP THREE  ·  PROTECT CONSISTENCY', 'NEVER MISS TWICE', t / Math.max(1, d * 0.3));

    const xL = 110, xR = W - 110, fullW = xR - xL;

    // 1. 14-Day Minimalist Consistency Grid (2 rows x 7 columns, y = 370 .. 725)
    const cols = 7, gap = 16;
    const cw = (fullW - gap * (cols - 1)) / cols;
    const ch = 118;
    const gridY = 390;

    c.save();
    c.fillStyle = th.muted;
    c.font = "600 21px 'IBM Plex Mono', monospace";
    c.textAlign = 'left'; c.fillText(simple ? '14-DAY HABIT CALENDAR' : '14-DAY CONSISTENCY TRACKER', xL, gridY - 22);
    c.restore();

    for (let i = 0; i < 14; i++) {
      const col = i % 7, row = Math.floor(i / 7);
      const bx = xL + col * (cw + gap);
      const by = gridY + row * (ch + 18);
      const dt = 0.20 + i * 0.14;
      const pCell = prog(t, dt, dt + 0.32, outBack);
      const aCell = prog(t, dt, dt + 0.20);
      const isSlip = (i === 3);      // Day 4: single slip (X)
      const isRecover = (i === 4);   // Day 5: immediate recovery (bold inverted checkmark!)

      c.save();
      c.globalAlpha = Math.max(0.25, aCell);
      drawCard(c, bx, by, cw, ch, th, {
        inverted: isRecover && aCell > 0.3,
        dashed: isSlip,
        color: isSlip ? th.bad : (isRecover ? th.good : th.primary),
        stroke: isSlip ? (isColor ? th.bad : th.muted) : (th.pop ? hexRgba(th.primary, 0.55) : th.line),
        radius: 16,
      });

      const numCol = (isRecover && aCell > 0.3) ? (th.cosmic ? th.good : th.accentText) : th.muted;
      c.fillStyle = numCol;
      c.font = "600 20px 'IBM Plex Mono', monospace";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(`D${i + 1}`, bx + cw / 2, by + 28);

      if (aCell > 0.2) {
        const sc = clamp(pCell, 0, 1.08);
        if (isSlip) {
          drawCrossMark(c, bx + cw / 2, by + 74, 28 * sc, isColor ? th.bad : th.muted, 4.5);
        } else {
          const chkCol = isRecover ? (th.cosmic ? th.good : th.accentText) : (isColor ? th.primary : th.ink);
          drawCheckMark(c, bx + cw / 2, by + 74, 26 * sc, chkCol, 4.5);
        }
      }
      c.restore();
    }

    // Rule Callout Pills directly under grid (y = 685 .. 775)
    const ruleA = prog(t, 1.25, 1.85);
    if (ruleA > 0.01) {
      const hw = (fullW - 24) / 2;
      c.save();
      c.globalAlpha = ruleA;
      drawCard(c, xL, 688, hw, 82, th, { dashed: true, stroke: isColor ? th.bad : th.muted, radius: 14 });
      c.fillStyle = isColor ? th.bad : th.muted;
      c.font = "700 23px 'IBM Plex Mono', monospace";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(simple ? '1 MISS  =  TOTALLY FINE' : '1 MISS  =  ACCIDENT', xL + hw / 2, 729);

      drawCard(c, xL + hw + 24, 688, hw, 82, th, { inverted: true, color: th.good, radius: 14 });
      c.fillStyle = th.cosmic ? th.good : th.accentText;
      c.fillText(simple ? 'DAY 5 ✓  =  BACK ON TRACK' : 'DAY 5 ✓  =  STREAK SAVED', xL + hw + 24 + hw / 2, 729);
      c.restore();
    }

    // 2. 30-Second Nightly Audit Card (y = 830 .. 1295)
    const audA = prog(t, Math.max(2.0, tAudit - 0.55), Math.max(2.45, tAudit - 0.10));
    if (audA > 0.01) {
      c.save();
      c.globalAlpha = audA;
      drawCard(c, xL, 835, fullW, 445, th, { radius: 22, color: th.accent, lw: 2.5 });

      c.fillStyle = isColor ? th.accent : th.muted;
      c.font = "700 22px 'IBM Plex Mono', monospace";
      c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillText(simple ? '1-LINE NIGHTLY NOTE' : '30-SECOND NIGHTLY AUDIT', xL + 40, 892);

      c.fillStyle = th.ink;
      c.font = "800 36px 'Archivo', sans-serif";
      c.fillText(simple ? 'How was I 1% better today?' : 'What made today 1% better?', xL + 40, 954);

      // Clean ruled journal box with live deterministic typing!
      const jx = xL + 40, jy = 1005, jw = fullW - 80, jh = 152;
      c.fillStyle = th.faint;
      c.strokeStyle = th.line;
      c.lineWidth = 1.8;
      c.beginPath(); c.roundRect(jx, jy, jw, jh, 14); c.fill(); c.stroke();

      const fullLine = simple ? 'Explained 1 topic out loud (+1%).' : 'Recalled 1 chapter from memory (+1%).';
      const typeU = prog(t, Math.max(2.1, tAudit - 0.35), Math.max(3.8, d - 1.25), (u) => u);
      const shown = fullLine.slice(0, Math.round(fullLine.length * typeU));
      const blink = Math.floor(t * 3.5) % 2 === 0 ? '|' : '';

      c.fillStyle = th.ink;
      c.font = "600 29px 'IBM Plex Mono', monospace";
      c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillText('> ' + shown + blink, jx + 28, jy + jh / 2);

      c.fillStyle = th.muted;
      c.font = "600 22px 'IBM Plex Mono', monospace";
      c.fillText(simple ? 'ONE LINE AT NIGHT  →  TRAINS YOUR BRAIN' : 'ONE LINE NIGHTLY  →  REWIRES DOPAMINE LOOP', xL + 40, 1222);
      c.restore();
    }
  }

  // ---------------------------------------------------------------- SCENE 6: Proof 121 Hours/Year + Seamless Infinite Loop
  function renderProofLoop(g, c, W, H, t, dur, th, cueBoost, p) {
    const d = Math.max(3.0, dur);
    const simple = !!(p && p.simple);
    const isColor = th.cosmic || th.pop;
    drawHeader(c, W, th, null, simple ? 'THE REAL RESULT' : 'THE COMPOUND RESULT', simple ? 'ONE SMALL WIN TONIGHT' : 'START WITH ONE TINY WIN', t / Math.max(1, d * 0.35));

    const xL = 110, xR = W - 110, fullW = xR - xL;
    const cx = W / 2;

    // 1. Clean Equation Strip (y = 370 .. 462)
    const eqA = prog(t, 0.08, 0.45);
    c.save();
    c.globalAlpha = eqA;
    drawCard(c, xL, 370, fullW, 92, th, { radius: 16, color: th.primary });
    c.fillStyle = th.ink;
    c.font = "700 32px 'IBM Plex Mono', monospace";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('20 MIN / DAY   ×   365 DAYS   =', cx, 416);
    c.restore();

    // 2. Monumental Climax Plate: 121 HOURS / YEAR (y = 505 .. 805)
    const pop = prog(t, 0.45, 1.05, outBack);
    const hrs = Math.round(lerp(1, 121, prog(t, 0.48, 1.65, outQuart)));
    c.save();
    c.globalAlpha = prog(t, 0.40, 0.72);
    c.translate(cx, 655);
    const sc = lerp(0.86, 1.0 + cueBoost * 0.03, clamp(pop, 0, 1.06));
    c.scale(sc, sc);
    drawCard(c, -fullW / 2, -150, fullW, 300, th, { inverted: true, color: th.accent, radius: 26 });

    const fg = th.cosmic ? th.highlight : th.accentText;
    const subFg = th.cosmic ? hexRgba(th.ink, 0.82) : hexRgba(th.accentText, 0.78);
    c.fillStyle = fg;
    c.font = "800 132px 'Archivo', sans-serif";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText(`${hrs} HRS`, 0, -24);

    c.fillStyle = subFg;
    c.font = "700 26px 'IBM Plex Mono', monospace";
    c.fillText(simple ? 'OF REAL SKILL EVERY YEAR' : 'DEEP FOCUSED MASTERY  EVERY YEAR', 0, 84);
    c.restore();

    // 3. Seamless Infinite Loop Re-Charge Ring (y = 875 .. 1315)
    const loopCx = cx, loopCy = 1075, R = 148;
    const ringA = prog(t, d * 0.42, d * 0.60);
    const ringU = prog(t, d * 0.45, d - 0.12, inOutCubic);
    if (ringA > 0.01) {
      c.save();
      c.globalAlpha = ringA;
      if (th.cosmic) drawHalo(c, loopCx, loopCy, 250, th.primary, 0.28);

      // Track ring
      c.strokeStyle = th.line;
      c.lineWidth = 10;
      c.beginPath(); c.arc(loopCx, loopCy, R, 0, Math.PI * 2); c.stroke();

      // Active sweeping loop arc
      c.strokeStyle = isColor ? th.primary : th.ink;
      c.lineWidth = 10;
      c.lineCap = 'round';
      c.beginPath();
      c.arc(loopCx, loopCy, R, -Math.PI / 2, -Math.PI / 2 + ringU * Math.PI * 2);
      c.stroke();

      // Center "+1%" priming the seamless loop back to Scene 1!
      c.fillStyle = th.pop ? th.accent : th.ink;
      c.font = "800 72px 'Archivo', sans-serif";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('+1%', loopCx, loopCy - 10);

      c.fillStyle = th.muted;
      c.font = "600 21px 'IBM Plex Mono', monospace";
      c.fillText('TONIGHT', loopCx, loopCy + 48);

      c.fillStyle = th.ink2;
      c.font = "700 24px 'IBM Plex Mono', monospace";
      c.fillText('SAVE THIS · START TODAY', loopCx, loopCy + R + 54);
      c.restore();
    }
  }

  MX.template('gt_viral_minimal', {
    fluid: true,
    init(g, p) {
      const W = g.ctx.canvas.width, H = g.ctx.canvas.height;
      const r = rng(Number(p.seed || 303));
      const stars = [];
      for (let i = 0; i < 80; i++) {
        stars.push({
          x: r() * W, y: r() * H, r: 0.9 + r() * 1.7,
          a: 0.08 + r() * 0.20, vx: (r() - 0.5) * 6, vy: -2 - r() * 7, ph: r() * 6.28,
        });
      }
      return { stars };
    },
    render(g, t, dur, p, st) {
      const c = g.ctx, W = c.canvas.width, H = c.canvas.height;
      const th = getTheme(p);
      const cueBoost = (g.cues || []).reduce((mx, q) => Math.max(mx, g.cueFlash(q.id, t, 0.35)), 0);

      drawStageBackdrop(c, W, H, t, th, st.stars);

      const mode = p.mode || 'hook_37x_split';
      if (mode === 'ice_threshold') {
        renderIceThreshold(g, c, W, H, t, dur, th, cueBoost, p);
      } else if (mode === 'step1_floor_cue') {
        renderStep1Floor(g, c, W, H, t, dur, th, cueBoost, p);
      } else if (mode === 'step2_upgrade_1pct') {
        renderStep2Upgrade(g, c, W, H, t, dur, th, cueBoost, p);
      } else if (mode === 'step3_never_miss_twice') {
        renderStep3Audit(g, c, W, H, t, dur, th, cueBoost, p);
      } else if (mode === 'proof_120hrs_loop') {
        renderProofLoop(g, c, W, H, t, dur, th, cueBoost, p);
      } else {
        renderHookSplit(g, c, W, H, t, dur, th, cueBoost, p);
      }
    },
  });
})();
