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
  const W = 1080, H = 1920;
  const templates = {};
  const IMAGES = {};
  let canvas, ctx, layer, lctx, grain;
  let brief = null, theme = null, timing = null;
  let cur = null; // {index, scene, start, dur, total, state, tpl}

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
    const fam = family || "'Mukta', 'Archivo', sans-serif";
    return `${weight} ${size}px ${fam}`;
  }
  const MONO = "'IBM Plex Mono', monospace";

  // ---------- drawing helpers (bound to a ctx) ----------
  function makeG(c) {
    const g = {
      ctx: c, W, H, E, clamp, lerp, prog, pulse, stagger, rng, hashStr, rgba, mix, font, MONO,
      theme, brief,
      stage: { x: 90, y: 470, w: 900, h: 910, cx: 540, cy: 925 },
      glow(color, blur) { c.shadowColor = color; c.shadowBlur = blur; },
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
        if (stroke) { c.lineWidth = lw; c.strokeStyle = stroke; c.stroke(); }
      },
      circle(x, y, r, fill, stroke, lw = 3) {
        c.beginPath(); c.arc(x, y, Math.max(0, r), 0, Math.PI * 2);
        if (fill) { c.fillStyle = fill; c.fill(); }
        if (stroke) { c.lineWidth = lw; c.strokeStyle = stroke; c.stroke(); }
      },
      line(x1, y1, x2, y2, color, lw = 3, k = 1) {
        c.beginPath(); c.moveTo(x1, y1); c.lineTo(lerp(x1, x2, k), lerp(y1, y2, k));
        c.strokeStyle = color; c.lineWidth = lw; c.lineCap = 'round'; c.stroke();
      },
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
          const d = sp * E.outCubic(k); const col = r() > 0.5 ? theme.primary : theme.accent;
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
  function background(c, gt, sceneIdx) {
    c.fillStyle = theme.bg; c.fillRect(0, 0, W, H);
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
    const v = c.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75);
    v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.65)');
    c.fillStyle = v; c.fillRect(0, 0, W, H);
  }
  function chrome(c, gt) {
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
      c.fillText(label, 70, 120); c.restore();
    }
  }

  // ---------- public API ----------
  const MX = {
    W, H, ICONS, E,
    template(name, def) { templates[name] = def; },
    templates: () => Object.keys(templates),
    init(b, t) {
      brief = b; timing = t || null;
      theme = Object.assign({ bg: '#05070D', primary: '#00D4FF', accent: '#FF6B00', good: '#3DFFA2', text: '#F4F6FB', muted: '#7C8BA6', grid: true }, b.theme || {});
      canvas = document.getElementById('stage'); ctx = canvas.getContext('2d');
      layer = document.createElement('canvas'); layer.width = W; layer.height = H; lctx = layer.getContext('2d');
      grain = makeGrain();
      return true;
    },
    /** load every params.src / params.images[] image so frames stay synchronous */
    async preload() {
      const srcs = new Set();
      for (const s of brief.scenes) {
        const p = s.params || {};
        if (p.src) srcs.add(p.src);
        (p.images || []).forEach((x) => srcs.add(typeof x === 'string' ? x : x.src));
      }
      await Promise.all([...srcs].map((src) => new Promise((ok, bad) => {
        const im = new Image(); im.onload = () => { IMAGES[src] = im; ok(); };
        im.onerror = () => bad(new Error('image not found: ' + src)); im.src = src.startsWith('/') || src.startsWith('http') ? src : '/' + src;
      })));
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
      const g = makeG(lctx);
      cur.state = tpl.init ? tpl.init(g, p, cur.dur) : {};
      return { start, dur: cur.dur, total };
    },
    frame(t) {
      const { dur, start, tpl, p, state, index } = cur;
      const gt = start + t;
      background(ctx, gt, index);
      // template draws on transparent layer
      lctx.setTransform(1, 0, 0, 1, 0, 0); lctx.clearRect(0, 0, W, H);
      lctx.save(); tpl.render(makeG(lctx), t, dur, p, state); lctx.restore();
      // enter / exit transition on the whole layer
      const kin = prog(t, 0, 0.45, E.outExpo), kout = prog(t, dur - 0.22, dur, E.inCubic);
      const sc = lerp(1.06, 1, kin) * lerp(1, 0.97, kout);
      ctx.save();
      ctx.globalAlpha = kin * (1 - kout * 0.85);
      ctx.translate(W / 2, H / 2); ctx.scale(sc, sc); ctx.translate(-W / 2, -H / 2);
      if (kin < 1) { ctx.filter = `blur(${(1 - kin) * 14}px)`; }
      ctx.drawImage(layer, 0, 0);
      ctx.restore(); ctx.filter = 'none';
      // light flash on cut
      const fl = 1 - prog(t, 0, 0.18, E.linear);
      if (fl > 0 && index > 0) { ctx.fillStyle = rgba(theme.text, 0.10 * fl); ctx.fillRect(0, 0, W, H); }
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
