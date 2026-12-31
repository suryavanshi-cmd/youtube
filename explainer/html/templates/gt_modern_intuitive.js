/* gt_modern_intuitive — 2026 Modern Bento & Visual-Metaphor Shorts Engine for Good Teacher.
 *
 * Designed for maximum instant visual intuition (readable even with sound muted):
 *   - 6 Modern Visual-First Scenes:
 *       1. scale_orb_hook   — Animated scaling orbs (37.78x giant vs 0.03x tiny dot) + dual curve
 *       2. ice_thermometer  — Glass thermometer gauge (25°->32°F) + melting 3D ice cube + hidden work bar
 *       3. clock_habit_link — 120m X vs 20m focus clock dial + Coffee->Book icon link + 7 habit rings
 *       4. recall_bento_grid— Closed book->Brain spark recall diagram + 2x2 Bento icon grid (Study/Gym/Sleep/Food)
 *       5. chain_link_note  — 7-day chain-link (Day 4 break -> Day 5 green weld) + modern nightly note card
 *       6. bento_121_loop   — 20m -> 10h -> 121 HRS Bento ladder + 12-month mastery blocks + +1% loop ring
 *
 *   - 5 Distinct Modern Themes (params.palette):
 *       "black_pop"  — Pitch-Black (#07080B) + White ink + Yellow/Red/Green/Blue pop accents
 *       "white_pop"  — Snow-White (#FFFFFF) + Jet-Black ink + Cobalt/Emerald/Crimson/Amber accents
 *       "white_mono" — Pure Gallery White (#FAFAFA) + Pure Jet-Black ink (B&W Swiss)
 *       "black_mono" — Pure Pitch-Black (#07080B) + Pure White ink (W&B Noir)
 *       "bw_flip"    — Dynamic White <-> Black alternating stage (params.flip_side: "light"|"dark")
 *                      with a sleek obsidian caption dock below y=1425 for 100% caption contrast.
 *
 * Pure deterministic function of `t`: seeded PRNG only, zero wall-clock state.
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

  function hexRgba(hex, a) {
    const n = parseInt(hex.slice(1), 16);
    return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${clamp(a, 0, 1).toFixed(4)})`;
  }

  const PALETTES = {
    black_pop: {
      light: false, color: true, dock: false,
      bg: '#07080B', surface: '#10131C', surface2: '#171C28',
      ink: '#FFFFFF', ink2: '#CBD5E1', muted: '#94A3B8', line: 'rgba(255,255,255,0.13)',
      yellow: '#FFD60A', yellowFg: '#07080B',
      red: '#FF3B30', redFg: '#FFFFFF',
      green: '#22C55E', greenFg: '#07080B',
      blue: '#3B82F6', blueFg: '#FFFFFF',
    },
    white_pop: {
      light: true, color: true, dock: false,
      bg: '#FFFFFF', surface: '#F8FAFC', surface2: '#F1F5F9',
      ink: '#0B0D12', ink2: '#334155', muted: '#64748B', line: '#E2E8F0',
      yellow: '#F59E0B', yellowFg: '#FFFFFF',
      red: '#DC2626', redFg: '#FFFFFF',
      green: '#16A34A', greenFg: '#FFFFFF',
      blue: '#2563EB', blueFg: '#FFFFFF',
    },
    white_mono: {
      light: true, color: false, dock: false,
      bg: '#FAFAFA', surface: '#FFFFFF', surface2: '#F2F4F7',
      ink: '#0B0D12', ink2: '#344054', muted: '#667085', line: '#D0D5DD',
      yellow: '#0B0D12', yellowFg: '#FFFFFF',
      red: '#667085', redFg: '#FFFFFF',
      green: '#0B0D12', greenFg: '#FFFFFF',
      blue: '#1D2939', blueFg: '#FFFFFF',
    },
    black_mono: {
      light: false, color: false, dock: false,
      bg: '#07080B', surface: '#101218', surface2: '#191C24',
      ink: '#FFFFFF', ink2: '#D0D5DD', muted: '#8A94A6', line: 'rgba(255,255,255,0.16)',
      yellow: '#FFFFFF', yellowFg: '#07080B',
      red: '#64748B', redFg: '#FFFFFF',
      green: '#FFFFFF', greenFg: '#07080B',
      blue: '#E2E8F0', blueFg: '#07080B',
    },
  };

  function resolveTheme(p) {
    if (p.palette === 'bw_flip') {
      const base = (p.flip_side === 'light') ? PALETTES.white_pop : PALETTES.black_pop;
      return Object.assign({}, base, { dock: true });
    }
    return PALETTES[p.palette] || PALETTES.black_pop;
  }

  // ---------------------------------------------------------------- Modern Bento Primitives
  function drawBackdrop(c, W, H, th) {
    c.fillStyle = th.bg;
    c.fillRect(0, 0, W, H);

    // Ultra-subtle modern dot grid inside the stage area (180..1390)
    c.fillStyle = th.light ? 'rgba(11,13,18,0.055)' : 'rgba(255,255,255,0.045)';
    for (let y = 210; y <= 1370; y += 56) {
      for (let x = 96; x <= W - 96; x += 56) {
        c.beginPath(); c.arc(x, y, 1.5, 0, Math.PI * 2); c.fill();
      }
    }

    // For dynamic Black<->White flip mode, dock a sleek obsidian caption footer so white/yellow karaoke pops cleanly
    if (th.dock) {
      c.fillStyle = '#07080B';
      c.fillRect(0, 1425, W, H - 1425);
      c.fillStyle = th.light ? '#0B0D12' : 'rgba(255,255,255,0.14)';
      c.fillRect(0, 1425, W, 3);
    }
  }

  function drawBento(c, x, y, w, h, th, o = {}) {
    const r = o.r !== undefined ? o.r : 26;
    c.save();
    if (o.solid) {
      c.fillStyle = o.solid;
      c.strokeStyle = o.stroke || o.solid;
      c.lineWidth = o.lw || 2;
    } else {
      c.fillStyle = o.fill || th.surface;
      c.strokeStyle = o.stroke || th.line;
      c.lineWidth = o.lw || 2;
    }
    if (o.dashed) c.setLineDash([9, 8]);
    c.beginPath();
    c.roundRect(x, y, w, h, r);
    c.fill();
    c.stroke();
    c.restore();
  }

  function drawHeader(c, W, th, badge, kicker, title, t) {
    const xL = 96;
    const a = prog(t, 0, 0.30);
    const dy = lerp(16, 0, outCubic(a));
    c.save();
    c.globalAlpha = a;
    c.translate(0, dy);
    if (badge) {
      drawBento(c, xL, 210, 68, 68, th, { solid: th.yellow, r: 18 });
      c.fillStyle = th.yellowFg;
      c.font = "800 30px 'IBM Plex Mono', monospace";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(badge, xL + 34, 245);

      c.fillStyle = th.muted;
      c.font = "700 20px 'IBM Plex Mono', monospace";
      c.textAlign = 'left';
      c.fillText(kicker, xL + 88, 227);
      c.fillStyle = th.ink;
      c.font = "800 46px 'Archivo', sans-serif";
      c.fillText(title, xL + 88, 265);
    } else {
      c.fillStyle = th.muted;
      c.font = "700 21px 'IBM Plex Mono', monospace";
      c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillText(kicker, xL, 222);
      c.fillStyle = th.ink;
      c.font = "800 50px 'Archivo', sans-serif";
      c.fillText(title, xL, 272);
    }
    c.restore();
  }

  function drawCheck(c, cx, cy, sz, col, lw = 4.5) {
    c.save();
    c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round'; c.lineJoin = 'round';
    c.beginPath();
    c.moveTo(cx - sz * 0.42, cy + sz * 0.04);
    c.lineTo(cx - sz * 0.10, cy + sz * 0.36);
    c.lineTo(cx + sz * 0.46, cy - sz * 0.34);
    c.stroke();
    c.restore();
  }

  function drawCross(c, cx, cy, sz, col, lw = 4.5) {
    c.save();
    c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round';
    c.beginPath();
    c.moveTo(cx - sz * 0.35, cy - sz * 0.35); c.lineTo(cx + sz * 0.35, cy + sz * 0.35);
    c.moveTo(cx + sz * 0.35, cy - sz * 0.35); c.lineTo(cx - sz * 0.35, cy + sz * 0.35);
    c.stroke();
    c.restore();
  }

  function drawMiniIcon(c, kind, cx, cy, r, col) {
    c.save();
    c.translate(cx, cy);
    c.strokeStyle = col; c.fillStyle = hexRgba(col, 0.18);
    c.lineWidth = 3.2; c.lineCap = 'round'; c.lineJoin = 'round';
    if (kind === 'coffee') {
      c.beginPath(); c.roundRect(-r * 0.55, -r * 0.25, r * 0.95, r * 0.85, [4, 4, 16, 16]); c.fill(); c.stroke();
      c.beginPath(); c.arc(r * 0.42, r * 0.12, r * 0.26, -Math.PI / 2, Math.PI / 2); c.stroke();
      for (const sx of [-r * 0.25, r * 0.05]) {
        c.beginPath(); c.moveTo(sx, -r * 0.42); c.quadraticCurveTo(sx + 6, -r * 0.62, sx - 2, -r * 0.82); c.stroke();
      }
    } else if (kind === 'book') {
      c.beginPath();
      c.moveTo(0, -r * 0.35); c.quadraticCurveTo(-r * 0.45, -r * 0.55, -r * 0.85, -r * 0.30);
      c.lineTo(-r * 0.85, r * 0.45); c.quadraticCurveTo(-r * 0.45, r * 0.25, 0, r * 0.45); c.closePath(); c.fill(); c.stroke();
      c.beginPath();
      c.moveTo(0, -r * 0.35); c.quadraticCurveTo(r * 0.45, -r * 0.55, r * 0.85, -r * 0.30);
      c.lineTo(r * 0.85, r * 0.45); c.quadraticCurveTo(r * 0.45, r * 0.25, 0, r * 0.45); c.closePath(); c.fill(); c.stroke();
    } else if (kind === 'gym') {
      c.beginPath(); c.roundRect(-r * 0.82, -r * 0.42, r * 0.30, r * 0.84, 7); c.fill(); c.stroke();
      c.beginPath(); c.roundRect(r * 0.52, -r * 0.42, r * 0.30, r * 0.84, 7); c.fill(); c.stroke();
      c.lineWidth = 6; c.beginPath(); c.moveTo(-r * 0.52, 0); c.lineTo(r * 0.52, 0); c.stroke();
    } else if (kind === 'sleep') {
      c.beginPath();
      c.arc(0, 0, r * 0.62, 0.45, Math.PI * 1.65);
      c.quadraticCurveTo(-r * 0.22, -r * 0.08, Math.cos(0.45) * r * 0.62, Math.sin(0.45) * r * 0.62);
      c.closePath(); c.fill(); c.stroke();
    } else if (kind === 'food') {
      c.beginPath();
      c.moveTo(-r * 0.55, r * 0.45);
      c.quadraticCurveTo(-r * 0.55, -r * 0.55, r * 0.60, -r * 0.55);
      c.quadraticCurveTo(r * 0.55, r * 0.55, -r * 0.55, r * 0.45); c.fill(); c.stroke();
      c.beginPath(); c.moveTo(-r * 0.42, r * 0.35); c.lineTo(r * 0.26, -r * 0.26); c.stroke();
    } else if (kind === 'bulb') {
      c.beginPath(); c.arc(0, -r * 0.18, r * 0.48, Math.PI * 0.8, Math.PI * 2.2); c.fill(); c.stroke();
      c.beginPath(); c.moveTo(-r * 0.22, r * 0.30); c.lineTo(r * 0.22, r * 0.30);
      c.moveTo(-r * 0.16, r * 0.52); c.lineTo(r * 0.16, r * 0.52); c.stroke();
    }
    c.restore();
  }

  // ---------------------------------------------------------------- SCENE 1: Intuitive Scaling Orbs (37.78x vs 0.03x)
  function renderScaleOrbHook(g, c, W, H, t, dur, th, cueBoost) {
    const d = Math.max(3.0, dur);
    const tUp = (g.cue && g.cue('up')) ? g.cue('up').t : d * 0.32;
    const tDown = (g.cue && g.cue('down')) ? g.cue('down').t : d * 0.68;

    drawHeader(c, W, th, null, 'THE 1% RULE', '1% BETTER EVERY DAY', t);

    const xL = 96, fullW = W - 192;

    // Top Bento: Intuitive Visual Scale Comparison (Giant 37.78x Orb vs Tiny 0.03x Dot!)
    const topY = 325, topH = 490;
    drawBento(c, xL, topY, fullW, topH, th, { r: 28 });

    // Live Day Counter Pill top-right of Bento
    const dayU = prog(t, 0.15, Math.max(1.8, tUp + 0.65), outQuart);
    const dayNum = Math.max(1, Math.min(365, Math.round(1 + dayU * 364)));
    drawBento(c, xL + fullW - 220, topY + 24, 194, 46, th, { fill: th.surface2, r: 23, lw: 1.5 });
    c.fillStyle = th.ink;
    c.font = "700 21px 'IBM Plex Mono', monospace";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText(`DAY ${dayNum} / 365`, xL + fullW - 123, topY + 47);

    // Left Hero: Giant Expanding +1% Orb
    const upVal = 1 + 36.78 * dayU;
    const orbCx = xL + 290, orbCy = topY + 260;
    const orbR = lerp(42, 178, outBack(dayU)) + cueBoost * 8;
    // Outer ripple rings
    c.strokeStyle = hexRgba(th.yellow, 0.28);
    c.lineWidth = 2.5;
    c.beginPath(); c.arc(orbCx, orbCy, orbR + 24, 0, Math.PI * 2); c.stroke();
    c.fillStyle = th.yellow;
    c.beginPath(); c.arc(orbCx, orbCy, Math.max(20, orbR), 0, Math.PI * 2); c.fill();

    c.fillStyle = th.yellowFg;
    c.font = "700 22px 'IBM Plex Mono', monospace";
    c.fillText('+1% / DAY', orbCx, orbCy - 60);
    c.font = "800 72px 'Archivo', sans-serif";
    c.fillText(`${upVal.toFixed(2)}×`, orbCx, orbCy + 6);
    c.font = "700 19px 'IBM Plex Mono', monospace";
    c.fillText('1 YEAR', orbCx, orbCy + 68);

    // Right Contrast: Shrinking -1% Dot (appears when spoken!)
    const dnA = prog(t, Math.max(0.5, tDown - 0.55), Math.max(0.9, tDown - 0.15));
    const dnU = prog(t, Math.max(0.55, tDown - 0.45), Math.max(1.2, tDown + 0.50), outQuart);
    if (dnA > 0.01) {
      const dotCx = xL + fullW - 185, dotCy = topY + 260;
      const dotR = lerp(68, 22, dnU);
      c.save();
      c.globalAlpha = dnA;
      // Ghost ring showing original 1.0x size so shrinkage is INSTANTLY obvious!
      c.strokeStyle = hexRgba(th.red, 0.45);
      c.lineWidth = 2.5;
      c.setLineDash([7, 7]);
      c.beginPath(); c.arc(dotCx, dotCy, 76, 0, Math.PI * 2); c.stroke();
      c.setLineDash([]);

      c.fillStyle = th.red;
      c.beginPath(); c.arc(dotCx, dotCy, dotR, 0, Math.PI * 2); c.fill();

      c.fillStyle = th.red;
      c.font = "800 52px 'Archivo', sans-serif";
      c.fillText(`${lerp(1.0, 0.03, dnU).toFixed(2)}×`, dotCx, dotCy + 124);
      c.fillStyle = th.muted;
      c.font = "700 20px 'IBM Plex Mono', monospace";
      c.fillText('-1% / DAY', dotCx, dotCy - 108);
      c.restore();
    }

    // Bottom Bento: Clean Smooth Curve + 1,259x Gap Pill
    const botY = 845, botH = 515;
    drawBento(c, xL, botY, fullW, botH, th, { r: 28 });

    const ax0 = xL + 44, ax1 = xL + fullW - 44, ayBase = botY + 310, ayTop = botY + 64, ayBot = botY + 392;
    c.strokeStyle = th.line; c.lineWidth = 2;
    c.setLineDash([8, 8]);
    c.beginPath(); c.moveTo(ax0, ayBase); c.lineTo(ax1, ayBase); c.stroke();
    c.setLineDash([]);

    // Rising curve + subtle gradient fill
    const N = 48, endN = Math.max(1, Math.round(N * dayU));
    c.beginPath();
    c.moveTo(ax0, ayBase);
    let lx = ax0, ly = ayBase;
    for (let i = 0; i <= endN; i++) {
      const u = i / N;
      const x = lerp(ax0, ax1, u);
      const y = lerp(ayBase, ayTop, (Math.pow(1.01, u * 365) - 1) / 36.78);
      c.lineTo(x, y); lx = x; ly = y;
    }
    c.lineTo(lx, ayBase); c.closePath();
    c.fillStyle = hexRgba(th.yellow, th.light ? 0.14 : 0.12);
    c.fill();

    c.strokeStyle = th.yellow; c.lineWidth = 6; c.lineCap = 'round';
    c.beginPath();
    for (let i = 0; i <= endN; i++) {
      const u = i / N;
      const x = lerp(ax0, ax1, u);
      const y = lerp(ayBase, ayTop, (Math.pow(1.01, u * 365) - 1) / 36.78);
      if (i === 0) c.moveTo(x, y); else c.lineTo(x, y);
    }
    c.stroke();
    c.fillStyle = th.ink; c.beginPath(); c.arc(lx, ly, 9, 0, Math.PI * 2); c.fill();

    // Decaying curve
    if (dnU > 0.01) {
      const dN = Math.max(1, Math.round(36 * dnU));
      c.strokeStyle = th.red; c.lineWidth = 4; c.setLineDash([10, 8]);
      c.beginPath();
      for (let i = 0; i <= dN; i++) {
        const u = i / 36;
        const x = lerp(ax0, ax1, u);
        const y = lerp(ayBase, ayBot, 1 - Math.pow(0.99, u * 365));
        if (i === 0) c.moveTo(x, y); else c.lineTo(x, y);
      }
      c.stroke(); c.setLineDash([]);
    }

    // Bottom punch strip inside card
    drawBento(c, xL + 36, botY + 422, fullW - 72, 66, th, { fill: th.surface2, r: 16, lw: 1.5 });
    c.fillStyle = th.ink;
    c.font = "800 26px 'IBM Plex Mono', monospace";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('SAME 365 DAYS  ·  1,259× DIFFERENCE', W / 2, botY + 455);
  }

  // ---------------------------------------------------------------- SCENE 2: Glass Thermometer + Melting Ice Cube
  function renderIceThermometer(g, c, W, H, t, dur, th, cueBoost) {
    const d = Math.max(3.5, dur);
    const tMelt = (g.cue && g.cue('melt')) ? g.cue('melt').t : d * 0.58;

    drawHeader(c, W, th, null, 'MONTH ONE', "DON'T QUIT TOO EARLY", t);

    const xL = 96, fullW = W - 192;
    const heatU = prog(t, 0.20, tMelt + 0.08, inOutCubic);
    const meltU = prog(t, tMelt - 0.04, tMelt + 0.65, outQuart);
    const isMelted = meltU >= 0.18;
    const tempF = isMelted ? 32 : Math.min(31, Math.floor(25 + heatU * 6.99));

    // Left Bento: Visual Thermometer Gauge (w = 300, h = 640)
    const topY = 335, cardH = 640;
    const leftW = 300;
    drawBento(c, xL, topY, leftW, cardH, th, { r: 28, stroke: isMelted ? th.green : th.line, lw: isMelted ? 3 : 2 });

    // Thermometer glass tube + bulb
    const tx = xL + 110, ty0 = topY + 90, ty1 = topY + 485;
    c.fillStyle = th.surface2;
    c.strokeStyle = th.line; c.lineWidth = 3;
    c.beginPath(); c.roundRect(tx - 24, ty0, 48, ty1 - ty0, 24); c.fill(); c.stroke();
    c.beginPath(); c.arc(tx, ty1 + 26, 46, 0, Math.PI * 2); c.fill(); c.stroke();

    // Mercury fill climbing smoothly
    const fillCol = isMelted ? th.green : th.blue;
    const fillTop = lerp(ty1 - 40, ty0 + 28, heatU);
    c.fillStyle = fillCol;
    c.beginPath(); c.roundRect(tx - 14, fillTop, 28, ty1 - fillTop + 10, 14); c.fill();
    c.beginPath(); c.arc(tx, ty1 + 26, 34, 0, Math.PI * 2); c.fill();

    // Crisp degree tick markers on right of tube
    const ticks = [[25, 0], [28, 0.43], [31, 0.86], [32, 1.0]];
    c.font = "700 22px 'IBM Plex Mono', monospace";
    c.textAlign = 'left'; c.textBaseline = 'middle';
    for (const [deg, frac] of ticks) {
      const y = lerp(ty1 - 40, ty0 + 28, frac);
      const hit = tempF >= deg;
      c.strokeStyle = hit ? fillCol : th.muted;
      c.lineWidth = deg === 32 ? 3.5 : 2;
      c.beginPath(); c.moveTo(tx + 34, y); c.lineTo(tx + 54, y); c.stroke();
      c.fillStyle = deg === 32 ? (isMelted ? th.green : th.yellow) : (hit ? th.ink : th.muted);
      c.fillText(`${deg}°F`, tx + 64, y);
    }

    // Right Bento: 3D Melting Ice Cube + Big Status Hero (w = 560, h = 640)
    const rx = xL + leftW + 28, rw = fullW - leftW - 28;
    drawBento(c, rx, topY, rw, cardH, th, { r: 28, solid: isMelted ? th.green : undefined, stroke: isMelted ? th.green : th.blue, lw: 3 });

    const fg = isMelted ? th.greenFg : th.ink;
    const fgSub = isMelted ? hexRgba(th.greenFg, 0.8) : th.muted;

    // Big clean temperature readout at top of right Bento
    c.fillStyle = fg;
    c.font = "800 108px 'Archivo', sans-serif";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText(`${tempF}°F`, rx + rw / 2, topY + 112);

    c.fillStyle = fgSub;
    c.font = "700 24px 'IBM Plex Mono', monospace";
    c.fillText(isMelted ? 'MELTS INSTANTLY!' : 'STILL HARD ICE', rx + rw / 2, topY + 190);

    // Isometric Ice Cube with Melt Ripples
    c.save();
    c.translate(rx + rw / 2, topY + 410);
    if (meltU > 0.01) {
      for (let k = 0; k < 2; k++) {
        const rk = clamp(meltU * 1.3 - k * 0.25);
        c.strokeStyle = hexRgba(fg, (1 - rk) * 0.65);
        c.lineWidth = 3.5;
        c.beginPath(); c.ellipse(0, 92, lerp(60, 210, rk), lerp(18, 56, rk), 0, 0, Math.PI * 2); c.stroke();
      }
      c.fillStyle = hexRgba(fg, 0.16 * meltU);
      c.beginPath(); c.ellipse(0, 92, lerp(45, 175, meltU), lerp(12, 42, meltU), 0, 0, Math.PI * 2); c.fill();
    }
    const sz = lerp(108, 60, meltU);
    const jitter = tempF >= 30 && !isMelted ? Math.sin(t * 48) * 3 : 0;
    c.translate(jitter, meltU * 30);

    const edge = isMelted ? fg : th.blue;
    c.strokeStyle = edge; c.lineWidth = 3.5; c.lineJoin = 'round';
    c.fillStyle = hexRgba(edge, 0.30);
    c.beginPath(); c.moveTo(0, -sz); c.lineTo(sz * 0.9, -sz * 0.5); c.lineTo(0, 0); c.lineTo(-sz * 0.9, -sz * 0.5); c.closePath(); c.fill(); c.stroke();
    c.fillStyle = hexRgba(edge, 0.18);
    c.beginPath(); c.moveTo(-sz * 0.9, -sz * 0.5); c.lineTo(0, 0); c.lineTo(0, sz); c.lineTo(-sz * 0.9, sz * 0.5); c.closePath(); c.fill(); c.stroke();
    c.fillStyle = hexRgba(edge, 0.10);
    c.beginPath(); c.moveTo(sz * 0.9, -sz * 0.5); c.lineTo(0, 0); c.lineTo(0, sz); c.lineTo(sz * 0.9, sz * 0.5); c.closePath(); c.fill(); c.stroke();
    c.restore();

    // Bottom Intuitive Energy Charge Bar Bento (y = 1005 .. 1345)
    const botY = 1010, botH = 330;
    drawBento(c, xL, botY, fullW, botH, th, { r: 28 });
    c.fillStyle = th.muted;
    c.font = "700 22px 'IBM Plex Mono', monospace";
    c.textAlign = 'left'; c.textBaseline = 'middle';
    c.fillText('HIDDEN PROGRESS  ·  DAYS 1–30', xL + 40, botY + 62);

    c.fillStyle = th.ink;
    c.font = "800 36px 'Archivo', sans-serif";
    c.fillText(isMelted ? 'All that quiet work pays off at once!' : 'Your daily effort is building up silently', xL + 40, botY + 122);

    // Segmented visual battery bar (10 clean blocks filling up!)
    const segs = 10, sg = 14, bw = (fullW - 80 - sg * (segs - 1)) / segs;
    const fillProg = prog(t, 0.45, d * 0.85, outCubic);
    for (let i = 0; i < segs; i++) {
      const lit = fillProg * segs > i + 0.15;
      const sx = xL + 40 + i * (bw + sg);
      const col = i >= 8 ? th.green : (i >= 5 ? th.yellow : th.blue);
      c.fillStyle = lit ? col : th.surface2;
      c.strokeStyle = lit ? col : th.line;
      c.lineWidth = 2;
      c.beginPath(); c.roundRect(sx, botY + 185, bw, 88, 14); c.fill(); c.stroke();
    }
  }

  // ---------------------------------------------------------------- SCENE 3: Clock Dial + Coffee-to-Book Habit Link
  function renderClockHabitLink(g, c, W, H, t, dur, th, cueBoost) {
    const d = Math.max(3.5, dur);
    drawHeader(c, W, th, '01', 'STEP ONE  ·  KEEP IT EASY', 'START SMALL, NEVER SKIP', t);

    const xL = 96, fullW = W - 192;
    const halfW = (fullW - 28) / 2;
    const topY = 325, topH = 400;

    // Left Clock Card: Overloaded 2-Hour Plan (Crossed out Red!)
    const leftA = prog(t, 0.10, 0.45);
    const xOut = prog(t, 0.65, 1.25, outBack);
    c.save(); c.globalAlpha = leftA;
    drawBento(c, xL, topY, halfW, topH, th, { dashed: true, stroke: th.red, r: 28 });
    const lcx = xL + halfW / 2, lcy = topY + 175;
    c.fillStyle = hexRgba(th.red, 0.16); c.strokeStyle = th.red; c.lineWidth = 4;
    c.beginPath(); c.arc(lcx, lcy, 94, 0, Math.PI * 2); c.fill(); c.stroke();
    c.fillStyle = th.red;
    c.font = "800 44px 'Archivo', sans-serif";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('2 HRS', lcx, lcy);
    if (xOut > 0.05) drawCross(c, lcx, lcy, 150 * clamp(xOut), th.red, 8);
    c.fillStyle = th.red; c.font = "700 22px 'IBM Plex Mono', monospace";
    c.fillText('TOO BIG  ·  QUIT DAY 4', lcx, topY + 335);
    c.restore();

    // Right Clock Card: Crisp 20-Minute Focus Wedge (Bold Yellow!)
    const rightA = prog(t, 0.95, 1.45);
    const wedgeU = prog(t, 1.05, 2.05, outQuart);
    c.save(); c.globalAlpha = rightA;
    drawBento(c, xL + halfW + 28, topY, halfW, topH, th, { solid: th.yellow, r: 28 });
    const rcx = xL + halfW + 28 + halfW / 2, rcy = topY + 175;
    c.strokeStyle = hexRgba(th.yellowFg, 0.28); c.lineWidth = 5;
    c.beginPath(); c.arc(rcx, rcy, 96, 0, Math.PI * 2); c.stroke();
    // 20-minute slice (1/3 of clock = 120 deg)
    c.fillStyle = th.yellowFg;
    c.beginPath(); c.moveTo(rcx, rcy);
    c.arc(rcx, rcy, 88, -Math.PI / 2, -Math.PI / 2 + (Math.PI * 2 / 3) * wedgeU);
    c.closePath(); c.fill();
    c.fillStyle = th.yellow;
    c.beginPath(); c.arc(rcx, rcy, 48, 0, Math.PI * 2); c.fill();
    c.fillStyle = th.yellowFg;
    c.font = "800 32px 'Archivo', sans-serif";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('20m', rcx, rcy + 2);
    c.font = "800 23px 'IBM Plex Mono', monospace";
    c.fillText('EASY TO START ✓', rcx, topY + 335);
    c.restore();

    // Middle Visual Formula Bento: Coffee/Tea Icon -> Open Book Icon (y = 755 .. 1045)
    const midY = 755, midH = 285;
    const midA = prog(t, 2.10, 2.65);
    if (midA > 0.01) {
      c.save(); c.globalAlpha = midA;
      drawBento(c, xL, midY, fullW, midH, th, { r: 28, stroke: th.blue, lw: 2.5 });
      c.fillStyle = th.blue;
      c.font = "700 21px 'IBM Plex Mono', monospace";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('LINK TO ONE DAILY HABIT', W / 2, midY + 46);

      // Left icon: Tea/Coffee
      const c1x = xL + 220, iconY = midY + 145;
      drawBento(c, c1x - 95, iconY - 62, 190, 124, th, { fill: th.surface2, r: 22 });
      drawMiniIcon(c, 'coffee', c1x, iconY, 44, th.blue);
      c.fillStyle = th.ink; c.font = "700 24px 'Archivo', sans-serif";
      c.fillText('Tea / Coffee', c1x, midY + 242);

      // Animated center arrow
      const arU = prog(t, 2.55, 3.25, outCubic);
      c.strokeStyle = th.yellow; c.lineWidth = 5; c.lineCap = 'round';
      const ax0 = c1x + 118, ax1 = W - xL - 220 - 118;
      c.beginPath(); c.moveTo(ax0, iconY); c.lineTo(lerp(ax0, ax1, arU), iconY); c.stroke();
      if (arU > 0.7) {
        c.fillStyle = th.yellow;
        c.beginPath(); c.moveTo(ax1 + 8, iconY); c.lineTo(ax1 - 12, iconY - 11); c.lineTo(ax1 - 12, iconY + 11); c.closePath(); c.fill();
      }

      // Right icon: Open Book (20 min)
      const c2x = W - xL - 220;
      drawBento(c, c2x - 95, iconY - 62, 190, 124, th, { fill: th.surface2, r: 22 });
      drawMiniIcon(c, 'book', c2x, iconY, 44, th.green);
      c.fillStyle = th.ink; c.font = "700 24px 'Archivo', sans-serif";
      c.fillText('20 Min Focus', c2x, midY + 242);
      c.restore();
    }

    // Bottom: 7 Modern Circular Habit Rings (y = 1075 .. 1350)
    const botY = 1075, botH = 270;
    const botA = prog(t, d * 0.50, d * 0.62);
    if (botA > 0.01) {
      c.save(); c.globalAlpha = botA;
      drawBento(c, xL, botY, fullW, botH, th, { r: 28 });
      c.fillStyle = th.muted; c.font = "700 21px 'IBM Plex Mono', monospace";
      c.textAlign = 'left'; c.fillText('SAME TIME · EVERY SINGLE DAY', xL + 40, botY + 52);

      const days = ['M', 'T', 'W', 'T', 'F', 'S', 'S'];
      const span = (fullW - 140) / 6;
      for (let i = 0; i < 7; i++) {
        const cx = xL + 70 + i * span, cy = botY + 158;
        const u = prog(t, d * 0.56 + i * 0.14, d * 0.56 + i * 0.14 + 0.30, outCubic);
        c.strokeStyle = th.line; c.lineWidth = 7;
        c.beginPath(); c.arc(cx, cy, 42, 0, Math.PI * 2); c.stroke();
        if (u > 0.01) {
          c.strokeStyle = th.green; c.lineWidth = 7; c.lineCap = 'round';
          c.beginPath(); c.arc(cx, cy, 42, -Math.PI / 2, -Math.PI / 2 + u * Math.PI * 2); c.stroke();
        }
        if (u > 0.8) {
          drawCheck(c, cx, cy, 26, th.green, 5);
        } else {
          c.fillStyle = th.muted; c.font = "700 24px 'IBM Plex Mono', monospace";
          c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(days[i], cx, cy + 1);
        }
      }
      c.restore();
    }
  }

  // ---------------------------------------------------------------- SCENE 4: Book->Brain Recall + 2x2 Bento Icons
  function renderRecallBento(g, c, W, H, t, dur, th, cueBoost) {
    const d = Math.max(3.5, dur);
    drawHeader(c, W, th, '02', 'STEP TWO  ·  LEARN FASTER', 'TEST YOURSELF DAILY', t);

    const xL = 96, fullW = W - 192;
    const halfW = (fullW - 28) / 2;

    // Top Split Visual Recall Contrast (y = 325 .. 685)
    const topY = 325, topH = 350;
    // Left: Just Reading (Red / Muted)
    drawBento(c, xL, topY, halfW, topH, th, { dashed: true, stroke: th.red, r: 28 });
    const lcx = xL + halfW / 2;
    drawMiniIcon(c, 'book', lcx, topY + 125, 52, th.red);
    c.fillStyle = th.muted; c.font = "800 30px 'Archivo', sans-serif";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('JUST READ', lcx, topY + 235);
    c.fillStyle = th.red; c.font = "700 21px 'IBM Plex Mono', monospace";
    c.fillText('FORGET FAST ✕', lcx, topY + 288);

    // Right: Say It Out Loud (Green Solid Hero!)
    const rPop = prog(t, 0.70, 1.35, outBack);
    c.save(); c.globalAlpha = prog(t, 0.65, 1.05);
    c.translate(xL + halfW + 28 + halfW / 2, topY + topH / 2);
    const rsc = lerp(0.90, 1.0 + cueBoost * 0.02, clamp(rPop, 0, 1.05));
    c.scale(rsc, rsc);
    drawBento(c, -halfW / 2, -topH / 2, halfW, topH, th, { solid: th.green, r: 28 });
    drawMiniIcon(c, 'bulb', 0, -55, 56, th.greenFg);
    c.fillStyle = th.greenFg; c.font = "800 30px 'Archivo', sans-serif";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('SAY OUT LOUD', 0, 56);
    c.font = "800 21px 'IBM Plex Mono', monospace";
    c.fillText('REMEMBER MORE ✓', 0, 108);
    c.restore();

    // Bottom 2x2 Modern Apple Bento Habit Grid (y = 715 .. 1350)
    c.fillStyle = th.muted; c.font = "700 21px 'IBM Plex Mono', monospace";
    c.textAlign = 'left'; c.fillText('ADD +1% IN ANY PART OF LIFE', xL, 718);

    const tiles = [
      { icon: 'book', tag: 'STUDY', line1: '1 harder question', col: th.blue, t0: 1.9 },
      { icon: 'gym', tag: 'GYM', line1: '+1 extra rep', col: th.yellow, t0: 2.9 },
      { icon: 'sleep', tag: 'SLEEP', line1: '15 min early', col: th.blue, t0: 3.9 },
      { icon: 'food', tag: 'FOOD', line1: '1 clean swap', col: th.green, t0: 4.8 },
    ];
    const tw = (fullW - 28) / 2, thCard = 278;
    for (let i = 0; i < 4; i++) {
      const tl = tiles[i];
      const col = i % 2, row = Math.floor(i / 2);
      const bx = xL + col * (tw + 28), by = 752 + row * (thCard + 28);
      const a = prog(t, tl.t0, tl.t0 + 0.40);
      const sc = lerp(0.90, 1.0, outBack(prog(t, tl.t0, tl.t0 + 0.50)));
      if (a <= 0.01) continue;
      c.save();
      c.globalAlpha = a;
      c.translate(bx + tw / 2, by + thCard / 2);
      c.scale(sc, sc);
      drawBento(c, -tw / 2, -thCard / 2, tw, thCard, th, { r: 28, stroke: tl.col, lw: 2.8 });
      drawMiniIcon(c, tl.icon, 0, -52, 46, tl.col);
      c.fillStyle = tl.col;
      c.font = "800 24px 'IBM Plex Mono', monospace";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(tl.tag, 0, 32);
      c.fillStyle = th.ink;
      c.font = "700 30px 'Archivo', sans-serif";
      c.fillText(tl.line1, 0, 82);
      c.restore();
    }
  }

  // ---------------------------------------------------------------- SCENE 5: 7-Day Chain Link + Modern Nightly Note
  function renderChainLinkNote(g, c, W, H, t, dur, th, cueBoost) {
    const d = Math.max(3.5, dur);
    const tAudit = (g.cue && g.cue('audit')) ? g.cue('audit').t : d * 0.55;
    drawHeader(c, W, th, '03', 'STEP THREE  ·  STAY ON TRACK', 'NEVER MISS TWICE', t);

    const xL = 96, fullW = W - 192;

    // Top Bento: Intuitive 7-Day Chain Links (D4 snaps red, D5 welds green!) (y = 330 .. 765)
    const topY = 330, topH = 425;
    drawBento(c, xL, topY, fullW, topH, th, { r: 28 });

    c.fillStyle = th.muted; c.font = "700 21px 'IBM Plex Mono', monospace";
    c.textAlign = 'left'; c.fillText('DON’T BREAK THE CHAIN', xL + 40, topY + 52);

    const cy = topY + 175;
    const span = (fullW - 140) / 6;
    for (let i = 0; i < 6; i++) {
      const x1 = xL + 70 + i * span + 36, x2 = xL + 70 + (i + 1) * span - 36;
      const isBroken = (i === 2 || i === 3);
      c.strokeStyle = isBroken ? th.red : th.blue;
      c.lineWidth = 5;
      if (isBroken) c.setLineDash([7, 7]);
      c.beginPath(); c.moveTo(x1, cy); c.lineTo(x2, cy); c.stroke();
      c.setLineDash([]);
    }
    for (let i = 0; i < 7; i++) {
      const cx = xL + 70 + i * span;
      const dt = 0.25 + i * 0.18;
      const a = prog(t, dt, dt + 0.28);
      const isMiss = (i === 3), isSave = (i === 4);
      c.save(); c.globalAlpha = Math.max(0.25, a);
      const col = isMiss ? th.red : (isSave ? th.green : th.blue);
      c.fillStyle = isSave ? th.green : (isMiss ? hexRgba(th.red, 0.15) : th.surface2);
      c.strokeStyle = col; c.lineWidth = isSave ? 4 : 3;
      c.beginPath(); c.arc(cx, cy, isSave ? 46 : 40, 0, Math.PI * 2); c.fill(); c.stroke();
      if (a > 0.2) {
        if (isMiss) drawCross(c, cx, cy, 28, th.red, 5);
        else drawCheck(c, cx, cy, 26, isSave ? th.greenFg : col, 5);
      }
      c.fillStyle = isSave ? th.green : (isMiss ? th.red : th.muted);
      c.font = "700 20px 'IBM Plex Mono', monospace";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(`D${i + 1}`, cx, cy + 72);
      c.restore();
    }

    // Two crisp explanation chips under chain
    const ruleA = prog(t, 1.3, 1.9);
    if (ruleA > 0.01) {
      const hw = (fullW - 104) / 2;
      c.save(); c.globalAlpha = ruleA;
      drawBento(c, xL + 40, topY + 305, hw, 82, th, { dashed: true, stroke: th.red, r: 18 });
      c.fillStyle = th.red; c.font = "800 23px 'IBM Plex Mono', monospace";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('1 MISS  =  OK', xL + 40 + hw / 2, topY + 346);

      drawBento(c, xL + 64 + hw, topY + 305, hw, 82, th, { solid: th.green, r: 18 });
      c.fillStyle = th.greenFg;
      c.fillText('DAY 5 ✓  =  SAVED!', xL + 64 + hw + hw / 2, topY + 346);
      c.restore();
    }

    // Bottom Sleek Modern Nightly Note Card (y = 795 .. 1350)
    const noteY = 795, noteH = 545;
    const noteA = prog(t, Math.max(1.8, tAudit - 0.55), Math.max(2.3, tAudit - 0.1));
    if (noteA > 0.01) {
      c.save(); c.globalAlpha = noteA;
      drawBento(c, xL, noteY, fullW, noteH, th, { r: 30, stroke: th.yellow, lw: 3 });

      // Modern app card top bar
      const dots = [th.red, th.yellow, th.green];
      for (let i = 0; i < 3; i++) {
        c.fillStyle = dots[i];
        c.beginPath(); c.arc(xL + 44 + i * 26, noteY + 46, 7, 0, Math.PI * 2); c.fill();
      }
      c.fillStyle = th.muted; c.font = "700 20px 'IBM Plex Mono', monospace";
      c.textAlign = 'right'; c.fillText('TONIGHT · 30 SEC', xL + fullW - 40, noteY + 46);

      c.fillStyle = th.yellow; c.font = "800 22px 'IBM Plex Mono', monospace";
      c.textAlign = 'left'; c.fillText('1-LINE NIGHTLY NOTE', xL + 44, noteY + 122);
      c.fillStyle = th.ink; c.font = "800 40px 'Archivo', sans-serif";
      c.fillText('How was I 1% better today?', xL + 44, noteY + 186);

      // Clean live typing box
      drawBento(c, xL + 44, noteY + 245, fullW - 88, 162, th, { fill: th.surface2, r: 20, lw: 1.8 });
      const line = 'Explained 1 topic out loud (+1%).';
      const tu = prog(t, Math.max(2.0, tAudit - 0.35), Math.max(3.8, d - 1.15), (u) => u);
      const shown = line.slice(0, Math.round(line.length * tu));
      const cur = Math.floor(t * 3.5) % 2 === 0 ? '|' : '';
      drawCheck(c, xL + 88, noteY + 326, 26, th.green, 5);
      c.fillStyle = th.ink; c.font = "700 29px 'IBM Plex Mono', monospace";
      c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillText(shown + cur, xL + 124, noteY + 326);

      c.fillStyle = th.muted; c.font = "700 22px 'IBM Plex Mono', monospace";
      c.fillText('1 LINE AT NIGHT  →  TRAINS YOUR BRAIN', xL + 44, noteY + 474);
      c.restore();
    }
  }

  // ---------------------------------------------------------------- SCENE 6: 20m -> 10h -> 121 HRS Bento + Loop Ring
  function renderBento121Loop(g, c, W, H, t, dur, th, cueBoost) {
    const d = Math.max(3.0, dur);
    drawHeader(c, W, th, null, 'THE REAL RESULT', 'ONE SMALL WIN TONIGHT', t);

    const xL = 96, fullW = W - 192;
    const cx = W / 2;

    // Top 2-Step Small Units Bento (20 MIN/DAY -> 10 HRS/MONTH)
    const halfW = (fullW - 24) / 2;
    const rowY = 328, rowH = 148;
    const a1 = prog(t, 0.05, 0.45);
    c.save(); c.globalAlpha = a1;
    drawBento(c, xL, rowY, halfW, rowH, th, { r: 24, stroke: th.blue, lw: 2.2 });
    c.fillStyle = th.blue; c.font = "800 44px 'Archivo', sans-serif";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('20 MIN', xL + halfW / 2, rowY + 56);
    c.fillStyle = th.muted; c.font = "700 20px 'IBM Plex Mono', monospace";
    c.fillText('EVERY DAY', xL + halfW / 2, rowY + 106);

    drawBento(c, xL + halfW + 24, rowY, halfW, rowH, th, { r: 24, stroke: th.green, lw: 2.2 });
    c.fillStyle = th.green; c.font = "800 44px 'Archivo', sans-serif";
    c.fillText('10 HRS', xL + halfW + 24 + halfW / 2, rowY + 56);
    c.fillStyle = th.muted; c.font = "700 20px 'IBM Plex Mono', monospace";
    c.fillText('EVERY MONTH', xL + halfW + 24 + halfW / 2, rowY + 106);
    c.restore();

    // Giant Climax Hero Bento: 121 HOURS / YEAR + 12-Month Visual Block Grid! (y = 505 .. 915)
    const pop = prog(t, 0.45, 1.05, outBack);
    const hrs = Math.round(lerp(1, 121, prog(t, 0.48, 1.65, outQuart)));
    c.save();
    c.globalAlpha = prog(t, 0.35, 0.70);
    c.translate(cx, 705);
    const sc = lerp(0.88, 1.0 + cueBoost * 0.03, clamp(pop, 0, 1.05));
    c.scale(sc, sc);
    drawBento(c, -fullW / 2, -200, fullW, 400, th, { solid: th.yellow, r: 30 });

    c.fillStyle = th.yellowFg;
    c.font = "800 138px 'Archivo', sans-serif";
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText(`${hrs} HRS`, 0, -56);

    c.font = "800 26px 'IBM Plex Mono', monospace";
    c.fillText('OF REAL SKILL EVERY YEAR', 0, 38);

    // 12 crisp month pills lighting up across the bottom of the climax Bento!
    const mGap = 10, mw = (fullW - 88 - mGap * 11) / 12;
    const mProg = prog(t, 0.65, 2.35, outCubic);
    for (let i = 0; i < 12; i++) {
      const mx = -fullW / 2 + 44 + i * (mw + mGap);
      const lit = mProg * 12 > i + 0.1;
      c.fillStyle = lit ? th.yellowFg : hexRgba(th.yellowFg, 0.22);
      c.beginPath(); c.roundRect(mx, 96, mw, 52, 10); c.fill();
    }
    c.restore();

    // Bottom Kinetic Loop Ring: +1% TONIGHT (y = 955 .. 1355)
    const loopY = 1140, R = 136;
    const rA = prog(t, d * 0.40, d * 0.58);
    const rU = prog(t, d * 0.44, d - 0.12, inOutCubic);
    if (rA > 0.01) {
      c.save(); c.globalAlpha = rA;
      c.strokeStyle = th.line; c.lineWidth = 12;
      c.beginPath(); c.arc(cx, loopY, R, 0, Math.PI * 2); c.stroke();

      c.strokeStyle = th.blue; c.lineWidth = 12; c.lineCap = 'round';
      c.beginPath(); c.arc(cx, loopY, R, -Math.PI / 2, -Math.PI / 2 + rU * Math.PI * 2); c.stroke();

      c.fillStyle = th.ink; c.font = "800 68px 'Archivo', sans-serif";
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('+1%', cx, loopY - 10);
      c.fillStyle = th.muted; c.font = "700 20px 'IBM Plex Mono', monospace";
      c.fillText('TONIGHT', cx, loopY + 46);

      c.fillStyle = th.ink2; c.font = "800 24px 'IBM Plex Mono', monospace";
      c.fillText('SAVE THIS · START TODAY', cx, loopY + R + 48);
      c.restore();
    }
  }

  MX.template('gt_modern_intuitive', {
    fluid: true,
    render(g, t, dur, p) {
      const c = g.ctx, W = c.canvas.width, H = c.canvas.height;
      const th = resolveTheme(p);
      const cueBoost = (g.cues || []).reduce((mx, q) => Math.max(mx, g.cueFlash(q.id, t, 0.35)), 0);

      drawBackdrop(c, W, H, th);

      const mode = p.mode || 'scale_orb_hook';
      if (mode === 'ice_thermometer') {
        renderIceThermometer(g, c, W, H, t, dur, th, cueBoost);
      } else if (mode === 'clock_habit_link') {
        renderClockHabitLink(g, c, W, H, t, dur, th, cueBoost);
      } else if (mode === 'recall_bento_grid') {
        renderRecallBento(g, c, W, H, t, dur, th, cueBoost);
      } else if (mode === 'chain_link_note') {
        renderChainLinkNote(g, c, W, H, t, dur, th, cueBoost);
      } else if (mode === 'bento_121_loop') {
        renderBento121Loop(g, c, W, H, t, dur, th, cueBoost);
      } else {
        renderScaleOrbHook(g, c, W, H, t, dur, th, cueBoost);
      }
    },
  });
})();
