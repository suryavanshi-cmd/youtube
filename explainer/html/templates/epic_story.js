/* epic_story — full-bleed cinematic 2D illustration for story scenes (theme.style "epic", 16:9).
 * Original stylized vector art (no photos, no 3D, no film/cartoon character copied): layered parallax,
 * camera push-ins / pans / shake, god rays, embers, speed lines, vignette + film grain, dip-to-black/white cuts.
 * params: { shot: "hook"|"shore"|"sage"|"grow"|"takeoff"|"ocean"|"mainaka"|"serpent"|"city"|"landing",
 *           title?: "...", title_at?: [from, to] (sec), sub?: "...", in?: "cut"|"black"|"white", out?: "black"|"white"|"cut",
 *           cam?: { z0, z1, x0, x1, y0, y1 } (zoom, pan px), shake?: px }
 * Everything is a pure function of t (seeded hashes only). */
(function () {
  'use strict';
  const TAU = Math.PI * 2;
  const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lp = (a, b, k) => a + (b - a) * k;
  const sm = (k) => { k = cl(k); return k * k * (3 - 2 * k); };
  const seg = (t, a, b) => sm((t - a) / Math.max(1e-6, b - a)); // eased 0..1 over [a,b]
  const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const noise = (x) => { const i = Math.floor(x), f = x - i; return lp(hash(i), hash(i + 1), sm(f)); };
  const fbm = (x, s) => noise(x + s) * 0.55 + noise(x * 2.1 + s * 3.3) * 0.3 + noise(x * 4.3 + s * 7.1) * 0.15;
  const rgba = (h, a = 1) => { const n = parseInt(h.slice(1), 16); return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`; };
  const mixc = (h1, h2, k) => { const a = parseInt(h1.slice(1), 16), b = parseInt(h2.slice(1), 16); const f = (s) => Math.round(lp((a >> s) & 255, (b >> s) & 255, k)); return '#' + ((1 << 24) + (f(16) << 16) + (f(8) << 8) + f(0)).toString(16).slice(1); };
  const W = 1920, H = 1080;

  // ------------------------------------------------------------------ scenery primitives
  function vgrad(c, y0, y1, stops, x0 = -300, x1 = W + 300) {
    const g = c.createLinearGradient(0, y0, 0, y1);
    stops.forEach(([o, col]) => g.addColorStop(o, col));
    c.fillStyle = g; c.fillRect(x0, y0, x1 - x0, y1 - y0);
  }
  function glowDisc(c, x, y, r, core, halo, haloR) {
    const g = c.createRadialGradient(x, y, r * 0.2, x, y, haloR);
    g.addColorStop(0, rgba(halo, 0.85)); g.addColorStop(0.35, rgba(halo, 0.28)); g.addColorStop(1, rgba(halo, 0));
    c.fillStyle = g; c.fillRect(x - haloR, y - haloR, haloR * 2, haloR * 2);
    const d = c.createRadialGradient(x - r * 0.25, y - r * 0.25, r * 0.1, x, y, r);
    d.addColorStop(0, '#fff'); d.addColorStop(0.35, core); d.addColorStop(1, mixc(core, halo, 0.5));
    c.fillStyle = d; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
  }
  function ridge(c, base, amp, freq, seed, color, off, haze, bottom = H + 300) {
    c.beginPath(); c.moveTo(-300, bottom);
    for (let x = -300; x <= W + 300; x += 12) c.lineTo(x, base - fbm((x + off) * freq, seed) * amp);
    c.lineTo(W + 300, bottom); c.closePath();
    if (haze) { const g = c.createLinearGradient(0, base - amp, 0, base + 160); g.addColorStop(0, color); g.addColorStop(1, haze); c.fillStyle = g; } else c.fillStyle = color;
    c.fill();
  }
  function clouds(c, y, t, speed, col, seed, n, scale, alpha) {
    c.save(); c.fillStyle = rgba(col, alpha);
    for (let i = 0; i < n; i++) {
      const w = (240 + hash(i + seed) * 420) * scale, x = ((hash(i * 3 + seed) * (W + 900) + t * speed) % (W + 900)) - 450, yy = y + (hash(i * 7 + seed) - 0.5) * 150 * scale;
      for (let j = 0; j < 5; j++) { c.beginPath(); c.ellipse(x + (j - 2) * w * 0.2, yy + Math.sin(j * 1.7 + i) * 8 * scale, w * 0.3, w * 0.075 * (1 + hash(i + j) * 0.8), 0, 0, TAU); c.fill(); }
    }
    c.restore();
  }
  function sea(c, y0, t, top, bot, glintX, glintCol, speed = 1, amp = 1) {
    vgrad(c, y0, H + 300, [[0, top], [1, bot]]);
    c.save(); c.lineCap = 'round';
    const rows = 34;
    for (let r = 0; r < rows; r++) {
      const u = r / rows, y = y0 + 4 + Math.pow(u, 1.9) * (H + 220 - y0), sc = 0.35 + u * 2.4;
      c.lineWidth = 1 + u * 3.2; c.strokeStyle = rgba(glintCol, 0.05 + u * 0.12);
      c.beginPath();
      for (let x = -80; x <= W + 80; x += 28) { const yy = y + Math.sin(x * 0.011 / sc + t * speed * (0.9 + u) + r * 2.1) * (2 + u * 14) * amp + Math.sin(x * 0.027 + t * 1.3 * speed + r) * 1.6 * u * amp; x === -80 ? c.moveTo(x, yy) : c.lineTo(x, yy); }
      c.stroke();
      // sun glints
      c.strokeStyle = rgba(glintCol, 0.20 + u * 0.5);
      for (let j = 0; j < 7; j++) {
        const gx = glintX + (hash(r * 13 + j) - 0.5) * (120 + u * 520) + Math.sin(t * speed * 1.4 + r + j) * 14 * u, gl = (14 + hash(r + j * 5) * 46) * (0.4 + u * 1.6);
        if (hash(r * 3 + j + Math.floor(t * 3 * speed)) < 0.72) { c.lineWidth = 2 + u * 4; c.beginPath(); c.moveTo(gx - gl / 2, y + 2); c.lineTo(gx + gl / 2, y + 2); c.stroke(); }
      }
    }
    c.restore();
  }
  function stars(c, t, n, seed, maxY) {
    c.save();
    for (let i = 0; i < n; i++) { const x = hash(i * 2 + seed) * (W + 400) - 200, y = hash(i * 5 + seed) * maxY, tw = 0.45 + 0.55 * Math.sin(t * (1 + hash(i) * 2.5) + i * 3); c.fillStyle = `rgba(255,244,214,${(0.25 + hash(i + 9) * 0.7) * tw})`; c.beginPath(); c.arc(x, y, 0.8 + hash(i + 3) * 1.8, 0, TAU); c.fill(); }
    c.restore();
  }
  function embers(c, t, n, seed, col, speed, spread, x0 = 0, x1 = W, y0 = H, size = 4) {
    c.save(); c.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) {
      const life = ((t * speed * (0.5 + hash(i + seed) * 0.8) + hash(i * 3 + seed) * 10) % 10) / 10;
      const x = lp(x0, x1, hash(i * 7 + seed)) + Math.sin(life * 9 + i) * spread * 0.2, y = y0 - life * (y0 + 100) * (0.5 + hash(i * 5) * 0.7);
      const a = Math.sin(life * Math.PI) * (0.35 + hash(i + 1) * 0.65), r = size * (0.5 + hash(i + 2) * 1.4);
      const g = c.createRadialGradient(x, y, 0, x, y, r * 4); g.addColorStop(0, rgba(col, a)); g.addColorStop(1, rgba(col, 0));
      c.fillStyle = g; c.fillRect(x - r * 4, y - r * 4, r * 8, r * 8);
    }
    c.restore();
  }
  function rays(c, x, y, t, n, len, col, alpha, spin = 0.05) {
    c.save(); c.globalCompositeOperation = 'lighter'; c.translate(x, y);
    for (let i = 0; i < n; i++) {
      const a = (i / n) * TAU + t * spin, w = 0.035 + hash(i) * 0.05, L = len * (0.6 + hash(i + 4) * 0.5);
      const g = c.createLinearGradient(0, 0, Math.cos(a) * L, Math.sin(a) * L); g.addColorStop(0, rgba(col, alpha)); g.addColorStop(1, rgba(col, 0));
      c.fillStyle = g; c.beginPath(); c.moveTo(0, 0); c.lineTo(Math.cos(a - w) * L, Math.sin(a - w) * L); c.lineTo(Math.cos(a + w) * L, Math.sin(a + w) * L); c.closePath(); c.fill();
    }
    c.restore();
  }
  function speedLines(c, t, n, seed, ang, col, alpha, inner = 0.3, cx = W / 2, cy = H / 2) {
    c.save(); c.globalCompositeOperation = 'lighter'; c.lineCap = 'round';
    for (let i = 0; i < n; i++) {
      const a = hash(i + seed) * TAU, ph = ((t * (1.6 + hash(i * 3) * 1.8) + hash(i * 5 + seed)) % 1);
      const r0 = lp(H * inner, H * 1.3, ph), r1 = r0 + 90 + hash(i * 9) * 260 * ph;
      c.strokeStyle = rgba(col, alpha * Math.sin(ph * Math.PI)); c.lineWidth = 1.5 + hash(i * 11) * 4 * ph;
      c.beginPath(); c.moveTo(cx + Math.cos(a) * r0 * 1.7, cy + Math.sin(a) * r0); c.lineTo(cx + Math.cos(a) * r1 * 1.7, cy + Math.sin(a) * r1); c.stroke();
    }
    c.restore();
  }
  function hLines(c, t, n, seed, col, alpha, y0, y1, speed = 2400) { // horizontal wind streaks (flight)
    c.save(); c.globalCompositeOperation = 'lighter'; c.lineCap = 'round';
    for (let i = 0; i < n; i++) {
      const y = lp(y0, y1, hash(i + seed)), len = 160 + hash(i * 3 + seed) * 520, x = W + 400 - (((t * speed * (0.5 + hash(i * 7 + seed)) + hash(i * 5 + seed) * 4000)) % (W + 1000));
      const g = c.createLinearGradient(x, 0, x + len, 0); g.addColorStop(0, rgba(col, 0)); g.addColorStop(1, rgba(col, alpha * (0.4 + hash(i) * 0.6)));
      c.strokeStyle = g; c.lineWidth = 1.5 + hash(i * 9) * 3; c.beginPath(); c.moveTo(x, y); c.lineTo(x + len, y); c.stroke();
    }
    c.restore();
  }
  function ring(c, x, y, k, maxR, col, lw = 10) {
    if (k <= 0 || k >= 1) return;
    c.save(); c.globalCompositeOperation = 'lighter'; c.lineWidth = lw * (1 - k) + 1; c.strokeStyle = rgba(col, 0.9 * (1 - k));
    c.beginPath(); c.ellipse(x, y, maxR * k * 1.25, maxR * k * 0.72, 0, 0, TAU); c.stroke(); c.restore();
  }
  function birds(c, t, n, seed, y0, spread, col, sc = 1, speed = 90) {
    c.save(); c.strokeStyle = col; c.lineWidth = 2.5 * sc; c.lineCap = 'round';
    for (let i = 0; i < n; i++) {
      const x = ((hash(i + seed) * (W + 600) + t * speed * (0.7 + hash(i * 3) * 0.6)) % (W + 600)) - 300, y = y0 + (hash(i * 5 + seed) - 0.5) * spread + Math.sin(t * 1.5 + i) * 10;
      const fl = Math.sin(t * 7 + i * 2) * 8 * sc, s = (14 + hash(i * 9) * 14) * sc;
      c.beginPath(); c.moveTo(x - s, y + fl); c.quadraticCurveTo(x - s * 0.4, y - 8 * sc, x, y); c.quadraticCurveTo(x + s * 0.4, y - 8 * sc, x + s, y + fl); c.stroke();
    }
    c.restore();
  }

  // ------------------------------------------------------------------ the hero: an original stylised Hanuman
  const FUR = '#E3802B', FUR_D = '#9C4418', FUR_L = '#F8B466', FACE = '#F3C08F', GOLD = '#F6C445', GOLD_D = '#B7861F', RED = '#C8202F', RED_D = '#7C1019';
  const POSES = {
    fly: { hip: [-108, 6], chest: [8, -18], neck: [100, -42], head: [155, -62], hr: -6, sF: [76, -38], eF: [165, -32], hF: [262, -58], sB: [62, -4], eB: [108, 44], hB: [150, 66], kF: [-178, 40], fF: [-262, 20], kB: [-166, 60], fB: [-246, 92], mace: 1, mdir: -150, tail: [[-120, 0], [-250, -30], [-380, 14], [-500, -44]] },
    stand: { hip: [0, 0], chest: [4, -130], neck: [8, -215], head: [16, -262], hr: 0, sF: [30, -192], eF: [92, -138], hF: [110, -70], sB: [-14, -192], eB: [-62, -132], hB: [-34, -86], kF: [32, 100], fF: [44, 206], kB: [-30, 100], fB: [-44, 206], mace: 1, mdir: -92, tail: [[-14, -6], [-90, 30], [-170, -30], [-210, -130]] },
    power: { hip: [0, 0], chest: [0, -128], neck: [4, -214], head: [12, -264], hr: -10, sF: [26, -194], eF: [96, -214], hF: [88, -306], sB: [-18, -194], eB: [-86, -172], hB: [-96, -250], kF: [58, 90], fF: [86, 200], kB: [-52, 90], fB: [-90, 200], mace: 0, mdir: -92, tail: [[-14, -6], [-100, 10], [-190, -50], [-240, -150]] },
    crouch: { hip: [-60, 30], chest: [20, -40], neck: [84, -80], head: [124, -108], hr: 8, sF: [60, -60], eF: [110, 10], hF: [150, 98], sB: [40, -48], eB: [90, 30], hB: [110, 100], kF: [20, 70], fF: [-6, 140], kB: [-12, 78], fB: [-40, 140], mace: 0, mdir: -120, tail: [[-75, 24], [-170, 60], [-270, 20], [-340, -60]] },
    kneel: { hip: [-30, 40], chest: [0, -80], neck: [10, -160], head: [22, -208], hr: 6, sF: [24, -140], eF: [70, -80], hF: [50, -20], sB: [-20, -140], eB: [-50, -80], hB: [-10, -20], kF: [50, 60], fF: [10, 150], kB: [-40, 80], fB: [-92, 140], mace: 0, mdir: -92, tail: [[-40, 36], [-120, 70], [-200, 40], [-250, -30]] },
  };
  function blendPose(a, b, k) {
    if (!b || k <= 0) return a; if (k >= 1) return b;
    const o = {};
    for (const key in a) {
      const va = a[key], vb = b[key];
      if (typeof va === 'number') o[key] = lp(va, vb, k);
      else if (Array.isArray(va[0])) o[key] = va.map((p, i) => [lp(p[0], vb[i][0], k), lp(p[1], vb[i][1], k)]);
      else o[key] = [lp(va[0], vb[0], k), lp(va[1], vb[1], k)];
    }
    return o;
  }
  function limb(c, pts, w0, w1, col, rim) {
    const n = pts.length - 1;
    for (let i = 0; i < n; i++) {
      const wa = lp(w0, w1, i / n), wb = lp(w0, w1, (i + 1) / n);
      c.lineCap = 'round'; c.strokeStyle = col; c.lineWidth = (wa + wb) / 2;
      c.beginPath(); c.moveTo(pts[i][0], pts[i][1]); c.lineTo(pts[i + 1][0], pts[i + 1][1]); c.stroke();
    }
    if (rim) { c.strokeStyle = rim; c.lineWidth = Math.max(3, w1 * 0.22); c.beginPath(); c.moveTo(pts[0][0] + 0, pts[0][1] - w0 * 0.3); for (let i = 1; i <= n; i++) c.lineTo(pts[i][0], pts[i][1] - lp(w0, w1, i / n) * 0.3); c.stroke(); }
  }
  function band(c, a, b, u, w) { const x = lp(a[0], b[0], u), y = lp(a[1], b[1], u), dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, nx = -dy / d, ny = dx / d; c.strokeStyle = GOLD; c.lineWidth = 11; c.lineCap = 'butt'; c.beginPath(); c.moveTo(x - nx * w / 2, y - ny * w / 2); c.lineTo(x + nx * w / 2, y + ny * w / 2); c.stroke(); c.lineCap = 'round'; }
  function mace(c, hx, hy, ang, L) {
    const a = ang * Math.PI / 180, ex = hx + Math.cos(a) * L, ey = hy + Math.sin(a) * L;
    c.lineCap = 'round'; c.strokeStyle = '#5a3a1a'; c.lineWidth = 15; c.beginPath(); c.moveTo(hx - Math.cos(a) * 40, hy - Math.sin(a) * 40); c.lineTo(ex, ey); c.stroke();
    c.strokeStyle = GOLD_D; c.lineWidth = 17; c.beginPath(); c.moveTo(hx - Math.cos(a) * 50, hy - Math.sin(a) * 50); c.lineTo(hx - Math.cos(a) * 30, hy - Math.sin(a) * 30); c.stroke();
    c.save(); c.translate(ex, ey);
    for (let i = 0; i < 10; i++) { const aa = (i / 10) * TAU; c.fillStyle = GOLD_D; c.beginPath(); c.moveTo(Math.cos(aa - 0.16) * 44, Math.sin(aa - 0.16) * 44); c.lineTo(Math.cos(aa) * 66, Math.sin(aa) * 66); c.lineTo(Math.cos(aa + 0.16) * 44, Math.sin(aa + 0.16) * 44); c.fill(); }
    const g = c.createRadialGradient(-12, -14, 6, 0, 0, 50); g.addColorStop(0, '#FFE9A0'); g.addColorStop(0.6, GOLD); g.addColorStop(1, GOLD_D);
    c.fillStyle = g; c.beginPath(); c.arc(0, 0, 48, 0, TAU); c.fill(); c.restore();
  }
  function head(c, hx, hy, rot, r, mood, t, blink) {
    c.save(); c.translate(hx, hy); c.rotate(rot * Math.PI / 180);
    // halo
    c.strokeStyle = rgba(GOLD, 0.55); c.lineWidth = 5; c.beginPath(); c.arc(-r * 0.15, -r * 0.05, r * 1.55, 0, TAU); c.stroke();
    // ear
    c.fillStyle = FUR_D; c.beginPath(); c.arc(-r * 0.78, -r * 0.1, r * 0.38, 0, TAU); c.fill();
    c.fillStyle = '#E58A78'; c.beginPath(); c.arc(-r * 0.76, -r * 0.1, r * 0.2, 0, TAU); c.fill();
    // skull
    const sg = c.createRadialGradient(-r * 0.3, -r * 0.4, r * 0.1, 0, 0, r * 1.05); sg.addColorStop(0, FUR_L); sg.addColorStop(0.55, FUR); sg.addColorStop(1, FUR_D);
    c.fillStyle = sg; c.beginPath(); c.arc(0, 0, r, 0, TAU); c.fill();
    // fur tufts
    c.fillStyle = FUR; for (let i = 0; i < 4; i++) { const a = -2.7 + i * 0.28; c.beginPath(); c.moveTo(Math.cos(a) * r * 0.92, Math.sin(a) * r * 0.92); c.lineTo(Math.cos(a - 0.06) * r * 1.2, Math.sin(a - 0.06) * r * 1.2); c.lineTo(Math.cos(a + 0.13) * r * 0.96, Math.sin(a + 0.13) * r * 0.96); c.fill(); }
    // face mask + muzzle
    c.fillStyle = FACE; c.beginPath(); c.ellipse(r * 0.38, r * 0.16, r * 0.62, r * 0.6, 0.1, 0, TAU); c.fill();
    c.beginPath(); c.ellipse(r * 0.72, r * 0.38, r * 0.38, r * 0.3, 0.1, 0, TAU); c.fill();
    c.fillStyle = '#3a1d12'; c.beginPath(); c.ellipse(r * 1.02, r * 0.25, r * 0.1, r * 0.075, 0, 0, TAU); c.fill();
    // mouth
    c.strokeStyle = '#4a2416'; c.lineWidth = Math.max(2.5, r * 0.05); c.lineCap = 'round'; c.beginPath();
    c.moveTo(r * 0.98, r * 0.52); c.quadraticCurveTo(r * 0.7, r * (0.5 + 0.1 * mood), r * 0.4, r * (0.46 - 0.04 * mood)); c.stroke();
    // eye
    const ey = -r * 0.1, ex = r * 0.42, bl = blink ? 0.12 : 1;
    c.fillStyle = '#fff8e8'; c.beginPath(); c.ellipse(ex, ey, r * 0.2, r * 0.13 * bl, -0.12, 0, TAU); c.fill();
    c.fillStyle = '#2a140c'; c.beginPath(); c.ellipse(ex + r * 0.06, ey, r * 0.09, r * 0.11 * bl, 0, 0, TAU); c.fill();
    c.fillStyle = '#fff'; c.beginPath(); c.arc(ex + r * 0.09, ey - r * 0.04, r * 0.03, 0, TAU); c.fill();
    c.strokeStyle = '#3a1608'; c.lineWidth = r * 0.1; c.beginPath(); c.moveTo(ex - r * 0.26, ey - r * 0.2 - r * 0.04 * mood); c.lineTo(ex + r * 0.22, ey - r * 0.2 + r * 0.06 * (mood > 0 ? 1 : 0.2)); c.stroke();
    // crown
    c.fillStyle = GOLD; c.strokeStyle = GOLD_D; c.lineWidth = 3;
    c.beginPath(); c.moveTo(-r * 0.62, -r * 0.55); c.lineTo(-r * 0.45, -r * 1.05); c.lineTo(-r * 0.2, -r * 0.7); c.lineTo(r * 0.02, -r * 1.22); c.lineTo(r * 0.24, -r * 0.7); c.lineTo(r * 0.5, -r * 1.02); c.lineTo(r * 0.62, -r * 0.5); c.quadraticCurveTo(0, -r * 0.7, -r * 0.62, -r * 0.55); c.closePath(); c.fill(); c.stroke();
    c.fillStyle = RED; c.beginPath(); c.arc(r * 0.02, -r * 0.66, r * 0.09, 0, TAU); c.fill();
    c.restore();
  }
  function hanuman(c, o) {
    const t = o.t || 0, s = o.s || 1;
    const A = POSES[o.pose || 'stand'], B = o.to ? POSES[o.to] : null;
    const P = blendPose(A, B, o.k || 0);
    c.save(); c.translate(o.x, o.y); c.scale((o.flip ? -1 : 1) * s, s); if (o.rot) c.rotate(o.rot * Math.PI / 180);
    const glow = o.glow || 0;
    if (glow > 0) { const g = c.createRadialGradient(P.chest[0], P.chest[1], 20, P.chest[0], P.chest[1], 520); g.addColorStop(0, rgba('#FFD36A', 0.55 * glow)); g.addColorStop(0.4, rgba('#FF9B30', 0.22 * glow)); g.addColorStop(1, rgba('#FF7A1A', 0)); c.fillStyle = g; c.fillRect(-700, -700, 1400, 1400); }
    const fl = Math.sin(t * 9) * 0.5;
    // tail
    const tl = P.tail.map((p, i) => [p[0], p[1] + Math.sin(t * 5 - i * 1.3) * (6 + i * 7) * (o.wave ?? 1)]);
    c.strokeStyle = FUR_D; c.lineCap = 'round'; c.lineJoin = 'round';
    c.lineWidth = 30; c.beginPath(); c.moveTo(tl[0][0], tl[0][1]); c.bezierCurveTo(tl[1][0], tl[1][1], tl[2][0], tl[2][1], tl[3][0], tl[3][1]); c.stroke();
    c.strokeStyle = FUR; c.lineWidth = 22; c.stroke();
    c.fillStyle = FUR_D; c.beginPath(); c.arc(tl[3][0], tl[3][1], 17, 0, TAU); c.fill();
    // sash flutter
    const hp = P.hip;
    c.fillStyle = RED_D; c.beginPath(); c.moveTo(hp[0] - 20, hp[1] - 10); c.quadraticCurveTo(hp[0] - 90, hp[1] + 30 + fl * 14, hp[0] - 150, hp[1] + 10 + fl * 30); c.lineTo(hp[0] - 140, hp[1] + 52 + fl * 26); c.quadraticCurveTo(hp[0] - 80, hp[1] + 60, hp[0] - 10, hp[1] + 30); c.closePath(); c.fill();
    // back limbs (darker)
    limb(c, [P.sB, P.eB, P.hB], 42, 34, FUR_D); limb(c, [P.hip, P.kB, P.fB], 56, 36, FUR_D);
    c.fillStyle = FUR_D; c.beginPath(); c.arc(P.hB[0], P.hB[1], 26, 0, TAU); c.fill(); c.beginPath(); c.ellipse(P.fB[0] + 14, P.fB[1] + 2, 36, 17, 0, 0, TAU); c.fill();
    const standing = ((o.k || 0) < 0.5 ? o.pose : o.to) === 'stand';
    if (P.mace && !standing) mace(c, P.hB[0], P.hB[1], -150, 215);
    // torso
    limb(c, [P.hip, P.chest], 110, 140, FUR, rgba('#FFE0A8', 0.5));
    c.fillStyle = rgba(FACE, 0.85); c.beginPath(); c.ellipse(lp(P.hip[0], P.chest[0], 0.55) + 14, lp(P.hip[1], P.chest[1], 0.55) + 10, 46, 62, Math.atan2(P.chest[1] - P.hip[1], P.chest[0] - P.hip[0]) + Math.PI / 2, 0, TAU); c.fill();
    // loincloth + belt
    c.fillStyle = RED; c.beginPath(); c.ellipse(P.hip[0], P.hip[1] + 8, 66, 54, 0, 0, TAU); c.fill();
    c.strokeStyle = GOLD; c.lineWidth = 12; c.beginPath(); c.arc(P.hip[0], P.hip[1] - 22, 64, 0.3, Math.PI - 0.3); c.stroke();
    // neck + head
    limb(c, [P.chest, P.neck], 80, 64, FUR);
    head(c, P.head[0], P.head[1], P.hr, 54, o.mood ?? 1, t, o.blink);
    // front leg, front arm
    limb(c, [P.hip, P.kF, P.fF], 60, 38, FUR, rgba('#FFE0A8', 0.4));
    c.fillStyle = FUR; c.beginPath(); c.ellipse(P.fF[0] + 16, P.fF[1] + 2, 38, 18, 0, 0, TAU); c.fill();
    band(c, P.kF, P.fF, 0.6, 40);
    limb(c, [P.sF, P.eF, P.hF], 48, 36, FUR, rgba('#FFE0A8', 0.45));
    const mid = [lp(P.sF[0], P.eF[0], 0.45), lp(P.sF[1], P.eF[1], 0.45)];
    band(c, P.sF, P.eF, 0.5, 46);
    c.fillStyle = FUR; c.beginPath(); c.arc(P.hF[0], P.hF[1], 30, 0, TAU); c.fill();
    c.fillStyle = FUR_D; for (let i = -1; i <= 1; i++) { c.beginPath(); c.arc(P.hF[0] + 16, P.hF[1] + i * 13, 7, 0, TAU); c.fill(); }
    if (P.mace && standing) mace(c, P.hF[0], P.hF[1], P.mdir, 230);
    c.restore();
  }

  // ------------------------------------------------------------------ small silhouette vanara (sitting)
  function vanara(c, x, y, s, col, rim, look) {
    c.save(); c.translate(x, y); c.scale(s, s);
    const body = () => {
      c.beginPath(); c.ellipse(0, -50, 34, 52, 0.15, 0, TAU); c.fill();
      c.beginPath(); c.arc(14, -118, 24, 0, TAU); c.fill(); c.beginPath(); c.arc(-4, -122, 10, 0, TAU); c.fill();
      c.lineCap = 'round'; c.lineWidth = 15; c.strokeStyle = c.fillStyle; c.beginPath(); c.moveTo(14, -92); c.quadraticCurveTo(48, -70 + look * 6, 40, -22); c.stroke();
      c.beginPath(); c.moveTo(-6, -4); c.quadraticCurveTo(52, 6, 54, -20); c.stroke();
      c.lineWidth = 11; c.beginPath(); c.moveTo(-26, -16); c.quadraticCurveTo(-86, 10, -90, -62); c.quadraticCurveTo(-92, -100, -64, -96); c.stroke();
    };
    c.fillStyle = rim; c.save(); c.translate(-2, -3); body(); c.restore();
    c.fillStyle = col; body(); c.restore();
  }

  // ------------------------------------------------------------------ shots
  const SHOTS = {
    hook(c, X) {
      const { t, dur, L } = X, k = t / dur;
      L(0, () => { vgrad(c, -300, 640, [[0, '#12062a'], [0.5, '#6a1a4c'], [1, '#ff8d2e']]); stars(c, t, 60, 3, 300); });
      L(0.12, () => { glowDisc(c, 1180, 600, 250, '#FFE7A0', '#FF8A2A', 900); rays(c, 1180, 600, t, 22, 1700, '#FFC060', 0.10, 0.03); });
      L(0.3, () => { clouds(c, 420, t, 14, '#3a0f3d', 11, 6, 1.3, 0.55); });
      L(0.5, () => { sea(c, 640, t, '#ffa24a', '#1a0a2a', 1180, '#FFE2A0', 1.3, 1.3); });
      const hx = lp(380, 1380, seg(t, 0.2, dur)), hy = lp(520, 400, seg(t, 0, dur)) + Math.sin(t * 2.2) * 14;
      L(0.85, () => { embers(c, t, 40, 5, '#FFC15A', 2.4, 400); hanuman(c, { x: hx, y: hy, s: 1.0 + 0.1 * k, pose: 'fly', t, glow: 1, rot: -4 }); ring(c, hx + 80, hy, seg(t, 0.35, 1.5) , 900, '#FFD27A', 14); });
      L(1, () => speedLines(c, t, 40, 8, 0, '#FFE2A0', 0.5, 0.45));
    },
    shore(c, X) {
      const { t, dur, L } = X;
      L(0, () => { vgrad(c, -300, 600, [[0, '#0d1b3a'], [0.55, '#2a4a78'], [0.85, '#d98a5a'], [1, '#ffcf8a']]); stars(c, t, 50, 7, 260); });
      L(0.15, () => { clouds(c, 330, t, 8, '#f0a470', 4, 5, 1.1, 0.33); });
      L(0.3, () => { glowDisc(c, 1560, 600, 16, '#fff3c0', '#ffbe55', 140); });
      L(0.4, () => { sea(c, 600, t, '#27456e', '#08162a', 1560, '#ffcf80', 0.8, 0.9); });
      L(0.55, () => { birds(c, t, 8, 5, 300, 160, '#08122a', 1.1, 60); });
      L(1, () => {
        ridge(c, 1000, 190, 0.004, 2, '#050912', 0, null);
        const rim = '#d9885a'; const sp = [[160, 836, 1.25, 0], [330, 850, 1.0, 1], [480, 868, 0.9, 1], [640, 886, 0.8, 0], [750, 900, 0.7, 1]];
        sp.forEach(([x, y, s, lk], i) => vanara(c, x + Math.sin(t * 0.8 + i) * 2, y, s, '#050912', rim, lk));
        // Hanuman sitting apart, small and thoughtful
        hanuman(c, { x: 1010, y: 850, s: 0.62, pose: 'kneel', t, glow: 0.35, wave: 0.3, blink: Math.sin(t * 2.1) > 0.96 });
      });
    },
    sage(c, X) {
      const { t, dur, L } = X, k = t / dur, aw = seg(t, 1.2, dur * 0.8);
      L(0, () => { vgrad(c, -300, H + 300, [[0, '#07041a'], [0.6, '#1d1048'], [1, '#4a1d5a']]); stars(c, t, 90, 2, 700); });
      L(0.15, () => { const cx = 960, cy = 520; rays(c, cx, cy, t, 26, 1600, '#FFC85A', 0.07 + 0.12 * aw, 0.04);
        c.save(); c.translate(cx, cy); c.globalCompositeOperation = 'lighter';
        for (let i = 0; i < 4; i++) { const r = 250 + i * 95 + Math.sin(t * 0.7 + i) * 6; c.strokeStyle = rgba('#FFC85A', (0.12 + 0.2 * aw) * (1 - i * 0.18)); c.lineWidth = 3 + (i % 2) * 3; c.setLineDash([i % 2 ? 6 : 36, i % 2 ? 22 : 18]); c.lineDashOffset = -t * 30 * (i % 2 ? -1 : 1); c.beginPath(); c.arc(0, 0, r, 0, TAU); c.stroke(); }
        c.restore(); });
      L(0.55, () => embers(c, t, 70, 3, '#FFD36A', 1.4, 500, 300, 1620, 1100, 5));
      L(0.85, () => {
        hanuman(c, { x: 930, y: 640, s: 1.28 + 0.03 * Math.sin(t), pose: 'stand', to: 'power', k: seg(t, dur * 0.5, dur * 0.85), t, glow: 0.4 + 0.9 * aw, wave: 0.5, mood: 1, blink: Math.sin(t * 1.7) > 0.97 });
        ring(c, 930, 520, seg(t, dur * 0.55, dur * 0.95), 1000, '#FFD36A', 16);
      });
    },
    grow(c, X) {
      const { t, dur, L } = X, k = t / dur, g = seg(t, 0.8, dur * 0.85);
      L(0, () => { vgrad(c, -300, 760, [[0, '#1b0a2e'], [0.5, '#8a2a3e'], [1, '#ff9a4a']]); });
      L(0.1, () => { glowDisc(c, 1500, 330, 90, '#FFE9B0', '#FF9A4A', 520); clouds(c, 300, t, 10, '#4a1630', 6, 5, 1.2, 0.5); });
      L(0.35, () => { ridge(c, 800, 330, 0.0028, 4, '#3a1230', 0, '#1a0a1e'); });
      L(0.7, () => {
        ridge(c, 1010, 520, 0.0022, 9, '#1c0c1c', 300, '#0a050c');
        // trembling boulders
        for (let i = 0; i < 16; i++) { const bx = 80 + hash(i) * 1760, by = 760 - g * (60 + hash(i + 3) * 340) + Math.sin(t * 14 + i) * 3 * g, br = 12 + hash(i + 9) * 26; c.fillStyle = '#2a1426'; c.beginPath(); c.ellipse(bx, by, br * 1.2, br, hash(i) * 3, 0, TAU); c.fill(); }
      });
      L(0.9, () => { hanuman(c, { x: 960, y: lp(990, 930, g), s: lp(0.5, 1.5, g), pose: 'stand', to: 'power', k: seg(t, 3, dur * 0.9), t, glow: 0.4 + 0.8 * g, wave: 0.7, mood: 1 });
        ring(c, 960, 800, ((t * 0.5) % 1) * g, 1300, '#FFC15A', 12); ring(c, 960, 800, ((t * 0.5 + 0.5) % 1) * g, 1300, '#FFC15A', 12);
        embers(c, t, 60, 4, '#FFB050', 2.2, 300, 0, W, H, 4); });
    },
    takeoff(c, X) {
      const { t, dur, L } = X, go = seg(t, dur * 0.34, dur * 0.7), k = t / dur;
      L(0, () => { vgrad(c, -300, 700, [[0, '#2a0e3a'], [0.55, '#c34a3a'], [1, '#ffc060']]); glowDisc(c, 1320, 560, 120, '#FFF0C0', '#FFB050', 700); });
      L(0.35, () => { sea(c, 620, t, '#e88a50', '#2a0e2a', 1320, '#FFE2A0', 1.5, 1.2); });
      L(0.8, () => {
        c.fillStyle = '#12060f'; c.beginPath(); c.moveTo(-300, H + 300); c.lineTo(-300, 760); c.lineTo(760, 740); c.quadraticCurveTo(900, 748, 960, 830); c.lineTo(1010, H + 300); c.closePath(); c.fill();
        c.strokeStyle = '#E8905A'; c.lineWidth = 4; c.beginPath(); c.moveTo(-300, 758); c.lineTo(760, 736); c.quadraticCurveTo(900, 744, 962, 828); c.stroke();
        const hx = lp(560, 1700, go * go), hy = lp(612, 140, go * go);
        hanuman(c, { x: hx, y: hy, s: 1.1, pose: 'crouch', to: 'fly', k: seg(t, dur * 0.3, dur * 0.52), t, glow: 0.4 + go, rot: lp(0, -16, go), wave: 1 + 2 * go });
        // dust + debris
        for (let i = 0; i < 46; i++) { const a0 = go > 0 ? 1 : 0, ph = cl((t - dur * 0.36) / 2.4) * a0, ang = -Math.PI * (0.05 + hash(i) * 0.9), sp = 160 + hash(i + 4) * 520, px = 700 + Math.cos(ang) * sp * ph * 1.6 - ph * 160 * hash(i + 2), py = 740 + Math.sin(ang) * sp * ph * 0.9 + ph * ph * 140; c.fillStyle = rgba(i % 3 ? '#8a5a46' : '#4a2a2a', 0.8 * (1 - ph)); c.beginPath(); c.arc(px, py, 5 + hash(i + 7) * 14 * (0.6 + ph), 0, TAU); c.fill(); }
        ring(c, 700, 760, seg(t, dur * 0.36, dur * 0.8), 1200, '#FFD08A', 18);
      });
      L(1, () => { hLines(c, t, 36, 3, '#FFE9B8', 0.45 * go, 100, 980, 3000); });
    },
    ocean(c, X) {
      const { t, dur, L } = X;
      L(0, () => { vgrad(c, -300, 700, [[0, '#14335e'], [0.5, '#5aa0c8'], [0.85, '#ffd6a0'], [1, '#ffb66a']]); });
      L(0.1, () => { glowDisc(c, 1440, 590, 110, '#FFFBE0', '#FFD08A', 800); rays(c, 1440, 590, t, 18, 1600, '#FFE0A0', 0.09, 0.02); });
      L(0.3, () => clouds(c, 300, t, 160, '#fff1dc', 8, 7, 1.3, 0.55));
      L(0.55, () => sea(c, 610, t, '#3d86b4', '#0b2a4a', 1440, '#FFF0C0', 3.2, 1.6));
      L(0.9, () => { clouds(c, 830, t, 900, '#ffffff', 21, 4, 1.8, 0.12);
        const bob = Math.sin(t * 2.4) * 22; hanuman(c, { x: 930, y: 440 + bob, s: 1.05, pose: 'fly', t, glow: 0.7, rot: -3 + Math.sin(t * 1.6) * 2, wave: 1.5 });
        // reflection glow on the sea
        c.save(); c.globalCompositeOperation = 'lighter'; const rg = c.createRadialGradient(930, 880, 10, 930, 880, 360); rg.addColorStop(0, 'rgba(255,200,110,0.35)'); rg.addColorStop(1, 'rgba(255,200,110,0)'); c.fillStyle = rg; c.fillRect(500, 560, 900, 520); c.restore(); });
      L(1, () => { hLines(c, t, 40, 5, '#FFFFFF', 0.5, 80, 1000, 3200); birds(c, t, 6, 9, 200, 200, '#16345a', 1.2, 140); });
    },
    mainaka(c, X) {
      const { t, dur, L } = X, rise = seg(t, 0.5, dur * 0.35);
      L(0, () => { vgrad(c, -300, 640, [[0, '#16407a'], [0.6, '#79b6dc'], [1, '#ffe0a8']]); glowDisc(c, 420, 560, 60, '#FFFBE6', '#FFD890', 600); });
      L(0.25, () => clouds(c, 280, t, 22, '#ffffff', 5, 6, 1.2, 0.45));
      L(0.5, () => sea(c, 640, t, '#3a8ab8', '#0a2c4c', 300, '#FFF0C0', 1.2, 1));
      L(0.8, () => {
        const mx = 1260, my = 780 + (1 - rise) * 560;
        c.save(); c.beginPath(); c.rect(-300, 0, W + 600, 800); c.clip();
        const g = c.createLinearGradient(0, my - 520, 0, my + 100); g.addColorStop(0, '#FFE08A'); g.addColorStop(0.5, '#C98B2C'); g.addColorStop(1, '#6b3d18');
        c.fillStyle = g; c.beginPath(); c.moveTo(mx - 520, my + 140); c.lineTo(mx - 300, my - 120); c.lineTo(mx - 190, my - 210); c.lineTo(mx - 90, my - 370); c.lineTo(mx - 20, my - 480); c.lineTo(mx + 70, my - 380); c.lineTo(mx + 190, my - 240); c.lineTo(mx + 340, my - 110); c.lineTo(mx + 540, my + 140); c.closePath(); c.fill();
        c.fillStyle = rgba('#fff2b0', 0.5); c.beginPath(); c.moveTo(mx - 20, my - 480); c.lineTo(mx - 90, my - 370); c.lineTo(mx - 150, my - 100); c.lineTo(mx - 40, my - 300); c.closePath(); c.fill();
        c.fillStyle = '#1d4a2a'; for (let i = 0; i < 22; i++) { const tx = mx - 380 + hash(i) * 760, ty = my - 60 + hash(i + 3) * 120 - Math.abs(tx - mx) * 0.28; c.beginPath(); c.moveTo(tx - 16, ty + 30); c.lineTo(tx, ty - 44); c.lineTo(tx + 16, ty + 30); c.fill(); }
        c.restore();
        // spray
        c.save(); c.globalCompositeOperation = 'lighter'; for (let i = 0; i < 70; i++) { const ph = ((t * 0.9 + hash(i)) % 1), x = mx + (hash(i + 5) - 0.5) * 900, y = 800 - Math.sin(ph * Math.PI) * (80 + hash(i + 2) * 240) * (rise * 0.9 + 0.1); c.fillStyle = rgba('#e8fbff', 0.5 * Math.sin(ph * Math.PI)); c.beginPath(); c.arc(x, y, 3 + hash(i) * 6, 0, TAU); c.fill(); } c.restore();
        const px = lp(-250, 2100, seg(t, 1.2, dur - 0.2, true)), py = lp(300, 200, 0.5) + Math.sin(t * 2) * 12 + 180 * Math.exp(-Math.pow((px - mx) / 400, 2)) * (-0.0);
        const hy = 340 - 40 * Math.exp(-Math.pow((px - mx) / 380, 2));
        hanuman(c, { x: px, y: hy, s: 0.95, pose: 'fly', t, glow: 0.7, rot: -2, wave: 1.4 });
        const touch = Math.exp(-Math.pow((t - (1.2 + (dur - 1.4) * 0.5)) / 0.25, 2));
        if (touch > 0.02) glowDisc(c, mx - 20, my - 470, 14 + 30 * touch, '#fff', '#FFD36A', 160 * touch + 20);
      });
      L(1, () => hLines(c, t, 20, 4, '#FFFFFF', 0.3, 100, 900, 2200));
    },
    serpent(c, X) {
      const { t, dur, L } = X, k = t / dur, open = seg(t, 0.4, dur * 0.4) * (1 - seg(t, dur * 0.58, dur * 0.66));
      L(0, () => { vgrad(c, -300, 700, [[0, '#06101c'], [0.6, '#1c2e48'], [1, '#4a3a4a']]); stars(c, t, 40, 8, 300); });
      L(0.25, () => clouds(c, 300, t, 30, '#2a3a54', 3, 7, 1.5, 0.6));
      L(0.5, () => sea(c, 700, t, '#16283e', '#050b14', 1000, '#8aa6c8', 1.3, 2.2));
      L(0.9, () => {
        // the giant maw (right side)
        const mx = 1380, my = 520, R = 430 * (0.35 + 0.65 * Math.max(open, 0.25));
        const g = c.createRadialGradient(mx - 60, my, 20, mx - 60, my, R * 1.1); g.addColorStop(0, '#ffb25a'); g.addColorStop(0.4, '#c8332a'); g.addColorStop(1, '#2a0510');
        c.fillStyle = '#12040a'; c.beginPath(); c.ellipse(mx + 200, my - R * 0.55 - 120, 780, 300 + 100 * open, 0, 0, TAU); c.fill(); // head mass above
        c.fillStyle = g; c.beginPath(); c.ellipse(mx - 60, my, R * 0.78, R, 0, 0, TAU); c.fill();
        c.fillStyle = '#f2ead2'; const nT = 11;
        for (let i = 0; i < nT; i++) { const a = -Math.PI * 0.95 + (i / (nT - 1)) * Math.PI * 0.9, a2 = Math.PI * 0.05 + (i / (nT - 1)) * Math.PI * 0.9; const tx = mx - 60 + Math.cos(a) * R * 0.78, ty = my + Math.sin(a) * R, tl = 70 + (i % 2) * 36;
          c.beginPath(); c.moveTo(tx - 20, ty); c.lineTo(tx, ty + tl * (open > 0.3 ? 1 : 0.8)); c.lineTo(tx + 20, ty); c.fill();
          const bx = mx - 60 + Math.cos(a2) * R * 0.78, by = my + Math.sin(a2) * R; c.beginPath(); c.moveTo(bx - 20, by); c.lineTo(bx, by - tl * (open > 0.3 ? 1 : 0.8)); c.lineTo(bx + 20, by); c.fill(); }
        c.fillStyle = '#ffd24a'; [-1, 1].forEach((s) => { c.beginPath(); c.moveTo(mx + 80 + s * 150 - 60, my - R - 150); c.quadraticCurveTo(mx + 80 + s * 150, my - R - 190, mx + 80 + s * 150 + 70, my - R - 140); c.quadraticCurveTo(mx + 80 + s * 150, my - R - 120, mx + 80 + s * 150 - 60, my - R - 150); c.fill(); });
        // Hanuman: grows to match, then shrinks and slips through
        const grow = seg(t, 0.4, dur * 0.38), shr = seg(t, dur * 0.4, dur * 0.5), inM = seg(t, dur * 0.5, dur * 0.6), out = seg(t, dur * 0.7, dur * 0.95);
        let s = lp(0.6, 1.35, grow); s = lp(s, 0.12, shr);
        let hx = lp(520, 1080, inM), hy = lp(520, 520, inM);
        if (t > dur * 0.62) { hx = lp(1080, 600, out); hy = lp(520, 250, out); s = lp(0.12, 0.7, out); }
        const flick = t > dur * 0.58 && t < dur * 0.66 ? 0 : 1;
        rays(c, hx, hy, t, 12, 380 * s + 80, '#FFD36A', 0.10, 0.2);
        if (flick) hanuman(c, { x: hx, y: hy, s, pose: 'fly', t, glow: 0.8, wave: 1.2, rot: t > dur * 0.62 ? -12 : 0 });
        const snap = seg(t, dur * 0.58, dur * 0.64) * (1 - seg(t, dur * 0.64, dur * 0.8));
        if (snap > 0.01) { ring(c, mx - 60, my, seg(t, dur * 0.6, dur * 0.8), 900, '#FFC15A', 16); }
      });
    },
    city(c, X) {
      const { t, dur, L } = X, k = t / dur;
      L(0, () => { vgrad(c, -300, 700, [[0, '#0b1d3e'], [0.45, '#3a5a8a'], [0.8, '#f0a070'], [1, '#ffd890']]); stars(c, t, 40, 6, 250); });
      L(0.15, () => { rays(c, 1100, 560, t, 20, 1500, '#FFD27A', 0.1, 0.02); clouds(c, 360, t, 12, '#f6b78a', 2, 6, 1.2, 0.4); });
      L(0.35, () => { ridge(c, 650, 260, 0.003, 7, '#27324f', 100, '#3a4a6a'); });
      L(0.55, () => {
        const bx = 1000, by = 640; // golden palaces
        c.fillStyle = '#3a2814'; c.fillRect(bx - 620, by - 20, 1240, 80);
        for (let i = 0; i < 17; i++) {
          const x = bx - 600 + i * 74 + hash(i) * 10, h = 90 + hash(i + 2) * 190 + (i > 5 && i < 11 ? 120 : 0), w = 52 + hash(i + 5) * 30;
          const gg = c.createLinearGradient(0, by - h, 0, by); gg.addColorStop(0, '#FFE08A'); gg.addColorStop(0.5, '#D9A23A'); gg.addColorStop(1, '#6a4418');
          c.fillStyle = gg; c.fillRect(x, by - h, w, h);
          c.beginPath(); c.moveTo(x - 8, by - h); c.quadraticCurveTo(x + w / 2, by - h - 70 - hash(i) * 40, x + w + 8, by - h); c.closePath(); c.fill();
          c.fillStyle = '#FFE08A'; c.fillRect(x + w / 2 - 2, by - h - 100, 4, 32);
          c.fillStyle = rgba('#FFF2B0', 0.9); for (let j = 0; j < 3; j++) if (hash(i * 7 + j + Math.floor(t * 1.5)) > 0.25) c.fillRect(x + 10 + j * 14, by - h + 28 + (j % 2) * 20, 6, 10);
        }
        // sea mist over the city base + reflection
        const mg = c.createLinearGradient(0, by - 20, 0, by + 160); mg.addColorStop(0, 'rgba(255,214,150,0.55)'); mg.addColorStop(1, 'rgba(255,214,150,0)'); c.fillStyle = mg; c.fillRect(-300, by - 20, W + 600, 180);
      });
      L(0.7, () => { sea(c, 700, t, '#e3a070', '#0a1a30', 1000, '#FFE2A0', 1.1, 0.9); c.save(); c.globalAlpha = 0.25; c.globalCompositeOperation = 'lighter'; const rg = c.createLinearGradient(0, 700, 0, 1000); rg.addColorStop(0, '#FFD27A'); rg.addColorStop(1, 'rgba(255,210,120,0)'); c.fillStyle = rg; c.fillRect(420, 700, 1160, 300); c.restore(); });
      L(1, () => { const hx = lp(120, 1050, seg(t, 0, dur)), hy = lp(520, 420, seg(t, 0, dur)) + Math.sin(t * 2) * 10; hanuman(c, { x: hx, y: hy, s: lp(0.9, 0.5, seg(t, 0, dur)), pose: 'fly', t, glow: 0.5, rot: -4, wave: 1.2 }); birds(c, t, 7, 4, 180, 140, '#16264a', 1, 60); });
    },
    landing(c, X) {
      const { t, dur, L } = X, k = t / dur;
      L(0, () => { vgrad(c, -300, 760, [[0, '#050818'], [0.6, '#16204a'], [1, '#6a3a5a']]); stars(c, t, 140, 4, 600); });
      L(0.1, () => { glowDisc(c, 1260, 330, 130, '#FFF6D8', '#FFE2A0', 760); });
      L(0.3, () => { ridge(c, 820, 260, 0.003, 12, '#0a0f24', 200, '#1a1834'); });
      L(0.55, () => { // distant glowing city
        for (let i = 0; i < 40; i++) { const x = 980 + hash(i) * 880, y = 790 - hash(i + 4) * 90; c.fillStyle = rgba('#FFC060', 0.5 + 0.5 * Math.sin(t * 2 + i)); c.beginPath(); c.arc(x, y, 2.2 + hash(i) * 2, 0, TAU); c.fill(); }
        glowDisc(c, 1400, 840, 20, '#FFE9B0', '#FF9A3A', 340);
      });
      L(1, () => {
        c.fillStyle = '#04060f'; c.beginPath(); c.moveTo(-300, H + 300); c.lineTo(-300, 760); c.lineTo(200, 700); c.quadraticCurveTo(480, 640, 700, 740); c.lineTo(980, H + 300); c.closePath(); c.fill();
        c.strokeStyle = rgba('#FFC77A', 0.55); c.lineWidth = 3; c.beginPath(); c.moveTo(-300, 760); c.lineTo(200, 700); c.quadraticCurveTo(480, 640, 700, 740); c.stroke();
        const land = seg(t, 0, 1.4), s = lp(0.9, 0.82, k);
        hanuman(c, { x: 470, y: lp(260, 640, land) + 4, s, pose: 'fly', to: 'stand', k: land, t, glow: 0.5, rot: lp(-10, 0, land), wave: 0.6, mood: 1 });
        embers(c, t, 40, 9, '#FFD36A', 1.1, 300, 100, 900, 900, 4);
      });
    },
  };

  // ------------------------------------------------------------------ driver
  MX.template('epic_story', {
    render(g, t, dur, p) {
      const c = g.ctx, shot = SHOTS[p.shot || 'hook'];
      const cm = p.cam || {}, k = cl(t / dur);
      const e = sm(k), z = lp(cm.z0 ?? 1.0, cm.z1 ?? 1.12, e), px = lp(cm.x0 ?? -30, cm.x1 ?? 30, e), py = lp(cm.y0 ?? 0, cm.y1 ?? 0, e);
      const shk = (p.shake || 0) * Math.exp(-t * 1.6);
      const sx = Math.sin(t * 47) * shk, sy = Math.cos(t * 39) * shk;
      const L = (depth, fn) => {
        c.save(); c.translate(W / 2, H / 2); const s = 1 + (z - 1) * (0.35 + 0.65 * depth); c.scale(s, s);
        c.translate(-W / 2 - px * depth + sx * (0.4 + depth), -H / 2 - py * depth + sy * (0.4 + depth)); fn(); c.restore();
      };
      c.save(); c.fillStyle = '#000'; c.fillRect(0, 0, W, H);
      shot(c, { t, dur, L, k });
      // grade: warm bloom, vignette, grain
      c.globalCompositeOperation = 'source-over';
      const v = c.createRadialGradient(W / 2, H / 2, H * 0.38, W / 2, H / 2, H * 0.98); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.62)'); c.fillStyle = v; c.fillRect(0, 0, W, H);
      const bt = c.createLinearGradient(0, H * 0.72, 0, H); bt.addColorStop(0, 'rgba(0,0,0,0)'); bt.addColorStop(1, 'rgba(0,0,0,0.5)'); c.fillStyle = bt; c.fillRect(0, H * 0.72, W, H * 0.28);
      const fr = Math.floor(t * 24);
      for (let i = 0; i < 220; i++) { c.fillStyle = `rgba(255,255,255,${0.025 + hash(i + fr * 13) * 0.05})`; c.fillRect(hash(i * 3 + fr) * W, hash(i * 7 + fr * 5) * H, 2, 2); }
      c.restore();
      // title card
      if (p.title) {
        const [a, b] = p.title_at || [0.3, Math.min(dur - 0.4, 4.6)];
        const inn = seg(t, a, a + 0.5), out = 1 - seg(t, b - 0.5, b);
        if (inn * out > 0.01) {
          c.save(); c.globalAlpha = inn * out; c.translate(W / 2, p.title_y || 250); const s = lp(1.18, 1, inn); c.scale(s, s);
          g.text(p.title, 0, 0, { size: p.title_size || 124, weight: 800, color: '#FFF3D0', stroke: 14, strokeColor: 'rgba(40,10,0,0.85)', glow: 40, glowColor: '#FF9A2A', maxWidth: 1700 });
          if (p.sub) g.text(p.sub, 0, 100, { size: 52, weight: 700, color: '#FFD890', stroke: 8, strokeColor: 'rgba(40,10,0,0.8)', maxWidth: 1500 });
          c.restore();
        }
      }
      // dip transitions
      const inK = p.in || 'black', outK = p.out || 'black';
      const fi = inK === 'cut' ? 0 : 1 - seg(t, 0, 0.45), fo = outK === 'cut' ? 0 : seg(t, dur - 0.4, dur);
      const colIn = inK === 'white' ? '255,244,214' : '0,0,0', colOut = outK === 'white' ? '255,244,214' : '0,0,0';
      if (fi > 0) { c.fillStyle = `rgba(${colIn},${fi})`; c.fillRect(0, 0, W, H); }
      if (fo > 0) { c.fillStyle = `rgba(${colOut},${fo})`; c.fillRect(0, 0, W, H); }
    },
  });
})();
