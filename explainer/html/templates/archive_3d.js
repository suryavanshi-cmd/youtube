/* archive_3d — deterministic 3D perspective & isometric flow-diagram engine for Archive style.
 * Modes:
 *   "cube_core" : rotating 3D shaded AI/System cube with orbiting 3D tool satellites & live data beams.
 *   "flow_3d"   : full multi-stage isometric 3D flow diagram (extruded 3D cards + animated arrows + feedback loop).
 *   "split_3d"  : 3D side-by-side comparison diagram (1-way box vs looping 3D prism).
 * params: { mode: "cube_core"|"flow_3d"|"split_3d", title?: "...", core?: "AI",
 *           nodes?: ["Web", "Code", "Mail", "DB"], steps?: [{ label: "1. Goal", sub: "..." }, ...],
 *           loop?: true, left?: { title, items }, right?: { title, items }, canvas?: "void"|"paper"|"#FFD400" } */
(function () {
  function rot3(p, rx, ry, rz) {
    let [x, y, z] = p;
    const cy = Math.cos(ry), sy = Math.sin(ry);
    [x, z] = [x * cy + z * sy, -x * sy + z * cy];
    const cx = Math.cos(rx), sx = Math.sin(rx);
    [y, z] = [y * cx - z * sx, y * sx + z * cx];
    const cz = Math.cos(rz), sz = Math.sin(rz);
    [x, y] = [x * cz - y * sz, x * sz + y * cz];
    return [x, y, z];
  }
  function proj(p, cx, cy, f = 920) {
    const sc = f / (f + p[2] + 420);
    return [cx + p[0] * sc, cy + p[1] * sc, sc, p[2]];
  }
  function drawExtrudedCard(c, x, y, w, h, d, fill, side, stroke, lw = 4) {
    // 3D isometric extrusion (bottom + right depth faces)
    c.save();
    c.fillStyle = side;
    c.beginPath();
    c.moveTo(x + w, y); c.lineTo(x + w + d, y + d * 0.7); c.lineTo(x + w + d, y + h + d * 0.7); c.lineTo(x + w, y + h);
    c.closePath(); c.fill();
    c.beginPath();
    c.moveTo(x, y + h); c.lineTo(x + d, y + h + d * 0.7); c.lineTo(x + w + d, y + h + d * 0.7); c.lineTo(x + w, y + h);
    c.closePath(); c.fill();
    // front face
    c.fillStyle = fill; c.strokeStyle = stroke; c.lineWidth = lw;
    c.beginPath(); c.roundRect(x, y, w, h, 14); c.fill(); c.stroke();
    c.restore();
  }

  MX.template('archive_3d', {
    fluid: true,
    render(g, t, dur, p) {
      const { ctx: c, stage: S, theme: T, E } = g;
      const mode = p.mode || 'cube_core';
      const ink = g.inkOn(p);
      const dark = ink !== T.ink;
      const accent = p.canvas === 'red' ? '#FFD400' : T.accent;
      const yellow = T.primary || '#FFD400';
      const tq = g.step(t, 24);
      const boil = Math.floor(t * 12);

      if (p.title) {
        const tk = g.prog(tq, 0, 0.25, E.outCubic);
        g.text(p.title, S.cx, S.y + 34, { size: 64, weight: 800, color: dark ? yellow : accent, alpha: tk });
      }

      if (mode === 'orbit_3d') {
        const cx = S.cx, cy = S.cy + 20;
        const r = g.rng(77);
        // subtle 3D parallax starfield
        c.save();
        for (let i = 0; i < 48; i++) {
          const sx = S.x + (r() * S.w + tq * (8 + (i % 4) * 5)) % S.w;
          const sy = S.y + 80 + r() * (S.h - 160);
          c.fillStyle = g.rgba('#FAF6EB', 0.25 + (i % 5) * 0.14);
          c.beginPath(); c.arc(sx, sy, 1.5 + (i % 3), 0, Math.PI * 2); c.fill();
        }
        c.restore();

        // 3D shaded Earth sphere (bottom-left) & Moon sphere (top-right)
        const ex = cx - 190, ey = cy + 170, er = 132;
        const mx = cx + 220, my = cy - 195, mr = 78;
        // orbital transfer ellipse
        c.save(); c.strokeStyle = g.rgba(yellow, 0.55); c.lineWidth = 4; c.setLineDash([12, 10]);
        c.beginPath(); c.moveTo(ex, ey); c.quadraticCurveTo(cx - 80, cy - 210, mx, my); c.stroke();
        c.strokeStyle = g.rgba('#00D4FF', 0.45); c.beginPath(); c.ellipse(ex, ey, er + 58, 52, -0.35, 0, Math.PI * 2); c.stroke();
        c.restore();

        // Earth with atmosphere glow + 3D shading
        const eg = c.createRadialGradient(ex - 42, ey - 42, 16, ex, ey, er);
        eg.addColorStop(0, '#60A5FA'); eg.addColorStop(0.45, '#1D4ED8'); eg.addColorStop(0.88, '#0F172A'); eg.addColorStop(1, '#020617');
        c.save(); c.shadowColor = 'rgba(56,189,248,0.55)'; c.shadowBlur = 32;
        c.fillStyle = eg; c.beginPath(); c.arc(ex, ey, er, 0, Math.PI * 2); c.fill(); c.restore();
        g.text(String(p.bodyA || 'EARTH'), ex, ey + er + 40, { size: 32, weight: 800, color: '#FAF6EB', family: g.MONO });

        // Moon with 3D crater shading
        const mg = c.createRadialGradient(mx - 24, my - 24, 10, mx, my, mr);
        mg.addColorStop(0, '#F8FAFC'); mg.addColorStop(0.55, '#94A3B8'); mg.addColorStop(1, '#1E293B');
        c.fillStyle = mg; c.beginPath(); c.arc(mx, my, mr, 0, Math.PI * 2); c.fill();
        g.text(String(p.bodyB || 'MOON'), mx, my - mr - 32, { size: 32, weight: 800, color: yellow, family: g.MONO });

        // Two 3D cartoon rockets launching & docking mid-orbit!
        const dockK = g.prog(tq, 0.15, dur * 0.72, E.inOutCubic);
        const dockX = g.lerp(ex + 60, mx - 85, dockK), dockY = g.lerp(ey - 80, my + 75, dockK);
        const sep = (1 - g.prog(tq, dur * 0.45, dur * 0.75, E.outBack)) * 120;
        const drawCraft = (x, y, ang, col, label) => {
          c.save(); c.translate(x, y); c.rotate(ang);
          // flame
          const fl = 18 + Math.sin(tq * 30) * 8;
          c.fillStyle = '#FF6B00'; c.beginPath(); c.moveTo(-36, -9); c.lineTo(-36 - fl, 0); c.lineTo(-36, 9); c.closePath(); c.fill();
          // 3D capsule body
          c.fillStyle = col; c.strokeStyle = '#141416'; c.lineWidth = 4;
          c.beginPath(); c.roundRect(-34, -18, 62, 36, 12); c.fill(); c.stroke();
          c.fillStyle = accent; c.beginPath(); c.moveTo(26, -16); c.lineTo(48, 0); c.lineTo(26, 16); c.closePath(); c.fill();
          c.fillStyle = '#00D4FF'; c.beginPath(); c.arc(4, 0, 8, 0, Math.PI * 2); c.fill();
          c.restore();
          if (label) g.text(label, x, y - 46, { size: 28, weight: 800, color: '#FAF6EB', family: g.MONO });
        };
        drawCraft(dockX - sep * 0.6, dockY + sep * 0.3, -0.65, '#FAF6EB', 'LVM3 #1');
        drawCraft(dockX + sep * 0.6, dockY - sep * 0.3, -0.65 + Math.PI, yellow, 'LVM3 #2');
        if (sep < 12) {
          c.save(); c.strokeStyle = yellow; c.lineWidth = 5;
          c.beginPath(); c.arc(dockX, dockY, 44 + Math.sin(tq * 14) * 8, 0, Math.PI * 2); c.stroke(); c.restore();
          g.text('SPACE DOCKED!', dockX, dockY + 68, { size: 36, weight: 800, color: yellow });
        }
        if (p.caption) g.text(String(p.caption), S.cx, S.y + S.h - 24, { size: 40, weight: 700, color: '#FAF6EB' });
        return;
      }

      if (mode === 'cube_core') {
        const cx = S.cx, cy = S.cy + 30;
        const rx = 0.52 + Math.sin(tq * 1.1) * 0.14;
        const ry = tq * 1.15;
        const rz = Math.sin(tq * 0.7) * 0.08;
        const pop = g.prog(tq, 0, 0.45, E.outBack);
        const s = 138 * pop;
        const verts = [[-s, -s, -s], [s, -s, -s], [s, s, -s], [-s, s, -s], [-s, -s, s], [s, -s, s], [s, s, s], [-s, s, s]];
        const rv = verts.map((v) => rot3(v, rx, ry, rz));
        const pv = rv.map((v) => proj(v, cx, cy));
        const faces = [
          { idx: [0, 1, 2, 3], col: yellow },
          { idx: [4, 5, 6, 7], col: accent },
          { idx: [0, 1, 5, 4], col: dark ? '#2A2D38' : '#141416' },
          { idx: [2, 3, 7, 6], col: dark ? '#1E2028' : '#2A2A2E' },
          { idx: [1, 2, 6, 5], col: '#FF6B00' },
          { idx: [0, 3, 7, 4], col: '#1D4ED8' },
        ].map((f) => ({ ...f, z: f.idx.reduce((a, i) => a + rv[i][2], 0) / 4 }))
          .sort((a, b) => b.z - a.z);

        // 3D orbiting tool satellites (back half first, then cube, then front half)
        const nodes = (p.nodes && p.nodes.length ? p.nodes : ['Web', 'Code', 'Mail', 'Files']).slice(0, 6);
        const orb = nodes.map((label, i) => {
          const a = tq * 1.05 + (i / nodes.length) * Math.PI * 2;
          const pt = rot3([Math.cos(a) * 330, Math.sin(a * 2) * 55, Math.sin(a) * 330], 0.35, 0.1, 0);
          return { label, pt, pr: proj(pt, cx, cy), i };
        });

        const drawNode = (nd) => {
          const [nx, ny, sc] = nd.pr;
          const beam = g.prog(tq, 0.25 + nd.i * 0.12, 0.65 + nd.i * 0.12);
          if (beam > 0) {
            c.save();
            c.strokeStyle = g.rgba(dark ? yellow : accent, 0.55 * beam);
            c.lineWidth = 3 * sc; c.setLineDash([10, 8]);
            c.beginPath(); c.moveTo(cx, cy); c.lineTo(nx, ny); c.stroke();
            // moving 3D data pulse packet along the beam
            const pu = (tq * 1.4 + nd.i * 0.27) % 1;
            const px = g.lerp(cx, nx, pu), py = g.lerp(cy, ny, pu);
            c.fillStyle = dark ? '#FAF6EB' : accent;
            c.beginPath(); c.arc(px, py, 8 * sc, 0, Math.PI * 2); c.fill();
            c.restore();
          }
          const bw = 165 * sc, bh = 66 * sc;
          drawExtrudedCard(c, nx - bw / 2, ny - bh / 2, bw, bh, 10 * sc, dark ? '#FAF6EB' : '#141416', accent, ink, 3);
          g.text(nd.label, nx, ny, { size: Math.round(30 * sc), weight: 800, color: dark ? '#141416' : '#FAF6EB' });
        };

        // 3D equatorial orbit ring
        c.save(); c.strokeStyle = g.rgba(ink, 0.25); c.lineWidth = 3;
        c.beginPath();
        for (let i = 0; i <= 64; i++) {
          const a = (i / 64) * Math.PI * 2;
          const pt = rot3([Math.cos(a) * 330, 0, Math.sin(a) * 330], 0.35, 0.1, 0);
          const [rx2, ry2] = proj(pt, cx, cy);
          i ? c.lineTo(rx2, ry2) : c.moveTo(rx2, ry2);
        }
        c.closePath(); c.stroke(); c.restore();

        orb.filter((n) => n.pt[2] >= 0).forEach(drawNode);
        // shaded 3D cube
        faces.forEach((f) => {
          c.save(); c.fillStyle = f.col; c.strokeStyle = dark ? '#FAF6EB' : '#141416'; c.lineWidth = 4; c.lineJoin = 'round';
          c.beginPath();
          f.idx.forEach((vi, k) => (k ? c.lineTo(pv[vi][0], pv[vi][1]) : c.moveTo(pv[vi][0], pv[vi][1])));
          c.closePath(); c.fill(); c.stroke(); c.restore();
        });
        if (p.core) {
          g.text(String(p.core), cx, cy, { size: 54, weight: 800, color: '#FAF6EB', outline: '#141416', outlineWidth: 8 });
        }
        orb.filter((n) => n.pt[2] < 0).forEach(drawNode);
        if (p.caption) {
          g.text(String(p.caption), S.cx, S.y + S.h - 24, { size: 42, weight: 700, color: ink });
        }
        return;
      }

      if (mode === 'flow_3d') {
        const steps = (p.steps || []).slice(0, 5);
        const n = Math.max(1, steps.length);
        const top = S.y + 105, bot = S.y + S.h - 20;
        const gap = 46, ch = Math.min(138, (bot - top - gap * (n - 1)) / n);
        const cw = S.w * 0.74;
        const r = g.rng(boil * 29 + 7);
        const palette = [yellow, '#FAF6EB', '#1D4ED8', accent, '#059669'];

        steps.forEach((st, i) => {
          const ta = 0.1 + i * Math.min(0.55, (dur * 0.55) / n);
          const k = g.prog(tq, ta, ta + 0.3, E.outBack);
          if (k <= 0) return;
          const x = S.cx - cw / 2 + (i % 2 ? 26 : -26) - (1 - k) * 90;
          const y = top + i * (ch + gap);
          const fill = palette[i % palette.length];
          const textCol = (fill === yellow || fill === '#FAF6EB') ? '#141416' : '#FAF6EB';
          const depth = 16;
          drawExtrudedCard(c, x, y, cw, ch, depth, fill, '#141416', '#141416', 4);
          g.text(String(st.label || st), x + cw / 2, y + (st.sub ? ch * 0.37 : ch * 0.5), { size: 42, weight: 800, color: textCol, maxWidth: cw - 40 });
          if (st.sub) {
            g.text(String(st.sub), x + cw / 2, y + ch * 0.72, { size: 28, weight: 600, color: g.rgba(textCol, 0.85), maxWidth: cw - 44 });
          }
          // animated downward connector arrow + moving pulse dot
          if (i < n - 1) {
            const ak = g.prog(tq, ta + 0.2, ta + 0.45);
            if (ak > 0) {
              const ax = S.cx, ay1 = y + ch + depth + 2, ay2 = y + ch + gap - 4;
              const curY = g.lerp(ay1, ay2, ak);
              c.save(); c.strokeStyle = dark ? yellow : accent; c.lineWidth = 6; c.lineCap = 'round';
              c.beginPath(); c.moveTo(ax, ay1); c.lineTo(ax, curY); c.stroke();
              if (ak > 0.85) {
                c.beginPath(); c.moveTo(ax - 14, ay2 - 14); c.lineTo(ax, ay2); c.lineTo(ax + 14, ay2 - 14); c.stroke();
              }
              const pu = (tq * 2.1 + i * 0.3) % 1;
              c.fillStyle = ink; c.beginPath(); c.arc(ax, g.lerp(ay1, ay2, pu), 7, 0, Math.PI * 2); c.fill();
              c.restore();
            }
          }
        });

        // feedback loop arrow on the right side (self-correction loop!)
        if (p.loop && n >= 2) {
          const lk = g.prog(tq, dur * 0.52, dur * 0.78, E.inOutCubic);
          if (lk > 0) {
            const rx = S.cx + cw / 2 + 64;
            const yBot = top + (n - 1) * (ch + gap) + ch * 0.5;
            const yTop = top + ch * 0.5;
            c.save(); c.strokeStyle = dark ? yellow : accent; c.lineWidth = 7; c.lineCap = 'round'; c.setLineDash([14, 10]);
            const midY = g.lerp(yBot, yTop, lk);
            c.beginPath(); c.moveTo(rx - 30, yBot); c.lineTo(rx, yBot); c.lineTo(rx, midY);
            if (lk > 0.92) c.lineTo(rx - 30, yTop);
            c.stroke();
            if (lk > 0.92) {
              c.setLineDash([]); c.beginPath(); c.moveTo(rx - 14, yTop - 14); c.lineTo(rx - 32, yTop); c.lineTo(rx - 14, yTop + 14); c.stroke();
            }
            // boiling LOOP badge
            c.translate(rx + 28 + (r() - 0.5) * 2, (yTop + yBot) / 2); c.rotate(-Math.PI / 2);
            g.text(String(p.loopLabel || 'RETRY LOOP'), 0, 0, { size: 28, weight: 800, color: dark ? yellow : accent, family: g.MONO });
            c.restore();
          }
        }
        return;
      }

      // split_3d: side-by-side 3D comparison diagram
      const L = p.left || { title: 'Chatbot', items: ['Prompt', '1 Reply', 'Stop'] };
      const R = p.right || { title: 'AI Agent', items: ['Think', 'Use Tools', 'Check & Fix'] };
      const bw = S.w * 0.43, bh = S.h * 0.72, y0 = S.y + 130;
      const kl = g.prog(tq, 0.08, 0.36, E.outBack);
      const kr = g.prog(tq, 0.32, 0.62, E.outBack);
      const lx = S.x + 12, rx = S.x + S.w - bw - 24;

      if (kl > 0) {
        c.save(); c.translate(lx + bw / 2, y0 + bh / 2); c.scale(kl, kl); c.translate(-(lx + bw / 2), -(y0 + bh / 2));
        drawExtrudedCard(c, lx, y0, bw, bh, 16, '#FAF6EB', '#5C5B57', '#141416', 4);
        g.text(L.title, lx + bw / 2, y0 + 64, { size: 44, weight: 800, color: '#5C5B57' });
        (L.items || []).forEach((it, i) => {
          const iy = y0 + 165 + i * 140;
          c.fillStyle = '#EAE5D9'; c.strokeStyle = '#141416'; c.lineWidth = 3;
          c.beginPath(); c.roundRect(lx + 24, iy - 38, bw - 48, 76, 12); c.fill(); c.stroke();
          g.text(String(it), lx + bw / 2, iy, { size: 34, weight: 700, color: '#141416' });
          if (i < (L.items || []).length - 1) {
            c.strokeStyle = '#5C5B57'; c.lineWidth = 4; c.beginPath(); c.moveTo(lx + bw / 2, iy + 40); c.lineTo(lx + bw / 2, iy + 96); c.stroke();
          }
        });
        c.restore();
      }
      if (kr > 0) {
        const bob = Math.sin(tq * 5) * 6;
        c.save(); c.translate(rx + bw / 2, y0 + bh / 2 + bob); c.scale(kr, kr); c.translate(-(rx + bw / 2), -(y0 + bh / 2));
        drawExtrudedCard(c, rx, y0, bw, bh, 20, yellow, accent, '#141416', 5);
        g.text(R.title, rx + bw / 2, y0 + 64, { size: 46, weight: 800, color: '#141416' });
        (R.items || []).forEach((it, i) => {
          const iy = y0 + 165 + i * 140;
          const active = Math.floor(tq * 2.2) % (R.items || []).length === i;
          c.fillStyle = active ? accent : '#141416'; c.strokeStyle = '#141416'; c.lineWidth = 3;
          c.beginPath(); c.roundRect(rx + 24, iy - 38, bw - 48, 76, 12); c.fill(); c.stroke();
          g.text(String(it), rx + bw / 2, iy, { size: 34, weight: 800, color: '#FAF6EB' });
          if (i < (R.items || []).length - 1) {
            c.strokeStyle = '#141416'; c.lineWidth = 5; c.beginPath(); c.moveTo(rx + bw / 2, iy + 40); c.lineTo(rx + bw / 2, iy + 96); c.stroke();
          }
        });
        // orbiting highlight dot around the Agent card
        const per = (tq * 0.7) % 1;
        const ox = rx + (per < 0.25 ? (per * 4) * bw : per < 0.5 ? bw : per < 0.75 ? (1 - (per - 0.5) * 4) * bw : 0);
        const oy = y0 + (per < 0.25 ? 0 : per < 0.5 ? ((per - 0.25) * 4) * bh : per < 0.75 ? bh : (1 - (per - 0.75) * 4) * bh);
        c.fillStyle = accent; c.beginPath(); c.arc(ox, oy, 12, 0, Math.PI * 2); c.fill();
        c.restore();
      }
      // VS badge in the middle
      const vk = g.prog(tq, 0.22, 0.45, E.outBack);
      if (vk > 0) {
        c.save(); c.translate(S.cx, y0 + bh / 2); c.scale(vk, vk);
        c.fillStyle = accent; c.strokeStyle = '#141416'; c.lineWidth = 5;
        c.beginPath(); c.arc(0, 0, 44, 0, Math.PI * 2); c.fill(); c.stroke();
        g.text('VS', 0, 2, { size: 36, weight: 800, color: '#FAF6EB' });
        c.restore();
      }
    },
  });
})();
