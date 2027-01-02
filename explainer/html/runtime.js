/* Marathi Explainer — deterministic canvas motion runtime.
 *
 * Every frame is a pure function of time: MX.frame(t) draws scene state at t
 * seconds. No accumulated state, no requestAnimationFrame in render mode, so
 * Playwright can capture any frame in any order and get identical pixels.
 *
 * Templates register with MX.template(name, {init?, render}).
 *   init(g, p, dur)            -> per-scene state object (optional, run once)
 *   render(g, t, dur, p, st)   -> draw at time t (0..dur) inside g.stage
 */
(function () {
  'use strict';
  let W = 1080, H = 1920;
  const templates = {};
  const IMAGES = {};
  let canvas, ctx, layer, lctx, grain, hostLayer, hctx;
  let brief = null, theme = null, timing = null;
  let cur = null; // {index, scene, start, dur, total, state, tpl}
  let CARTOON = false, ARCHIVE = false, EPIC = false, INK = '#1D1D24', GT = 0; // style flags + global time (for line boil)
  let paperTex = null; // archive style: paper fibre texture (built once, seeded)
  const BOIL = () => (ARCHIVE ? 12 : 8); // line boil per second (archive = on 2s at 24fps)

  // ---------- math / easing ----------
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const E = {
    linear: (x) => x,
    inCubic: (x) => x * x * x,
    outCubic: (x) => 1 - Math.pow(1 - x, 3),
    inOutCubic: (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
    outQuart: (x) => 1 - Math.pow(1 - x, 4),
    outExpo: (x) => (x === 1 ? 1 : 1 - Math.pow(2, -10 * x)),
    inExpo: (x) => (x === 0 ? 0 : Math.pow(2, 10 * x - 10)),
    inOutSine: (x) => -(Math.cos(Math.PI * x) - 1) / 2,
    outBack: (x) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },
    outElastic: (x) => (x === 0 || x === 1 ? x : Math.pow(2, -10 * x) * Math.sin((x * 10 - 0.75) * (2 * Math.PI) / 3) + 1),
  };
  /** eased 0..1 progress of t across [a, b] */
  const prog = (t, a, b, ease = E.outCubic) => ease(clamp((t - a) / Math.max(1e-6, b - a)));
  /** 0..1..0 pulse around center c with half-width w */
  const pulse = (t, c, w) => Math.max(0, 1 - Math.abs(t - c) / w);
  /** stagger helper: progress of item i of n, spread over [a,b], each lasting len */
  const stagger = (t, i, n, a, b, len, ease) => {
    const step = n > 1 ? (b - a - len) / (n - 1) : 0;
    return prog(t, a + i * step, a + i * step + len, ease);
  };
  function rng(seed) {
    let s = seed >>> 0 || 1;
    return () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let x = Math.imul(s ^ (s >>> 15), 1 | s); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; };
  }
  const hashStr = (s) => { let h = 2166136261; for (const c of String(s)) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };

  // ---------- color ----------
  function rgba(hex, a = 1) {
    if (hex.startsWith('rgba') || hex.startsWith('rgb')) return hex;
    const n = parseInt(hex.slice(1), 16);
    return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
  }
  function mix(h1, h2, k) {
    const a = parseInt(h1.slice(1), 16), b = parseInt(h2.slice(1), 16);
    const c = (s) => Math.round(lerp((a >> s) & 255, (b >> s) & 255, k));
    return '#' + ((1 << 24) + (c(16) << 16) + (c(8) << 8) + c(0)).toString(16).slice(1);
  }

  // ---------- fonts ----------
  const DEV = /[ऀ-ॿ]/;
  function font(size, weight = 800, family) {
    const fam = family || (ARCHIVE ? "'Archivo', 'Mukta', sans-serif" : CARTOON ? "'Baloo 2', 'Mukta', sans-serif" : "'Mukta', 'Archivo', sans-serif");
    return `${weight} ${size}px ${fam}`;
  }
  const MONO = "'IBM Plex Mono', monospace";
  const HAND = "'Kalam', 'Baloo 2', 'Mukta', cursive";

  // ---------- hand-drawn (rough) paths for cartoon style ----------
  // Lines "boil" (re-jitter) 8x per second like hand-drawn animation.
  function roughPts(pts, seed, amp) {
    const r = rng(seed + Math.floor(GT * BOIL()) * 7919);
    return pts.map(([x, y]) => [x + (r() - 0.5) * amp, y + (r() - 0.5) * amp]);
  }
  function strokePts(c, pts, closed) {
    c.beginPath(); c.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length - 1; i++) { const mx = (pts[i][0] + pts[i + 1][0]) / 2, my = (pts[i][1] + pts[i + 1][1]) / 2; c.quadraticCurveTo(pts[i][0], pts[i][1], mx, my); }
    const L = pts[pts.length - 1]; c.lineTo(L[0], L[1]); if (closed) c.closePath(); c.stroke();
  }
  function roughStroke(c, pts, closed, color, lw, seed) {
    c.save(); c.strokeStyle = color; c.lineCap = 'round'; c.lineJoin = 'round';
    c.lineWidth = lw; strokePts(c, roughPts(pts, seed, 2.2), closed);
    c.globalAlpha *= 0.35; c.lineWidth = lw * 0.55; strokePts(c, roughPts(pts, seed + 17, 3.2), closed);
    c.restore();
  }
  function rrectPts(x, y, w, h, r) {
    r = Math.max(0, Math.min(r, w / 2, h / 2)); const pts = [];
    const arc = (cx, cy, a0) => { for (let i = 0; i <= 4; i++) { const a = a0 + (i / 4) * Math.PI / 2; pts.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } };
    const seg = (x1, y1, x2, y2) => { const n = Math.max(1, Math.round(Math.hypot(x2 - x1, y2 - y1) / 60)); for (let i = 1; i < n; i++) pts.push([lerp(x1, x2, i / n), lerp(y1, y2, i / n)]); };
    arc(x + w - r, y + r, -Math.PI / 2); seg(x + w, y + r, x + w, y + h - r);
    arc(x + w - r, y + h - r, 0); seg(x + w - r, y + h, x + r, y + h);
    arc(x + r, y + h - r, Math.PI / 2); seg(x, y + h - r, x, y + r);
    arc(x + r, y + r, Math.PI); seg(x + r, y, x + w - r, y);
    pts.push(pts[0]); return pts;
  }
  function circPts(x, y, r) { const n = Math.max(12, Math.min(40, Math.round(r / 3))); const pts = []; for (let i = 0; i <= n + 1; i++) { const a = (i / n) * Math.PI * 2 - 0.3; pts.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); } return pts; }
  const seedOf = (...v) => hashStr(v.map((n) => Math.round(n)).join(','));

  // ---------- drawing helpers (bound to a ctx) ----------
  function makeG(c) {
    const g = {
      ctx: c, W, H, E, clamp, lerp, prog, pulse, stagger, rng, hashStr, rgba, mix, font, MONO,
      theme, brief,
      stage: { x: 90, y: 470, w: 900, h: 910, cx: 540, cy: 925 },
      wide: W > H,
      HAND, cartoon: CARTOON, ink: INK, archive: ARCHIVE,
      /** archive style: canvas colour of this scene ('paper' | 'void' | 'red' | '#hex') and the ink that reads on it */
      canvasOf: (p) => canvasColor(p && p.canvas),
      inkOn: (p) => inkFor(p && p.canvas),
      /** time quantised to `fps` steps: hand-made, stepped motion (on 2s = 12) */
      step: (t, fps = 12) => Math.floor(t * fps + 1e-6) / fps,
      glow(color, blur) { if (CARTOON) return; c.shadowColor = color; c.shadowBlur = blur; },
      noGlow() { c.shadowBlur = 0; c.shadowColor = 'transparent'; },
      text(str, x, y, o = {}) {
        str = String(str);
        c.save();
        c.globalAlpha *= o.alpha ?? 1;
        const size = o.size ?? 64;
        c.font = font(size, o.weight ?? 800, o.family);
        c.textAlign = o.align ?? 'center';
        c.textBaseline = o.baseline ?? 'middle';
        if (o.maxWidth) {
          let s = size;
          while (s > 18 && c.measureText(str).width > o.maxWidth) { s -= 2; c.font = font(s, o.weight ?? 800, o.family); }
        }
        if (o.glow) g.glow(o.glowColor ?? o.color ?? theme.primary, o.glow);
        if (o.stroke) { c.lineWidth = o.stroke; c.strokeStyle = o.strokeColor ?? '#000'; c.lineJoin = 'round'; c.strokeText(str, x, y); }
        c.fillStyle = o.color ?? theme.text;
        c.fillText(str, x, y);
        c.restore();
      },
      measure(str, size = 64, weight = 800, family) { c.save(); c.font = font(size, weight, family); const w = c.measureText(String(str)).width; c.restore(); return w; },
      /** word-wrap that respects Devanagari clusters (wraps on spaces only) */
      wrap(str, maxW, size = 56, weight = 800, family) {
        const words = String(str).split(/\s+/); const lines = []; let line = '';
        for (const w of words) { const t = line ? line + ' ' + w : w; if (g.measure(t, size, weight, family) > maxW && line) { lines.push(line); line = w; } else line = t; }
        if (line) lines.push(line); return lines;
      },
      rrect(x, y, w, h, r, fill, stroke, lw = 3) {
        c.beginPath(); c.roundRect(x, y, w, h, r);
        if (fill) { c.fillStyle = fill; c.fill(); }
        if (stroke) {
          if (CARTOON && w > 14 && h > 14) roughStroke(c, rrectPts(x, y, w, h, r), true, INK, Math.max(lw, 4), seedOf(x, y, w, h));
          else { c.lineWidth = lw; c.strokeStyle = stroke; c.stroke(); }
        }
      },
      circle(x, y, r, fill, stroke, lw = 3) {
        c.beginPath(); c.arc(x, y, Math.max(0, r), 0, Math.PI * 2);
        if (fill) { c.fillStyle = fill; c.fill(); }
        if (stroke) {
          if (CARTOON && r > 10) roughStroke(c, circPts(x, y, r), false, stroke, Math.max(lw, 3), seedOf(x, y, r));
          else { c.lineWidth = lw; c.strokeStyle = stroke; c.stroke(); }
        }
      },
      line(x1, y1, x2, y2, color, lw = 3, k = 1) {
        const ex = lerp(x1, x2, k), ey = lerp(y1, y2, k);
        if (CARTOON && Math.hypot(ex - x1, ey - y1) > 30) {
          const n = Math.max(2, Math.round(Math.hypot(ex - x1, ey - y1) / 70)); const pts = [];
          for (let i = 0; i <= n; i++) pts.push([lerp(x1, ex, i / n), lerp(y1, ey, i / n)]);
          roughStroke(c, pts, false, color, lw, seedOf(x1, y1, x2, y2)); return;
        }
        c.beginPath(); c.moveTo(x1, y1); c.lineTo(ex, ey);
        c.strokeStyle = color; c.lineWidth = lw; c.lineCap = 'round'; c.stroke();
      },
      /** hand-drawn outline helpers (work in both styles) */
      sketchRect(x, y, w, h, r, fill, color, lw = 5) { if (fill) { c.beginPath(); c.roundRect(x, y, w, h, r); c.fillStyle = fill; c.fill(); } roughStroke(c, rrectPts(x, y, w, h, r), true, color ?? INK, lw, seedOf(x, y, w, h)); },
      sketchCircle(x, y, r, fill, color, lw = 5) { if (fill) { c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fillStyle = fill; c.fill(); } roughStroke(c, circPts(x, y, r), false, color ?? INK, lw, seedOf(x, y, r)); },
      sketchPath(pts, closed, color, lw = 5, fill) { if (fill) { c.beginPath(); c.moveTo(...pts[0]); pts.slice(1).forEach((p) => c.lineTo(...p)); c.closePath(); c.fillStyle = fill; c.fill(); } roughStroke(c, pts, closed, color ?? INK, lw, seedOf(...pts.flat().slice(0, 6))); },
      /** soft pastel tint of a colour for cartoon fills */
      tint: (col, k = 0.2) => mix('#FFFFFF', col, k),
      /** yellow highlighter swipe behind text */
      highlight(x, y, w, h, k = 1, col = '#FFE066') { c.save(); c.globalAlpha *= 0.85; c.fillStyle = col; c.beginPath(); c.roundRect(x, y, w * k, h, h * 0.3); c.fill(); c.restore(); },
      arrow(x1, y1, x2, y2, color, lw = 4, k = 1, head = 18) {
        const ex = lerp(x1, x2, k), ey = lerp(y1, y2, k);
        g.line(x1, y1, ex, ey, color, lw);
        if (k < 0.05) return;
        const a = Math.atan2(y2 - y1, x2 - x1);
        c.beginPath(); c.moveTo(ex, ey);
        c.lineTo(ex - head * Math.cos(a - 0.45), ey - head * Math.sin(a - 0.45));
        c.lineTo(ex - head * Math.cos(a + 0.45), ey - head * Math.sin(a + 0.45));
        c.closePath(); c.fillStyle = color; c.fill();
      },
      /** quadratic curve with partial draw (k) and returns point at k */
      curve(x1, y1, cx, cy, x2, y2, color, lw = 3, k = 1) {
        const P = (u) => [(1 - u) * (1 - u) * x1 + 2 * (1 - u) * u * cx + u * u * x2, (1 - u) * (1 - u) * y1 + 2 * (1 - u) * u * cy + u * u * y2];
        c.beginPath(); c.moveTo(x1, y1);
        const n = 28; for (let i = 1; i <= n; i++) { const [px, py] = P((i / n) * k); c.lineTo(px, py); }
        c.strokeStyle = color; c.lineWidth = lw; c.lineCap = 'round'; c.stroke();
        return P(k);
      },
      /** glassy card */
      card(x, y, w, h, o = {}) {
        const col = o.color ?? theme.primary;
        if (CARTOON) {
          c.save(); c.globalAlpha *= o.alpha ?? 1; const r = o.r ?? 26;
          c.fillStyle = rgba(INK, 0.13); c.beginPath(); c.roundRect(x + 7, y + 9, w, h, r); c.fill();
          c.fillStyle = o.fill ?? mix('#FFFFFF', col, 0.2); c.beginPath(); c.roundRect(x, y, w, h, r); c.fill();
          roughStroke(c, rrectPts(x, y, w, h, r), true, INK, o.lw ? Math.max(4, o.lw + 1) : 4.5, seedOf(x, y, w, h));
          c.restore(); return;
        }
        c.save(); c.globalAlpha *= o.alpha ?? 1;
        g.glow(rgba(col, 0.55), o.glow ?? 26);
        g.rrect(x, y, w, h, o.r ?? 26, rgba(mix(theme.bg, col, 0.12), 0.92), rgba(col, 0.9), o.lw ?? 3);
        g.noGlow(); c.restore();
      },
      check(x, y, s, color, k = 1) {
        c.save(); c.beginPath();
        const pts = [[x - s * 0.5, y], [x - s * 0.12, y + s * 0.38], [x + s * 0.55, y - s * 0.42]];
        const seg = k * 2; c.moveTo(...pts[0]);
        if (seg <= 1) c.lineTo(lerp(pts[0][0], pts[1][0], seg), lerp(pts[0][1], pts[1][1], seg));
        else { c.lineTo(...pts[1]); c.lineTo(lerp(pts[1][0], pts[2][0], seg - 1), lerp(pts[1][1], pts[2][1], seg - 1)); }
        c.strokeStyle = color; c.lineWidth = s * 0.16; c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke(); c.restore();
      },
      icon(name, x, y, s, color, alpha = 1) { drawIcon(c, name, x, y, s, color ?? theme.text, alpha); },
      particles(seed, n, t, o = {}) {
        const r = rng(seed); const col = o.color ?? theme.primary;
        if (CARTOON) n = Math.round(n * 0.35);
        for (let i = 0; i < n; i++) {
          const x0 = r() * W, y0 = r() * H, sp = 20 + r() * 60, sz = 1 + r() * 3, ph = r() * 6.28;
          const x = (x0 + Math.sin(t * 0.6 + ph) * 30) % W, y = ((y0 - t * sp) % H + H) % H;
          g.circle(x, y, sz, rgba(col, (o.alpha ?? 0.35) * (0.4 + 0.6 * Math.sin(t * 2 + ph) ** 2)));
        }
      },
      /** burst of sparks from (x,y) at time t0 */
      burst(seed, x, y, t, t0, o = {}) {
        const k = (t - t0) / (o.life ?? 0.9); if (k < 0 || k > 1) return;
        const r = rng(seed); const n = o.n ?? 40;
        for (let i = 0; i < n; i++) {
          const a = r() * Math.PI * 2, sp = (o.speed ?? 520) * (0.4 + r() * 0.8);
          const d = sp * E.outCubic(k); const col = [theme.primary, theme.accent, theme.good, '#FFC83D'][Math.floor(r() * 4)];
          if (CARTOON) { const px = x + Math.cos(a) * d, py = y + Math.sin(a) * d + 300 * k * k, rot = r() * 6 + k * 8; c.save(); c.translate(px, py); c.rotate(rot); c.globalAlpha *= 1 - k * 0.7; c.fillStyle = col; c.fillRect(-7, -4, 14, 8); c.restore(); continue; }
          g.circle(x + Math.cos(a) * d, y + Math.sin(a) * d, (1 - k) * (2 + r() * 5), rgba(col, 1 - k));
        }
      },
      /** count-up number formatting with Indian digit grouping */
      fmt(v, decimals = 0, indian = true) {
        const s = Number(v).toFixed(decimals);
        if (!indian) return s;
        let [i, d] = s.split('.'); const neg = i.startsWith('-'); if (neg) i = i.slice(1);
        if (i.length > 3) i = i.slice(0, -3).replace(/\B(?=(\d{2})+(?!\d))/g, ',') + ',' + i.slice(-3);
        return (neg ? '-' : '') + i + (d ? '.' + d : '');
      },
      devanagari: (s) => DEV.test(String(s)),
      img: (src) => IMAGES[src] || null,
      cues: cur ? cur.cues : [],
      speech: (t) => (cur ? speech(t, cur.words, cur.dur) : 0),
      cue: (id) => (cur && cur.cues || []).find((q) => q.id === id) || null,
      cueProg: (id, t, span = 0.45) => {
        const q = (cur && cur.cues || []).find((x) => x.id === id);
        return q ? prog(t, q.t, q.t + span, E.outCubic) : 0;
      },
      cueFlash: (id, t, halfW = 0.4) => {
        const q = (cur && cur.cues || []).find((x) => x.id === id);
        return q ? pulse(t, q.t + halfW * 0.4, halfW) : 0;
      },
      cameraAt: (cam, t, dur, S) => {
        if (!Array.isArray(cam) || !cam.length) return { x: S.cx, y: S.cy, zoom: 1 };
        const norm = (kf) => {
          const u = Number(kf[0] ?? 0);
          const kt = u <= 1 ? u * dur : u;
          const rx = Number(kf[1] ?? 0.5), ry = Number(kf[2] ?? 0.5);
          const x = rx <= 1 ? S.x + S.w * rx : rx;
          const y = ry <= 1 ? S.y + S.h * ry : ry;
          return { t: kt, x, y, zoom: Math.max(0.5, Number(kf[3] ?? 1)) };
        };
        const kfs = cam.map(norm).sort((a, b) => a.t - b.t);
        if (t <= kfs[0].t) return kfs[0];
        if (t >= kfs[kfs.length - 1].t) return kfs[kfs.length - 1];
        for (let i = 0; i < kfs.length - 1; i++) {
          const a = kfs[i], b = kfs[i + 1];
          if (t >= a.t && t <= b.t) {
            const k = E.inOutCubic(clamp((t - a.t) / Math.max(1e-4, b.t - a.t)));
            return { x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), zoom: lerp(a.zoom, b.zoom, k) };
          }
        }
        return kfs[0];
      },
    };
    return g;
  }

  // ---------- vector icon set (stroke style, unit box centered) ----------
  function drawIcon(c, name, x, y, s, color, alpha) {
    c.save(); c.translate(x, y); c.scale(s / 100, s / 100); c.globalAlpha *= alpha;
    c.strokeStyle = color; c.fillStyle = color; c.lineWidth = 7; c.lineCap = 'round'; c.lineJoin = 'round';
    const P = () => c.beginPath(), S = () => c.stroke(), F = () => c.fill();
    const R = (x, y, w, h, r = 8) => { P(); c.roundRect(x, y, w, h, r); S(); };
    const C = (x, y, r) => { P(); c.arc(x, y, r, 0, Math.PI * 2); S(); };
    const L = (...p) => { P(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); S(); };
    switch (name) {
      case 'cpu': case 'chip': R(-28, -28, 56, 56, 6); R(-12, -12, 24, 24, 3); for (let i = -1; i <= 1; i++) { L(i * 16, -28, i * 16, -44); L(i * 16, 28, i * 16, 44); L(-28, i * 16, -44, i * 16); L(28, i * 16, 44, i * 16); } break;
      case 'database': P(); c.ellipse(0, -30, 34, 12, 0, 0, 7); S(); L(-34, -30, -34, 30); L(34, -30, 34, 30); P(); c.ellipse(0, 30, 34, 12, 0, 0, Math.PI); S(); P(); c.ellipse(0, 0, 34, 12, 0, 0, Math.PI); S(); break;
      case 'cloud': P(); c.arc(-18, 6, 20, Math.PI * 0.5, Math.PI * 1.5); c.arc(4, -12, 26, Math.PI * 1.1, Math.PI * 1.95); c.arc(26, 8, 18, Math.PI * 1.5, Math.PI * 0.5); c.closePath(); S(); break;
      case 'gear': for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2; L(Math.cos(a) * 26, Math.sin(a) * 26, Math.cos(a) * 40, Math.sin(a) * 40); } C(0, 0, 26); C(0, 0, 10); break;
      case 'brain': P(); c.arc(-14, -10, 20, Math.PI * 0.6, Math.PI * 1.7); c.arc(10, -16, 20, Math.PI * 1.2, Math.PI * 2.1); c.arc(16, 12, 20, Math.PI * 1.7, Math.PI * 0.7); c.arc(-12, 16, 18, 0, Math.PI * 1.1); S(); L(0, -30, 0, 34); break;
      case 'eye': P(); c.moveTo(-42, 0); c.quadraticCurveTo(0, -38, 42, 0); c.quadraticCurveTo(0, 38, -42, 0); S(); C(0, 0, 13); break;
      case 'mic': R(-12, -40, 24, 46, 12); P(); c.arc(0, 0, 24, 0, Math.PI); S(); L(0, 24, 0, 40); L(-16, 40, 16, 40); break;
      case 'image': R(-40, -30, 80, 60, 8); C(-16, -10, 8); L(-38, 26, -8, 0, 10, 16, 22, 6, 38, 22); break;
      case 'text': L(-34, -26, 34, -26); L(0, -26, 0, 30); L(-14, 30, 14, 30); break;
      case 'video': R(-40, -26, 56, 52, 8); L(18, -8, 40, -22, 40, 22, 18, 8); break;
      case 'audio': for (let i = -3; i <= 3; i++) { const h = [14, 28, 42, 22, 38, 26, 12][i + 3]; L(i * 12, -h, i * 12, h); } break;
      case 'robot': R(-30, -22, 60, 46, 10); C(-12, 0, 6); C(12, 0, 6); L(0, -22, 0, -36); C(0, -40, 4); L(-30, 0, -40, 0); L(30, 0, 40, 0); break;
      case 'user': C(0, -16, 16); P(); c.arc(0, 34, 32, Math.PI * 1.1, Math.PI * 1.9); S(); break;
      case 'users': C(-14, -14, 13); C(16, -10, 11); P(); c.arc(-14, 30, 26, Math.PI * 1.1, Math.PI * 1.9); S(); P(); c.arc(18, 28, 22, Math.PI * 1.2, Math.PI * 1.9); S(); break;
      case 'check': L(-30, 2, -8, 24, 32, -24); break;
      case 'cross': L(-26, -26, 26, 26); L(26, -26, -26, 26); break;
      case 'lock': R(-28, -4, 56, 44, 8); P(); c.arc(0, -4, 18, Math.PI, 0); S(); C(0, 16, 5); break;
      case 'shield': P(); c.moveTo(0, -40); c.lineTo(34, -26); c.quadraticCurveTo(32, 22, 0, 42); c.quadraticCurveTo(-32, 22, -34, -26); c.closePath(); S(); L(-12, 2, -2, 12, 16, -10); break;
      case 'bolt': P(); c.moveTo(8, -42); c.lineTo(-22, 6); c.lineTo(2, 6); c.lineTo(-8, 42); c.lineTo(24, -8); c.lineTo(0, -8); c.closePath(); F(); break;
      case 'globe': C(0, 0, 38); P(); c.ellipse(0, 0, 16, 38, 0, 0, 7); S(); L(-38, 0, 38, 0); L(-32, -18, 32, -18); L(-32, 18, 32, 18); break;
      case 'chart': L(-38, 38, 38, 38); R(-30, 6, 14, 30, 3); R(-6, -14, 14, 50, 3); R(18, -34, 14, 70, 3); break;
      case 'code': L(-16, -24, -38, 0, -16, 24); L(16, -24, 38, 0, 16, 24); L(8, -32, -8, 32); break;
      case 'rupee': L(-22, -34, 24, -34); L(-22, -18, 24, -18); P(); c.moveTo(-22, -34); c.quadraticCurveTo(22, -34, 18, -12); c.quadraticCurveTo(10, 4, -22, 2); c.lineTo(18, 38); S(); break;
      case 'clock': C(0, 0, 38); L(0, -22, 0, 0, 16, 10); break;
      case 'book': P(); c.moveTo(0, -26); c.quadraticCurveTo(-20, -36, -40, -28); c.lineTo(-40, 30); c.quadraticCurveTo(-20, 22, 0, 32); c.quadraticCurveTo(20, 22, 40, 30); c.lineTo(40, -28); c.quadraticCurveTo(20, -36, 0, -26); c.lineTo(0, 32); S(); break;
      case 'star': P(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 17 : 40, a = -Math.PI / 2 + (i * Math.PI) / 5; c.lineTo(Math.cos(a) * r, Math.sin(a) * r); } c.closePath(); S(); break;
      case 'heart': P(); c.moveTo(0, 34); c.bezierCurveTo(-50, 0, -30, -44, 0, -18); c.bezierCurveTo(30, -44, 50, 0, 0, 34); S(); break;
      case 'phone': R(-22, -40, 44, 80, 10); L(-6, 30, 6, 30); break;
      case 'call': P(); c.moveTo(-30, -38); c.lineTo(-14, -42); c.lineTo(-4, -16); c.lineTo(-16, -6); c.quadraticCurveTo(-6, 14, 8, 20); c.lineTo(18, 8); c.lineTo(42, 18); c.lineTo(38, 34); c.quadraticCurveTo(30, 44, 14, 40); c.quadraticCurveTo(-30, 26, -42, -18); c.quadraticCurveTo(-42, -32, -30, -38); c.closePath(); F(); break;
      case 'search': C(-8, -8, 24); L(10, 10, 34, 34); break;
      case 'tool': P(); c.arc(-18, -18, 18, Math.PI * 0.25, Math.PI * 1.75); S(); L(-6, -6, 34, 34); break;
      case 'leaf': P(); c.moveTo(-34, 34); c.quadraticCurveTo(-34, -34, 34, -34); c.quadraticCurveTo(34, 34, -34, 34); S(); L(-34, 34, 10, -10); break;
      case 'drop': P(); c.moveTo(0, -40); c.quadraticCurveTo(34, 6, 0, 38); c.quadraticCurveTo(-34, 6, 0, -40); S(); break;
      case 'sun': C(0, 0, 16); for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2; L(Math.cos(a) * 26, Math.sin(a) * 26, Math.cos(a) * 38, Math.sin(a) * 38); } break;
      case 'fort': L(-40, 38, 40, 38); L(-34, 38, -34, -14, -22, -14, -22, -26, -10, -26, -10, -14, 10, -14, 10, -26, 22, -26, 22, -14, 34, -14, 34, 38); R(-10, 12, 20, 26, 10); break;
      case 'flag': L(-26, 40, -26, -40); P(); c.moveTo(-26, -40); c.lineTo(30, -28); c.lineTo(-26, -6); S(); break;
      case 'question': P(); c.arc(0, -14, 20, Math.PI * 1.1, Math.PI * 0.4); S(); L(8, 3, 0, 12, 0, 18); C(0, 34, 2); break;
      case 'bulb': P(); c.arc(0, -10, 26, Math.PI * 0.8, Math.PI * 2.2); S(); L(-12, 16, -12, 28, 12, 28, 12, 16); L(-8, 38, 8, 38); break;
      case 'target': C(0, 0, 38); C(0, 0, 22); C(0, 0, 6); break;
      case 'network': C(0, -28, 9); C(-28, 22, 9); C(28, 22, 9); L(0, -19, -22, 15); L(0, -19, 22, 15); L(-19, 22, 19, 22); break;
      case 'battery': R(-38, -18, 70, 36, 6); L(38, -8, 38, 8); R(-30, -10, 40, 20, 2); break;
      case 'wifi': for (let i = 1; i <= 3; i++) { P(); c.arc(0, 26, i * 16, Math.PI * 1.25, Math.PI * 1.75); S(); } C(0, 26, 3); break;
      default: C(0, 0, 34); c.font = font(46, 800); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(String(name).slice(0, 2), 0, 2);
    }
    c.restore();
  }
  const ICONS = ['chip', 'database', 'cloud', 'gear', 'brain', 'eye', 'mic', 'image', 'text', 'video', 'audio', 'robot', 'user', 'users', 'check', 'cross', 'lock', 'shield', 'bolt', 'globe', 'chart', 'code', 'rupee', 'clock', 'book', 'star', 'heart', 'phone', 'search', 'tool', 'leaf', 'drop', 'sun', 'fort', 'flag', 'question', 'bulb', 'target', 'network', 'battery', 'wifi'];

  // ---------- background / chrome ----------
  function makeGrain() {
    const n = document.createElement('canvas'); n.width = 256; n.height = 256;
    const x = n.getContext('2d'); const img = x.createImageData(256, 256); const r = rng(99);
    for (let i = 0; i < img.data.length; i += 4) { const v = r() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 14; }
    x.putImageData(img, 0, 0); return n;
  }
  // ---------- archive style (paper / void canvas, tactile grime) ----------
  function canvasColor(name) {
    if (!name || name === 'paper') return theme.bg;
    if (name === 'void') return '#0A0A0B';
    if (name === 'red') return theme.accent;
    return /^#[0-9A-Fa-f]{6}$/.test(name) ? name : theme.bg;
  }
  function inkFor(name) {
    const col = canvasColor(name); const n = parseInt(col.slice(1), 16);
    const lum = 0.2126 * ((n >> 16) & 255) + 0.7152 * ((n >> 8) & 255) + 0.0722 * (n & 255);
    return lum < 120 ? theme.bg : INK;
  }
  function makePaper() {
    const n = document.createElement('canvas'); n.width = 540; n.height = 960;
    const x = n.getContext('2d'); const r = rng(4242);
    for (let i = 0; i < 1400; i++) { // soft mottling
      const px = r() * 540, py = r() * 960, rad = 4 + r() * 26;
      x.fillStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,255,255'},${0.004 + r() * 0.008})`;
      x.beginPath(); x.arc(px, py, rad, 0, Math.PI * 2); x.fill();
    }
    x.lineCap = 'round';
    for (let i = 0; i < 900; i++) { // fibres
      const px = r() * 540, py = r() * 960, a = r() * Math.PI, L = 3 + r() * 14;
      x.strokeStyle = `rgba(0,0,0,${0.05 + r() * 0.08})`; x.lineWidth = 0.4 + r() * 0.7;
      x.beginPath(); x.moveTo(px, py); x.quadraticCurveTo(px + Math.cos(a) * L * 0.5 + (r() - 0.5) * 4, py + Math.sin(a) * L * 0.5, px + Math.cos(a) * L, py + Math.sin(a) * L); x.stroke();
    }
    return n;
  }
  function archiveBackground(c, gt) {
    const p = (cur && cur.p) || {}; const col = canvasColor(p.canvas);
    c.fillStyle = col; c.fillRect(0, 0, W, H);
    const st = Math.floor(gt * 12); const r = rng(st * 31 + 5); // texture boils on 2s
    const dark = inkFor(p.canvas) !== INK;
    c.save(); c.globalAlpha = dark ? 0.18 : 0.9; c.globalCompositeOperation = dark ? 'screen' : 'multiply';
    c.drawImage(paperTex, -r() * 6, -r() * 6, W + 12, H + 12); c.restore();
    const v = c.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.8);
    v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(0,0,0,${dark ? 0.5 : 0.10})`);
    c.fillStyle = v; c.fillRect(0, 0, W, H);
  }
  function archiveChrome(c, gt) {
    const st = Math.floor(gt * 12); const r = rng(st + 77); const p = (cur && cur.p) || {};
    const ink = inkFor(p.canvas);
    c.save(); c.globalCompositeOperation = 'overlay';
    c.drawImage(grain, -r() * 256, -r() * 256, W + 512, H + 512); c.drawImage(grain, -r() * 256, -r() * 256, W + 512, H + 512); c.restore();
    c.fillStyle = rgba(ink, 0.022); for (let y = (st % 2) * 2; y < H; y += 4) c.fillRect(0, y, W, 1); // faint scanlines
    for (let i = 0; i < 26; i++) { // dust specks, new set every 2 frames
      const x = r() * W, y = r() * H, s = 0.8 + r() * 2.6;
      c.fillStyle = rgba(ink, 0.10 + r() * 0.25); c.beginPath(); c.ellipse(x, y, s, s * (0.4 + r() * 0.6), r() * 3, 0, Math.PI * 2); c.fill();
    }
    const k = clamp(gt / (cur?.total || 1));
    c.fillStyle = rgba(ink, 0.12); c.fillRect(70, W > H ? 32 : 92, W - 140, 3);
    c.fillStyle = ink; c.fillRect(70, W > H ? 32 : 92, (W - 140) * k, 3);
    if (cur && brief?.chrome?.chip !== false) {
      c.save(); c.font = font(24, 600, MONO); c.fillStyle = rgba(ink, 0.55); c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillText(`${String(cur.index + 1).padStart(2, '0')} — ${String(brief.scenes.length).padStart(2, '0')}`, 70, W > H ? 58 : 122); c.restore();
    }
    // optional Jordan-style animated editorial sidebar / left bar
    if (cur && p.sidebar) {
      const sb = typeof p.sidebar === 'object' ? p.sidebar : { side: 'left', label: String(p.sidebar) };
      const isRight = sb.side === 'right';
      const lt = Math.max(0, gt - cur.start);
      const ks = prog(lt, 0, 0.24, E.outCubic);
      const bw = 46, bx = isRight ? W - bw * ks : -bw * (1 - ks);
      const barBg = p.canvas === 'red' ? '#141416' : (ink !== INK ? (theme.primary || '#FFD400') : (theme.accent || '#D62828'));
      const barFg = barBg === (theme.primary || '#FFD400') ? '#141416' : '#FAF6EB';
      c.save();
      c.fillStyle = barBg; c.fillRect(bx, 0, bw, H);
      c.strokeStyle = rgba(barFg, 0.45); c.lineWidth = 2;
      const tickOff = (st % 4) * 6;
      for (let ty = 180 + tickOff; ty < H - 220; ty += 36) {
        const len = (ty % 72 === 0) ? 16 : 9;
        c.beginPath(); c.moveTo(isRight ? bx : bx + bw - len, ty); c.lineTo(isRight ? bx + len : bx + bw, ty); c.stroke();
      }
      if (sb.label) {
        c.translate(bx + bw / 2, H * 0.5); c.rotate(isRight ? Math.PI / 2 : -Math.PI / 2);
        c.font = font(22, 700, MONO); c.fillStyle = barFg; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(String(sb.label).toUpperCase(), 0, 0);
      }
      c.restore();
    }
  }
  function background(c, gt, sceneIdx) {
    if (ARCHIVE) return archiveBackground(c, gt);
    if (EPIC) { c.fillStyle = theme.bg; c.fillRect(0, 0, W, H); return; } // cinematic: template paints the whole frame
    c.fillStyle = theme.bg; c.fillRect(0, 0, W, H);
    if (CARTOON) {
      if (theme.grid) { c.fillStyle = rgba(INK, 0.06); for (let y = 30; y < H; y += 48) for (let x = 30; x < W; x += 48) c.fillRect(x, y, 3, 3); }
      if (FX) fxBackdrop(c, gt);
      return;
    }
    const bgHex = theme.bg.replace('#', '');
    const bgLuma = 0.2126 * parseInt(bgHex.slice(0, 2), 16) + 0.7152 * parseInt(bgHex.slice(2, 4), 16) + 0.0722 * parseInt(bgHex.slice(4, 6), 16);
    if (bgLuma >= 180) {
      if (FX) fxBackdrop(c, gt);
      return;
    }
    const blobs = [[theme.primary, 0.18, 0.28, 700], [theme.accent, 0.82, 0.72, 760], [theme.primary, 0.7, 0.1, 520]];
    blobs.forEach(([col, bx, by, r], i) => {
      const x = W * bx + Math.sin(gt * 0.23 + i * 2 + sceneIdx) * 90, y = H * by + Math.cos(gt * 0.19 + i) * 120;
      const gr = c.createRadialGradient(x, y, 0, x, y, r);
      gr.addColorStop(0, rgba(col, 0.16)); gr.addColorStop(1, rgba(col, 0));
      c.fillStyle = gr; c.fillRect(0, 0, W, H);
    });
    if (theme.grid !== false) {
      c.save(); c.strokeStyle = rgba(theme.primary, 0.06); c.lineWidth = 1.5;
      const off = (gt * 18) % 60;
      for (let x = 0; x <= W; x += 60) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); }
      for (let y = -60 + off; y <= H; y += 60) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
      c.restore();
    }
    if (FX) fxBackdrop(c, gt);
    const v = c.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75);
    v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.65)');
    c.fillStyle = v; c.fillRect(0, 0, W, H);
  }
  function chrome(c, gt) {
    if (ARCHIVE) return archiveChrome(c, gt);
    if (EPIC) return;
    if (CARTOON) {
      const k = clamp(gt / (cur?.total || 1));
      c.fillStyle = rgba(INK, 0.08); c.fillRect(0, 0, W, 10);
      c.fillStyle = theme.primary; c.fillRect(0, 0, W * k, 10);
      if (cur) { c.save(); c.font = font(28, 700); c.fillStyle = rgba(INK, 0.45); c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText(`${cur.index + 1} / ${brief.scenes.length}`, 70, W > H ? 58 : 118); c.restore(); }
      return;
    }
    // grain (seeded per frame for determinism)
    const fr = Math.round(gt * 30); const r = rng(fr + 7);
    c.save(); c.globalCompositeOperation = 'overlay'; c.drawImage(grain, -r() * 256, -r() * 256, W + 512, H + 512); c.restore();
    // global progress bar (top) — retention cue for Shorts
    const k = clamp(gt / (cur?.total || 1));
    c.fillStyle = rgba(theme.text, 0.12); c.fillRect(0, 0, W, 8);
    const gr = c.createLinearGradient(0, 0, W, 0); gr.addColorStop(0, theme.primary); gr.addColorStop(1, theme.accent);
    c.fillStyle = gr; c.fillRect(0, 0, W * k, 8);
    // scene index chip (top-left, inside safe area)
    if (brief?.chrome?.chip !== false && cur) {
      const label = String(cur.index + 1).padStart(2, '0') + ' / ' + String(brief.scenes.length).padStart(2, '0');
      c.save(); c.font = font(26, 600, MONO); c.fillStyle = rgba(theme.muted, 0.9); c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillText(label, 70, W > H ? 58 : 120); c.restore();
    }
  }


  // ---------- FX: opt-in motion-graphics polish (brief.theme.fx; see explainer/brief.py Fx) ----------
  // Everything below is a pure function of the global time `gt` (+ seeded rng), so frames stay reproducible.
  let FX = false, THREE_FX = null, FXR = null, FXS = null; // FXS = { scene, cam, items }

  async function fxLoad3D() {
    if (!FX || !theme.fx.three || THREE_FX) return;
    try { THREE_FX = await import('/explainer/html/vendor/three.module.min.js'); } catch (e) { THREE_FX = null; }
  }

  /** floating low-poly shapes (wireframe + translucent solids) kept to the side columns, behind every template */
  function fxBuild3D() {
    if (FXS || !THREE_FX) return;
    try {
      const T = THREE_FX, w = Math.round(W * 0.6), h = Math.round(H * 0.6);
      const cv = document.createElement('canvas');
      FXR = new T.WebGLRenderer({ canvas: cv, alpha: true, antialias: true, preserveDrawingBuffer: true });
      FXR.setPixelRatio(1); FXR.setSize(w, h, false); FXR.setClearColor(0x000000, 0);
      const scene = new T.Scene(), cam = new T.PerspectiveCamera(45, W / H, 0.1, 100);
      cam.position.set(0, 0, 10);
      const r = rng(20241214), cols = [theme.primary, theme.accent, theme.good], aspect = W / H;
      const geos = [new T.IcosahedronGeometry(0.55, 0), new T.OctahedronGeometry(0.6, 0), new T.TorusGeometry(0.45, 0.14, 6, 14),
        new T.BoxGeometry(0.7, 0.7, 0.7), new T.TetrahedronGeometry(0.65, 0)];
      const items = [];
      for (let i = 0; i < 20; i++) {
        const z = -2 - r() * 6, halfH = Math.tan((22.5 * Math.PI) / 180) * (10 - z), halfW = halfH * aspect;
        const wire = i % 2 === 0;
        const mat = new T.MeshBasicMaterial({ color: cols[i % 3], wireframe: wire, transparent: true, opacity: wire ? 0.45 : 0.2 });
        const m = new T.Mesh(geos[i % geos.length], mat);
        const s = 0.8 + r() * 1.1; m.scale.set(s, s, s);
        scene.add(m);
        items.push({ m, x: (r() < 0.5 ? -1 : 1) * halfW * (0.6 + r() * 0.5), y0: r() * 2 - 1, z, halfH, vy: 0.05 + r() * 0.09, rx: 0.3 + r() * 0.7, ry: 0.3 + r() * 0.8 });
      }
      FXS = { scene, cam, items };
    } catch (e) { FXS = null; FXR = null; THREE_FX = null; } // no WebGL: keep the 2D glow only
  }

  function fxBackdrop(c, gt) {
    const I = theme.fx.intensity;
    [[theme.primary, 0.15, 0.22], [theme.accent, 0.85, 0.78], [theme.good, 0.8, 0.12]].forEach(([col, bx, by], i) => {
      const x = W * bx + Math.sin(gt * 0.4 + i * 2) * 80, y = H * by + Math.cos(gt * 0.33 + i * 1.7) * 110;
      const gr = c.createRadialGradient(x, y, 0, x, y, 640);
      gr.addColorStop(0, rgba(col, 0.13 * I)); gr.addColorStop(1, rgba(col, 0));
      c.fillStyle = gr; c.fillRect(0, 0, W, H);
    });
    if (!THREE_FX) return;
    fxBuild3D();
    if (!FXS) return;
    FXS.items.forEach((it, i) => {
      const span = it.halfH * 2.5; // wrap just outside the frame
      it.m.position.set(it.x + Math.sin(gt * 0.5 + i) * 0.25, ((((it.y0 * it.halfH + gt * it.vy * it.halfH * 2) % span) + span) % span) - span / 2, it.z);
      it.m.rotation.set(gt * it.rx + i, gt * it.ry, 0);
    });
    FXS.cam.position.x = Math.sin(gt * 0.35) * 0.6; FXS.cam.lookAt(0, 0, -4);
    FXR.render(FXS.scene, FXS.cam);
    c.drawImage(FXR.domElement, 0, 0, W, H);
  }

  /** first-second opener on scene 1: zoom punch + camera shake (scale/offset applied to the whole composite) */
  function fxOpener(gt, idx) {
    if (!FX || idx !== 0 || !theme.fx.hook_punch) return { s: 1, dx: 0, dy: 0 };
    const I = theme.fx.intensity, k = 1 - prog(gt, 0, 0.55, E.outExpo), sh = Math.max(0, 1 - gt / 0.35), r = rng(Math.floor(gt * 30) + 91);
    return { s: 1 + 0.16 * I * k, dx: (r() - 0.5) * 26 * I * sh, dy: (r() - 0.5) * 26 * I * sh };
  }

  /** light sweep on every cut, opener flash + speed lines on scene 1, soft vignette */
  function fxOverlay(c, t, gt, idx) {
    const I = theme.fx.intensity;
    const ks = prog(t, 0.02, 0.5, E.outCubic);
    if (ks > 0 && ks < 1) {
      c.save(); c.translate(W / 2, H / 2); c.rotate(0.35);
      const x = lerp(-W * 0.9, W * 0.9, ks), gr = c.createLinearGradient(x - 230, 0, x + 230, 0);
      const col = CARTOON ? theme.accent : '#FFFFFF', a = (CARTOON ? 0.16 : 0.2) * I;
      gr.addColorStop(0, rgba(col, 0)); gr.addColorStop(0.5, rgba(col, a)); gr.addColorStop(1, rgba(col, 0));
      c.fillStyle = gr; c.fillRect(-W * 1.5, -H * 1.5, W * 3, H * 3); c.restore();
    }
    if (idx === 0 && theme.fx.hook_punch) {
      const fl = 1 - prog(gt, 0, 0.16, E.linear);
      if (fl > 0) { c.fillStyle = rgba(CARTOON ? theme.accent : '#FFFFFF', (CARTOON ? 0.4 : 0.7) * fl * I); c.fillRect(0, 0, W, H); }
      const kl = prog(gt, 0, 0.6, E.outCubic);
      if (kl < 1) {
        const r = rng(7), N = 28; c.save(); c.lineCap = 'round';
        for (let i = 0; i < N; i++) {
          const ang = (i / N) * Math.PI * 2 + (r() - 0.5) * 0.12, r0 = lerp(160, 620, kl) + r() * 60, r1 = r0 + 260 + r() * 520;
          c.strokeStyle = rgba(CARTOON ? (i % 2 ? theme.accent : INK) : theme.primary, (1 - kl) * 0.5 * Math.min(1, I));
          c.lineWidth = 5 + r() * 7;
          c.beginPath(); c.moveTo(W / 2 + Math.cos(ang) * r0, H * 0.42 + Math.sin(ang) * r0); c.lineTo(W / 2 + Math.cos(ang) * r1, H * 0.42 + Math.sin(ang) * r1); c.stroke();
        }
        c.restore();
      }
    }
    if (CARTOON) {
      const v = c.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.78);
      v.addColorStop(0, rgba(INK, 0)); v.addColorStop(1, rgba(INK, 0.1 * I));
      c.fillStyle = v; c.fillRect(0, 0, W, H);
    }
  }

  // ---------- stage layouts ----------
  let STAGE_FULL = { x: 90, y: 470, w: 900, h: 910, cx: 540, cy: 925 };
  let STAGE_CORNER = { x: 90, y: 440, w: 900, h: 680, cx: 540, cy: 780 }; // host occupies the bottom strip
  function computeStages() {
    if (W > H) {
      const sy = Math.round(H * 0.16), sh = Math.round(H * 0.68);
      STAGE_FULL = { x: Math.round(W * 0.08), y: sy, w: Math.round(W * 0.84), h: sh, cx: W / 2, cy: sy + sh / 2 };
      STAGE_CORNER = { x: Math.round(W * 0.27), y: sy, w: Math.round(W * 0.67), h: sh, cx: Math.round(W * 0.605), cy: sy + sh / 2 };
    } else {
      STAGE_FULL = { x: 90, y: 470, w: 900, h: 910, cx: 540, cy: 925 };
      STAGE_CORNER = { x: 90, y: 440, w: 900, h: 680, cx: 540, cy: 780 };
    }
  }
  function stageFor(mode, tpl, side) {
    const active = (mode === 'corner' || mode === 'half') && tpl && tpl.fluid;
    if (!active) return Object.assign({}, STAGE_FULL);
    const s = Object.assign({}, STAGE_CORNER);
    if (W > H && side === 'right') {
      s.x = Math.round(W * 0.06);
      s.cx = Math.round(W * 0.395);
    }
    return s;
  }

  // ---------- host: original cartoon presenter, drawn entirely in code ----------
  // Lip-sync from TTS word timings; blinks, bobs, gestures. Poses: talk point wow think wave thumbs idle.
  function speech(t, words, dur) {
    if (words && words.length) {
      for (const w of words) if (t >= w.start - 0.02 && t <= w.end + 0.04) {
        const ph = hashStr(w.text) % 7;
        return 0.25 + 0.75 * Math.abs(Math.sin((t - w.start) * 13 + ph));
      }
      return 0;
    }
    return t > 0.3 && t < dur - 0.4 ? 0.3 + 0.6 * Math.abs(Math.sin(t * 11)) * (Math.sin(t * 2.3) > -0.6 ? 1 : 0) : 0;
  }
  function ik(sx, sy, hx, hy, L1, L2, bend) {
    let dx = hx - sx, dy = hy - sy; let d = Math.hypot(dx, dy); const maxd = L1 + L2 - 1;
    if (d > maxd) { dx *= maxd / d; dy *= maxd / d; d = maxd; }
    const a = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1));
    const base = Math.atan2(dy, dx), ea = base + bend * a;
    return [sx + Math.cos(ea) * L1, sy + Math.sin(ea) * L1, sx + dx, sy + dy];
  }
  function drawHost(g, t, dur, h, mode, words, params) {
    if (h && h.look === 'video') return;   // real presenter video is composited later (stage space stays reserved)
    const c = g.ctx;
    const side = h.side === 'right' ? 'right' : 'left';
    const full = mode === 'full', half = mode === 'half';
    const wide = W > H;
    const s = wide
      ? (full ? 1.35 * (H / 1080) : half ? 1.48 * (H / 1080) : 0.85 * (H / 1080))
      : (full ? 1.75 : half ? 2.15 : 0.8 * (h.scale > 0 ? h.scale : 1));
    const fx = full
      ? W / 2
      : wide
        ? (side === 'left' ? Math.round(W * 0.145) : Math.round(W * 0.855))
        : (side === 'left' ? (half ? 255 : 195) : W - (half ? 255 : 195));
    const fy = wide
      ? (full ? Math.round(H * 0.86) : half ? Math.round(H * 1.12) : Math.round(H * 0.88))
      : (full ? 1440 : half ? 2000 : 1445);
    const mir = side === 'right' && !full ? -1 : 1;
    const pose = h.pose || (half ? 'explain' : 'talk');
    const open = speech(t, words, dur);
    const talking = open > 0;
    const bob = talking ? -Math.abs(Math.sin(t * 5.2)) * 6 : Math.sin(t * 2.1) * 2.5;
    const breath = Math.sin(t * 2.3) * 0.018;
    const jump = pose === 'wow' ? -Math.abs(Math.sin(t * 5.8)) * 16 * (t < 1.2 ? 1 : 0.35) : 0;
    const enter = full ? 1 : E.outBack(clamp(t / 0.35));
    const stretchY = 1 + (pose === 'wow' && t < 1.2 ? Math.sin(t * 11.6) * 0.045 : 0) + breath * 0.6;
    const squashX = 1 / Math.sqrt(Math.max(0.85, stretchY));
    const lean = pose === 'wow' ? Math.sin(t * 3.0) * 0.04 : pose === 'point' ? 0.045 : talking ? Math.sin(t * 2.2) * 0.035 : Math.sin(t * 1.4) * 0.018;
    // local -> world
    c.save(); c.translate(fx, fy); c.scale(s * mir * squashX, s * enter * stretchY); c.translate(0, bob + jump);
    const real = h.look === 'shaded';
    const ink = INK, lw = real ? 3 : 5;
    // shaded look: soft key light from the upper left, outline thinner and lighter
    const lit = (base, x, y, r) => {
      if (!real) return base;
      const gr = c.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.05, x, y, r * 1.05);
      gr.addColorStop(0, mix(base, '#FFFFFF', 0.22)); gr.addColorStop(0.55, base); gr.addColorStop(1, mix(base, '#000000', 0.32));
      return gr;
    };
    const litV = (base, y0, y1) => {
      if (!real) return base;
      const gr = c.createLinearGradient(-70, y0, 70, y1);
      gr.addColorStop(0, mix(base, '#FFFFFF', 0.18)); gr.addColorStop(0.5, base); gr.addColorStop(1, mix(base, '#000000', 0.3));
      return gr;
    };
    // circular backdrop behind the presenter (e.g. yellow badge)
    if (h.backdrop === 'circle') {
      const bcol = h.backdrop_color || '#FFD43B', br0 = half ? 150 : 175, bcy = half ? -290 : -230;
      c.save(); c.translate(0, -bob - jump);
      const bg = c.createRadialGradient(-br0 * 0.3, bcy - br0 * 0.35, br0 * 0.1, 0, bcy, br0);
      bg.addColorStop(0, mix(bcol, '#FFFFFF', 0.35)); bg.addColorStop(1, bcol);
      c.fillStyle = bg; c.beginPath(); c.arc(0, bcy, br0, 0, Math.PI * 2); c.fill();
      c.lineWidth = 6; c.strokeStyle = mix(bcol, '#000000', 0.18); c.stroke();
      c.restore();
    }
    // target for pointing (world -> local)
    const tw = h.at || [STAGE_CORNER.cx, STAGE_CORNER.cy];
    const tl = [((tw[0] - fx) / s) * mir, (tw[1] - fy) / s - bob - jump];
    // shadow
    if (!half) { c.fillStyle = rgba(ink, 0.14); c.beginPath(); c.ellipse(0, 4 - bob - jump, 78, 13, 0, 0, Math.PI * 2); c.fill(); }
    const fillStroke = (path, fill, shadeCol) => {
      path(); c.fillStyle = fill; c.fill();
      if (shadeCol && !real) {
        c.save(); c.clip(); c.fillStyle = rgba(shadeCol, 0.18);
        c.translate(16, 12); path(); c.fill('evenodd'); c.restore();
        path();
      }
      c.lineWidth = lw; c.strokeStyle = real ? rgba(ink, 0.55) : ink; c.lineJoin = 'round'; c.stroke();
    };
    // legs + shoes
    if (!half) [-1, 1].forEach((d) => {
      const kneeLift = pose === 'wow' ? Math.sin(t * 6 + d) * 3 : 0;
      fillStroke(() => { c.beginPath(); c.roundRect(d * 20 - 13, -100 + kneeLift, 26, 96 - kneeLift, 10); }, h.pants, '#000000');
      fillStroke(() => { c.beginPath(); c.ellipse(d * 24, -6, 28, 13, 0, 0, Math.PI * 2); }, '#3A3A46');
    });
    // upper-body group leans cleanly for dynamic cartoon anticipation & follow-through
    c.save(); c.rotate(lean);
    // arms (with natural shoulder bounce and elbow arc delay)
    const shoulderL = [-58, -198 - breath * 80], shoulderR = [58, -198 - breath * 80];
    let hl = [-80, -96 + Math.sin(t * 2) * 3], hr = [80, -96 + Math.sin(t * 2 + 1) * 3], bendL = -1, bendR = 1;
    const sw = Math.sin(t * 3.1 - 0.15), sw2 = Math.sin(t * 2.3 + 0.85);
    if (pose === 'talk') { hr = [112 + sw * 14, -234 + sw2 * 28]; hl = [-84 + sw2 * 6, -106 + sw * 8]; bendR = 1; }
    if (pose === 'explain') {
      const a = Math.sin(t * 2.8 - 0.12), b = Math.sin(t * 3.4 + 1.5), e = talking ? 1 : 0.42;
      hl = [-104 + a * 22 * e, -152 + b * 36 * e]; hr = [134 + b * 24 * e, -168 + a * 40 * e]; bendL = 1; bendR = -1;
    }
    if (pose === 'point') {
      let ang = Math.atan2(tl[1] - shoulderR[1], tl[0] - shoulderR[0]);
      if (half) ang = clamp(ang, -1.0, -0.15); // big presenter: point up-and-out, never across the face
      const reach = 132 + Math.sin(t * 4.5) * 4;
      hr = [shoulderR[0] + Math.cos(ang) * reach, shoulderR[1] + Math.sin(ang) * reach]; hl = half ? [-72, -120 + sw * 6] : [-64, -122 + sw * 6]; bendL = 1;
    }
    if (pose === 'wow') { hl = [-104 + Math.sin(t * 7) * 8, -330 + Math.cos(t * 7) * 8]; hr = [104 - Math.sin(t * 7) * 8, -330 + Math.cos(t * 7) * 8]; bendL = 1; bendR = -1; }
    if (pose === 'think') { hr = [22 + Math.sin(t * 2) * 3, -242]; bendR = 1; hl = [-20, -128]; bendL = 1; }
    if (pose === 'wave') { hr = [122 + Math.sin(t * 9.5) * 26, -330 + Math.cos(t * 9.5) * 10]; hl = [-78, -110 + sw * 5]; bendR = 1; }
    if (pose === 'thumbs') { hr = [114 + sw * 6, -264 + sw2 * 10]; bendR = 1; }
    const arm = (sh, hd, bend) => {
      const [ex, ey, hx, hy] = ik(sh[0], sh[1], hd[0], hd[1], 70, 66, bend);
      c.lineCap = 'round'; c.lineJoin = 'round';
      c.beginPath(); c.moveTo(sh[0], sh[1]); c.lineTo(ex, ey); c.lineTo(hx, hy); c.strokeStyle = real ? rgba(ink, 0.55) : ink; c.lineWidth = real ? 30 : 34; c.stroke();
      c.strokeStyle = real ? litV(h.skin, -260, -60) : h.skin; c.lineWidth = 24; c.stroke();
      c.beginPath(); c.moveTo(sh[0], sh[1]); c.lineTo(lerp(sh[0], ex, 0.55), lerp(sh[1], ey, 0.55)); c.strokeStyle = real ? rgba(ink, 0.55) : ink; c.lineWidth = real ? 36 : 40; c.stroke(); c.strokeStyle = litV(h.shirt, -260, -100); c.lineWidth = 30; c.stroke();
      if (pose === 'explain' || pose === 'wow' || pose === 'wave') {
        const sgn = hx < 0 ? -1 : 1;
        fillStroke(() => { c.beginPath(); c.ellipse(hx, hy - 4, 18, 22, sgn * 0.12, 0, Math.PI * 2); }, h.skin);
        fillStroke(() => { c.beginPath(); c.ellipse(hx - sgn * 17, hy + 4, 8, 12, sgn * 0.65, 0, Math.PI * 2); }, h.skin);
        c.strokeStyle = ink; c.lineWidth = 3;
        for (const dx of [-6, 1, 8]) { c.beginPath(); c.moveTo(hx + dx * sgn, hy - 22); c.lineTo(hx + dx * sgn, hy - 12); c.stroke(); }
      } else fillStroke(() => { c.beginPath(); c.arc(hx, hy, 18, 0, Math.PI * 2); }, h.skin);
      return [hx, hy];
    };
    // torso with chest breath & cartoon cel highlight / shaded collar
    fillStroke(() => { c.beginPath(); c.roundRect(-64 - breath * 90, -222, 128 + breath * 180, half ? 400 : 132, [40, 40, 22, 22]); }, litV(h.shirt, -222, -40), '#000000');
    if (real) { // collar + fold shadows
      c.fillStyle = rgba('#000000', 0.18); c.beginPath(); c.ellipse(0, -214, 30, 12, 0, 0, Math.PI * 2); c.fill();
      c.strokeStyle = rgba('#000000', 0.12); c.lineWidth = 4;
      for (const fx2 of [-34, 30]) { c.beginPath(); c.moveTo(fx2, -120); c.quadraticCurveTo(fx2 + 8, -60, fx2 - 4, 0); c.stroke(); }
    }
    c.save(); c.translate(0, -158); drawIcon(c, h.logo || 'chip', 0, 0, 46, '#FFFFFF', 0.95); c.restore();
    const hand = arm(shoulderL, hl, bendL); const handR = arm(shoulderR, hr, bendR);
    if (pose === 'thumbs') fillStroke(() => { c.beginPath(); c.roundRect(handR[0] - 7, handR[1] - 40, 14, 30, 7); }, h.skin);
    if (pose === 'point') { const a = Math.atan2(hr[1] - shoulderR[1], hr[0] - shoulderR[0]); fillStroke(() => { c.beginPath(); c.save(); c.translate(handR[0], handR[1]); c.rotate(a); c.roundRect(8, -6, 26, 12, 6); c.restore(); }, h.skin); }
    // neck + head (delayed secondary lag behind torso)
    fillStroke(() => { c.beginPath(); c.roundRect(-14, -238, 28, 24, 6); }, real ? mix(h.skin, '#000000', 0.22) : h.skin);
    const tHead = t - 0.12;
    const hy = -318 + Math.sin(tHead * 4.4) * (talking ? 2.5 : 1.0), tilt = (pose === 'think' ? -0.09 : Math.sin(tHead * 1.8) * 0.055) - lean * 0.4;
    c.save(); c.translate(0, hy); c.rotate(tilt);
    [-1, 1].forEach((d) => fillStroke(() => { c.beginPath(); c.arc(d * 86, 6, 17, 0, Math.PI * 2); }, lit(h.skin, d * 86, 6, 17)));
    fillStroke(() => { c.beginPath(); c.arc(0, 0, 88, 0, Math.PI * 2); }, lit(h.skin, 0, 0, 88), '#4B2A18');
    if (real) { // jaw shadow + nose
      c.fillStyle = rgba('#000000', 0.05); c.beginPath(); c.ellipse(0, 82, 46, 8, 0, 0, Math.PI * 2); c.fill();
      c.strokeStyle = mix(h.skin, '#000000', 0.4); c.lineWidth = 3.5; c.lineCap = 'round';
      c.beginPath(); c.moveTo(-3, 4); c.quadraticCurveTo(-9, 20, -2, 24); c.quadraticCurveTo(4, 26, 9, 22); c.stroke();
      c.fillStyle = rgba('#FFFFFF', 0.25); c.beginPath(); c.ellipse(2, 10, 3, 7, 0, 0, Math.PI * 2); c.fill();
    }
    // hair: cap + fringe + cowlick
    fillStroke(() => { c.beginPath(); c.arc(0, 4, 92, Math.PI * 1.06, Math.PI * 1.94); c.quadraticCurveTo(60, -40, 30, -46); c.quadraticCurveTo(10, -30, -8, -48); c.quadraticCurveTo(-40, -30, -70, -44); c.closePath(); }, lit(h.hair, 0, -50, 90));
    if (real) { c.strokeStyle = rgba('#FFFFFF', 0.13); c.lineWidth = 3; for (let k = -3; k <= 3; k++) { c.beginPath(); c.moveTo(k * 18, -84); c.quadraticCurveTo(k * 22 + 6, -66, k * 24, -48); c.stroke(); } }
    fillStroke(() => { c.beginPath(); c.moveTo(4, -88); c.quadraticCurveTo(26, -122, 40, -104); c.quadraticCurveTo(22, -108, 18, -86); c.closePath(); }, h.hair);
    // eyes with smooth eyelid blink phase
    const phBlink = (t + (cur ? cur.index * 0.7 : 0)) % 3.2;
    const blinkAmt = phBlink < 0.14 ? Math.sin((phBlink / 0.14) * Math.PI) : 0;
    const look = pose === 'point' ? (half ? [0.75, -0.6] : [Math.sign(tl[0]) * 0.8, tl[1] < -330 ? -0.6 : 0]) : full ? [Math.sin(t * 0.9) * 0.2, 0] : half ? [0.35 + Math.sin(t * 1.1) * 0.15, -0.1] : [0.7, -0.3];
    [-1, 1].forEach((d) => {
      const ex = d * 32, ey = -6;
      if (blinkAmt > 0.72) { c.beginPath(); c.moveTo(ex - 18, ey + 2); c.quadraticCurveTo(ex, ey + 10, ex + 18, ey + 2); c.strokeStyle = ink; c.lineWidth = 5; c.stroke(); return; }
      const eh = (pose === 'wow' ? 27 : 23) * (1 - blinkAmt * 0.8);
      fillStroke(() => { c.beginPath(); c.ellipse(ex, ey, 19, Math.max(3, eh), 0, 0, Math.PI * 2); }, '#FFFFFF');
      if (real) {
        const ix = ex + look[0] * 6, iy = ey + look[1] * 6 + 2;
        const ig = c.createRadialGradient(ix, iy, 2, ix, iy, 12); ig.addColorStop(0, '#6B4226'); ig.addColorStop(1, '#2E1A0E');
        c.fillStyle = ig; c.beginPath(); c.arc(ix, iy, 12, 0, Math.PI * 2); c.fill();
        c.fillStyle = '#0B0705'; c.beginPath(); c.arc(ix, iy, 5.5, 0, Math.PI * 2); c.fill();
        c.strokeStyle = rgba(ink, 0.8); c.lineWidth = 4; c.beginPath(); c.ellipse(ex, ey, 19, Math.max(3, eh), 0, Math.PI * 1.08, Math.PI * 1.92); c.stroke();
      } else { c.fillStyle = ink; c.beginPath(); c.arc(ex + look[0] * 7, ey + look[1] * 7 + 2, 9.5, 0, Math.PI * 2); c.fill(); }
      c.fillStyle = '#FFFFFF'; c.beginPath(); c.arc(ex + look[0] * 7 + 3, ey + look[1] * 7 - 2, 3.2, 0, Math.PI * 2); c.fill();
    });
    // brows
    const br = pose === 'wow' ? -14 : pose === 'think' ? -6 : talking ? -4 * open : 0;
    c.lineWidth = 6; c.strokeStyle = ink; c.lineCap = 'round';
    c.beginPath(); c.moveTo(-48, -40 + br); c.quadraticCurveTo(-32, -48 + br, -16, -40 + br); c.stroke();
    c.beginPath(); c.moveTo(16, -40 + br + (pose === 'think' ? -8 : 0)); c.quadraticCurveTo(32, -48 + br + (pose === 'think' ? -10 : 0), 48, -40 + br); c.stroke();
    // cheeks
    c.fillStyle = real ? 'rgba(220,90,80,0.12)' : 'rgba(255,110,110,0.28)'; [-1, 1].forEach((d) => { c.beginPath(); c.arc(d * 54, 28, 13, 0, Math.PI * 2); c.fill(); });
    // mouth with upper teeth & tongue
    if (pose === 'wow' && !talking) { fillStroke(() => { c.beginPath(); c.ellipse(0, 44, 13, 17, 0, 0, Math.PI * 2); }, '#5A1A22'); }
    else if (talking) {
      const mh = 6 + open * 24;
      fillStroke(() => { c.beginPath(); c.ellipse(0, 42, 22, mh / 2 + 2, 0, 0, Math.PI * 2); }, '#5A1A22');
      if (open > 0.25) { c.fillStyle = '#FFFFFF'; c.beginPath(); c.ellipse(0, 42 - mh * 0.28, 13, Math.min(4.5, mh * 0.16), 0, 0, Math.PI * 2); c.fill(); }
      if (open > 0.4) { c.fillStyle = '#FF7B8A'; c.beginPath(); c.ellipse(0, 42 + mh / 4, 12, mh / 5, 0, 0, Math.PI * 2); c.fill(); }
    } else { c.beginPath(); c.moveTo(-22, 36); c.quadraticCurveTo(0, 56, 22, 36); c.strokeStyle = real ? mix(h.skin, '#5A1A22', 0.7) : ink; c.lineWidth = 6; c.stroke(); }
    c.restore(); // head
    c.restore(); // lean
    c.restore(); // host
    // speech bubble (world space, never mirrored)
    if (h.say) {
      const k = E.outBack(clamp((t - 0.35) / 0.35));
      if (k > 0) {
        const bw = wide ? (full ? 540 : 460) : 540, sz = wide ? 34 : 40, lh = wide ? 44 : 52;
        const lines = g.wrap(h.say, bw - 60, sz, 700), bh = (wide ? 42 : 50) + lines.length * lh;
        const bx = full ? W / 2 - bw / 2 : wide ? (side === 'left' ? 450 : W - 450 - bw) : (side === 'left' ? 400 : W - 400 - bw);
        const by = wide ? (full ? 210 : Math.round(H * 0.40)) : (full ? 480 : 1150);
        c.save(); c.translate(bx + bw / 2, by + bh / 2); c.scale(k, k); c.translate(-(bx + bw / 2), -(by + bh / 2));
        const tx = full ? W / 2 : side === 'left' ? bx + 20 : bx + bw - 20, ty = full ? by + bh : by + bh * 0.7;
        const tip = wide
          ? (full ? [W / 2 - 20, 380] : [fx + (side === 'left' ? 115 : -115), Math.round(H * 0.62)])
          : (full ? [W / 2 - 20, 670] : [fx + (side === 'left' ? 90 : -90), 1250]);
        c.fillStyle = '#FFFFFF'; c.beginPath(); c.moveTo(tx - 22, ty - 16); c.lineTo(tip[0], tip[1]); c.lineTo(tx + 22, ty - 16); c.closePath(); c.fill();
        g.sketchPath([[tx - 22, ty - 16], tip, [tx + 22, ty - 16]], false, INK, 5);
        g.sketchRect(bx, by, bw, bh, 34, '#FFFFFF', INK, 5);
        lines.forEach((ln, i) => g.text(ln, bx + bw / 2, by + (wide ? 44 : 52) + i * lh, { size: sz, weight: 700, color: INK }));
        c.restore();
      }
    }
  }


  // ---------- opt-in camera: fill the safe stage + slow push-in (theme.camera / params.camera) ----------
  // {fill:true, zoom:1.08, max_scale:2.4, host_scale:0.62, box:[x,y,w,h], focus:[x,y]}.  Portrait only.
  function cameraCfg(theme, p, hostMode) {
    if (W > H) return null;
    const sc = p && p.camera;
    if (sc === false || (sc && sc.fill === false)) return null;
    const cfg = Object.assign({}, theme.camera || {}, sc && typeof sc === 'object' ? sc : {});
    if (!cfg.fill && !cfg.zoom) return null;
    if (hostMode === 'full' || hostMode === 'half') return null;
    const corner = hostMode === 'corner';
    const box = cfg.box || [60, 330, 870, corner ? 900 : 1050];
    return { fill: !!cfg.fill, zoom: Math.max(1, Number(cfg.zoom || 1)), maxScale: Number(cfg.max_scale || 2.4), box, focus: cfg.focus || null, hostScale: corner ? Number(cfg.host_scale || 0) : 0 };
  }
  /** union of the non-transparent bounds of the template at a few moments (what the VO eventually shows) */
  function measureBounds(tpl, p, state, dur, start, stage) {
    const g = makeG(lctx); g.stage = stage;
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const f of [0.4, 0.7, 0.97]) {
      lctx.setTransform(1, 0, 0, 1, 0, 0); lctx.clearRect(0, 0, W, H); GT = start + dur * f;
      g.cam = { x: stage.cx, y: stage.cy, zoom: 1 };
      try { tpl.render(g, dur * f, dur, p, state); } catch (e) { continue; }
      const d = lctx.getImageData(0, 0, W, H).data, st = 3;
      for (let y = 0; y < H; y += st) for (let x = 0; x < W; x += st) {
        if (d[(y * W + x) * 4 + 3] > 40) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      }
    }
    lctx.setTransform(1, 0, 0, 1, 0, 0); lctx.clearRect(0, 0, W, H);
    return x1 > x0 && y1 > y0 ? { x0, y0, x1, y1 } : null;
  }
  /** layer -> screen affine at local time t: scale k about the bounds centre, which maps to the box centre */
  function cameraAt(cam, t, dur) {
    const b = cam.bounds, [bx, by, bw, bh] = cam.cfg.box;
    const w = Math.max(40, b.x1 - b.x0), h = Math.max(40, b.y1 - b.y0);
    let k0 = cam.cfg.fill ? clamp(Math.min(bw / w, bh / h), 0.5, cam.cfg.maxScale) : 1;
    const z = cam.cfg.zoom;
    const k = k0 * lerp(1 / z, 1, prog(t, 0, dur, E.linear));
    const sx = (b.x0 + b.x1) / 2, sy = (b.y0 + b.y1) / 2;
    const f = cam.cfg.focus; // optional: drift the push-in toward a layer point
    const fk = f ? prog(t, 0, dur, E.inOutCubic) * 0.5 : 0;
    const ox = f ? (f[0] - sx) * fk : 0, oy = f ? (f[1] - sy) * fk : 0;
    return { k, tx: bx + bw / 2 - ox * k, ty: by + bh / 2 - oy * k, sx, sy };
  }

  // ---------- public API ----------
  const MX = {
    W, H, ICONS, E,
    template(name, def) { templates[name] = def; },
    templates: () => Object.keys(templates),
    init(b, t) {
      brief = b; timing = t || null;
      W = (b.format && b.format.width) || 1080;
      H = (b.format && b.format.height) || 1920;
      MX.W = W; MX.H = H;
      computeStages();
      theme = Object.assign({ bg: '#05070D', primary: '#00D4FF', accent: '#FF6B00', good: '#3DFFA2', text: '#F4F6FB', muted: '#7C8BA6', grid: true, style: 'neon', ink: '#1D1D24' }, b.theme || {});
      EPIC = theme.style === 'epic'; ARCHIVE = theme.style === 'archive'; CARTOON = theme.style === 'cartoon' || ARCHIVE; INK = theme.ink;
      if (CARTOON) { theme.text = INK; if (!b.theme || !b.theme.muted) theme.muted = '#6B6F80'; }
      theme.fx = Object.assign({ enabled: false, three: true, hook_punch: true, intensity: 1 }, (b.theme && b.theme.fx) || {});
      FX = !!theme.fx.enabled && !ARCHIVE && !EPIC; FXS = null;
      hostLayer = document.createElement('canvas'); hostLayer.width = W; hostLayer.height = H; hctx = hostLayer.getContext('2d');
      canvas = document.getElementById('stage'); canvas.width = W; canvas.height = H; ctx = canvas.getContext('2d');
      layer = document.createElement('canvas'); layer.width = W; layer.height = H; lctx = layer.getContext('2d');
      grain = makeGrain(); paperTex = ARCHIVE ? makePaper() : null;
      return true;
    },
    /** path of frame k (1-based) of a params.seq frame sequence: <dir>/<k padded>.<ext> */
    seqSrc(q, k) { return q.dir.replace(/\/$/, '') + '/' + String(k).padStart(q.pad || 4, '0') + '.' + (q.ext || 'jpg'); },
    /** load every params.src / params.images[] / params.seq image so frames stay synchronous */
    async preload() {
      const srcs = new Set();
      for (const s of brief.scenes) {
        const p = s.params || {};
        if (p.src) srcs.add(p.src);
        (p.images || []).forEach((x) => srcs.add(typeof x === 'string' ? x : x.src));
        if (p.seq && p.seq.dir) for (let k = 1; k <= (p.seq.count | 0); k++) srcs.add(MX.seqSrc(p.seq, k));
      }
      const load = (src, tries = 3) => new Promise((ok, bad) => {
        const im = new Image(); im.onload = () => { IMAGES[src] = im; ok(); };
        im.onerror = () => (tries > 1 ? load(src, tries - 1).then(ok, bad) : bad(new Error('image not found: ' + src)));
        im.src = src.startsWith('/') || src.startsWith('http') ? src : '/' + src;
      });
      const all = [...srcs];  // batches of 16: frame sequences add hundreds of files and the local server drops some
      for (let i = 0; i < all.length; i += 16) await Promise.all(all.slice(i, i + 16).map((src) => load(src)));
      await fxLoad3D(); // theme.fx.three: Three.js backdrop (optional)
      // templates with heavy assets (e.g. three_hanuman loads three.js) declare `async preload(brief)`
      for (const name of new Set(brief.scenes.map((s) => s.template))) {
        if (templates[name] && templates[name].preload) await templates[name].preload(brief);
      }
      return srcs.size;
    },
    durations() {
      return brief.scenes.map((s, i) => (timing && timing.scenes && timing.scenes[i] ? timing.scenes[i].seconds : s.seconds));
    },
    setup(index) {
      const durs = MX.durations();
      const s = brief.scenes[index];
      const tpl = templates[s.template];
      if (!tpl) throw new Error('unknown html template: ' + s.template);
      const start = durs.slice(0, index).reduce((a, b) => a + b, 0);
      const total = durs.reduce((a, b) => a + b, 0);
      const p = Object.assign({}, s.params || {});
      cur = { index, scene: s, start, dur: durs[index], total, tpl, p, state: null };
      cur.words = (timing && timing.scenes && timing.scenes[index] && timing.scenes[index].words) || [];
      cur.cues = (timing && timing.scenes && timing.scenes[index] && timing.scenes[index].cues) || [];
      const hb = Object.assign({ enabled: false, mode: 'corner', side: 'left', skin: '#C68B59', hair: '#22201F', shirt: '#2F6BFF', pants: '#2B2D42' }, brief.host || {});
      cur.host = Object.assign({}, hb, (s.params && s.params.host) || {});
      cur.hostMode = cur.host.enabled ? cur.host.mode : 'off';
      const g = makeG(lctx);
      g.stage = stageFor(cur.hostMode, tpl, cur.host.side);
      cur.state = tpl.init ? tpl.init(g, p, cur.dur) : {};
      cur.camera = null;
      const ccfg = cameraCfg(theme, p, cur.hostMode);
      if (ccfg) {
        if (ccfg.hostScale && !(cur.host.scale > 0)) cur.host.scale = ccfg.hostScale;
        const bounds = ccfg.fill ? measureBounds(tpl, p, cur.state, cur.dur, start, g.stage) : { x0: g.stage.x, y0: g.stage.y, x1: g.stage.x + g.stage.w, y1: g.stage.y + g.stage.h };
        if (bounds) cur.camera = { cfg: ccfg, bounds };
      }
      return { start, dur: cur.dur, total };
    },
    frame(t) {
      const { dur, start, tpl, p, state, index } = cur;
      const gt = start + t;
      background(ctx, gt, index);
      // template draws on transparent layer
      lctx.setTransform(1, 0, 0, 1, 0, 0); lctx.clearRect(0, 0, W, H);
      GT = gt;
      const g = makeG(lctx); g.stage = stageFor(cur.hostMode, tpl, cur.host.side);
      const cam = g.cameraAt(p.cam, t, dur, g.stage);
      g.cam = cam;
      lctx.save();
      const camx = cur.camera ? cameraAt(cur.camera, t, dur) : null;
      if (camx) { lctx.translate(camx.tx, camx.ty); lctx.scale(camx.k, camx.k); lctx.translate(-camx.sx, -camx.sy); }
      else if (p.cam && (Math.abs(cam.zoom - 1) > 0.01 || Math.abs(cam.x - g.stage.cx) > 1 || Math.abs(cam.y - g.stage.cy) > 1)) {
        lctx.beginPath(); lctx.rect(g.stage.x - 45, g.stage.y - 45, g.stage.w + 90, g.stage.h + 90); lctx.clip();
        lctx.translate(g.stage.cx, g.stage.cy); lctx.scale(cam.zoom, cam.zoom); lctx.translate(-cam.x, -cam.y);
      }
      tpl.render(g, t, dur, p, state);
      lctx.restore();
      const wide = W > H;
      const nonFluidCorner = (cur.hostMode === 'corner' || cur.hostMode === 'half') && !tpl.fluid && !camx;
      const targetStage = wide && nonFluidCorner ? stageFor(cur.hostMode, { fluid: true }, cur.host.side) : STAGE_CORNER;
      const shrink = nonFluidCorner ? (wide ? STAGE_CORNER.w / STAGE_FULL.w : STAGE_CORNER.h / STAGE_FULL.h) : 1;
      // host (cartoon presenter) on its own layer
      hctx.setTransform(1, 0, 0, 1, 0, 0); hctx.clearRect(0, 0, W, H);
      if (cur.hostMode !== 'off') {
        const hg = makeG(hctx); let h = cur.host;
        // templates may publish what the presenter should point at (scaled with the stage when shrunk)
        if (state && state.hostTarget && !['wow', 'wave', 'think'].includes(h.pose)) {
          let [ax, ay] = state.hostTarget;
          if (nonFluidCorner) {
            if (wide) { ax = targetStage.cx + (ax - STAGE_FULL.cx) * shrink; ay = targetStage.cy + (ay - STAGE_FULL.cy) * shrink; }
            else { ax = W / 2 + (ax - W / 2) * shrink; ay = STAGE_FULL.y + (ay - STAGE_FULL.y) * shrink; }
          }
          if (camx) { ax = camx.tx + (ax - camx.sx) * camx.k; ay = camx.ty + (ay - camx.sy) * camx.k; }
          h = Object.assign({}, h, { pose: 'point', at: [ax, ay] });
        }
        if (h.points && h.points.length) { const pt = h.points.filter((q) => q[0] <= t).pop(); if (pt) h = Object.assign({}, h, { pose: 'point', at: [pt[1], pt[2]] }); }
        drawHost(hg, t, dur, h, cur.hostMode, cur.words, p);
      }
      // enter / exit transition on the whole layer
      const kin = EPIC ? 1 : ARCHIVE ? prog(t, 0, 0.12, E.outCubic) : CARTOON ? prog(t, 0, 0.4, E.outBack) : prog(t, 0, 0.45, E.outExpo);
      const kout = (ARCHIVE || EPIC) ? 0 : prog(t, dur - (CARTOON ? 0.15 : 0.22), dur, E.inCubic);
      // FX: slow push-in on every scene + opening punch; scene 1 never fades in (frame 0 is already full strength)
      const fo = fxOpener(gt, index), drift = FX ? 1 + 0.03 * theme.fx.intensity * prog(t, 0, dur, E.linear) : 1;
      const sc = EPIC ? 1 : (ARCHIVE ? lerp(1.045, 1, kin) : CARTOON ? lerp(0.92, 1, kin) : lerp(1.06, 1, kin)) * lerp(1, 0.97, kout) * drift * fo.s;
      ctx.save();
      ctx.globalAlpha = (ARCHIVE || EPIC) ? 1 : (FX && index === 0 ? 1 : clamp(CARTOON ? prog(t, 0, 0.2) : kin)) * (1 - kout * 0.85);
      // Jordan-style archive wipe / rope-down / center-split transitions
      const wipe = ARCHIVE && p.wipe ? String(p.wipe) : '';
      const kw = wipe ? prog(t, 0, 0.26, E.outCubic) : 1;
      let ropeY = 0;
      if (wipe === 'left') {
        ctx.beginPath(); ctx.rect(0, 0, W * kw, H); ctx.clip();
        ctx.translate(-(1 - kw) * 110, 0);
      } else if (wipe === 'right') {
        ctx.beginPath(); ctx.rect(W * (1 - kw), 0, W * kw, H); ctx.clip();
        ctx.translate((1 - kw) * 110, 0);
      } else if (wipe === 'down') {
        ctx.beginPath(); ctx.rect(0, 0, W, H * kw); ctx.clip();
        ctx.translate(0, -(1 - kw) * 95);
      } else if (wipe === 'up') {
        ctx.beginPath(); ctx.rect(0, H * (1 - kw), W, H * kw); ctx.clip();
        ctx.translate(0, (1 - kw) * 95);
      } else if (wipe === 'center') {
        ctx.beginPath(); ctx.rect(W * 0.5 * (1 - kw), H * 0.5 * (1 - kw), W * kw, H * kw); ctx.clip();
        const cs = lerp(1.16, 1, kw); ctx.translate(W / 2, H / 2); ctx.scale(cs, cs); ctx.translate(-W / 2, -H / 2);
      } else if (wipe === 'rope') {
        const kr = prog(t, 0, 0.34, E.outBack);
        ropeY = -(1 - kr) * H * 0.55;
        ctx.translate(0, ropeY);
      }
      ctx.translate(fo.dx, fo.dy);
      ctx.translate(W / 2, H / 2); ctx.scale(sc, sc); ctx.translate(-W / 2, -H / 2);
      if (kin < 1 && !CARTOON) { ctx.filter = `blur(${(1 - kin) * 14}px)`; }
      if (shrink !== 1) {
        ctx.save();
        if (wide) { ctx.translate(targetStage.cx, targetStage.cy); ctx.scale(shrink, shrink); ctx.translate(-STAGE_FULL.cx, -STAGE_FULL.cy); }
        else { ctx.translate(W / 2, STAGE_FULL.y); ctx.scale(shrink, shrink); ctx.translate(-W / 2, -STAGE_FULL.y); }
        ctx.drawImage(layer, 0, 0);
        ctx.restore();
      } else ctx.drawImage(layer, 0, 0);
      ctx.filter = 'none';
      ctx.restore();
      // draw leading edge for wipe / hand-drawn boiling ropes for rope-down
      if (wipe && kw < 0.99 && (wipe === 'left' || wipe === 'right' || wipe === 'down' || wipe === 'up')) {
        ctx.save(); ctx.fillStyle = theme.accent || '#D62828';
        if (wipe === 'left') ctx.fillRect(W * kw - 10, 0, 14, H);
        else if (wipe === 'right') ctx.fillRect(W * (1 - kw) - 4, 0, 14, H);
        else if (wipe === 'down') ctx.fillRect(0, H * kw - 10, W, 14);
        else if (wipe === 'up') ctx.fillRect(0, H * (1 - kw) - 4, W, 14);
        ctx.restore();
      } else if (wipe === 'rope' && t < 0.85) {
        const ra = 1 - prog(t, 0.45, 0.85, E.linear);
        const rr = rng(Math.floor(gt * 12) * 19 + 3);
        const endY = Math.max(120, H * 0.27 + ropeY);
        ctx.save(); ctx.strokeStyle = rgba(theme.accent || '#D62828', 0.92 * ra); ctx.lineWidth = 7; ctx.lineCap = 'round';
        [W * 0.24, W * 0.76].forEach((rx) => {
          ctx.beginPath(); ctx.moveTo(rx, 0);
          for (let y = 40; y <= endY; y += 40) ctx.lineTo(rx + (rr() - 0.5) * 6, y);
          ctx.stroke();
          ctx.fillStyle = rgba(theme.accent || '#D62828', 0.95 * ra);
          ctx.beginPath(); ctx.arc(rx, endY, 13, 0, Math.PI * 2); ctx.fill();
        });
        ctx.restore();
      }
      ctx.drawImage(hostLayer, 0, 0); // host stays put across cuts (continuity)
      // light flash on cut
      const fl = 1 - prog(t, 0, 0.18, E.linear);
      if (fl > 0 && index > 0 && !CARTOON && !EPIC) { ctx.fillStyle = rgba(theme.text, 0.10 * fl); ctx.fillRect(0, 0, W, H); }
      if (FX) fxOverlay(ctx, t, gt, index);
      chrome(ctx, gt);
      return true;
    },
    capture(type = 'image/jpeg', q = 0.92) { return canvas.toDataURL(type, q); },
    /** locate scene + local time for a global time (preview player) */
    at(gt) {
      const durs = MX.durations(); let acc = 0;
      for (let i = 0; i < durs.length; i++) { if (gt < acc + durs[i] || i === durs.length - 1) return { index: i, t: Math.min(gt - acc, durs[i] - 1e-3) }; acc += durs[i]; }
      return { index: 0, t: 0 };
    },
  };
  window.MX = MX;
})();
