/* system_arch — ByteByteGo-style color-coded system architecture with live request packets & cache hit/miss.
 * params: { load?: "10k req/s", legend?: true, nodes: [{id, icon, label, sub?, role?: "client"|"gateway"|"cache"|"compute"|"db", cue?}],
 *           branch?: {from: 1, label: "KV CACHE", hit: "HIT 90%", miss: "MISS"} } */
MX.template('system_arch', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const ROLE = {
      client: '#2F6BFF',
      gateway: '#FF7A1A',
      cache: '#FF3B5C',
      compute: g.cartoon ? '#7C3AED' : (T.primary || '#00D4FF'),
      db: T.good || '#1FAA59',
    };
    const nodes = (p.nodes || []).slice(0, 5);
    const n = nodes.length;
    if (!n) return;

    // Top live load pill
    if (p.load) {
      const kl = g.prog(t, 0.05, 0.45, E.outBack);
      const pw = Math.min(S.w, g.measure(p.load, 28, 700, g.MONO) + 64);
      c.save(); c.translate(S.cx, S.y + 24); c.scale(kl, kl);
      g.rrect(-pw / 2, -22, pw, 44, 22, g.rgba(T.accent, 0.18), T.accent, 2.5);
      g.text(p.load, 0, 1, { size: 26, family: g.MONO, weight: 700, color: T.accent });
      c.restore();
    }

    const wide = g.wide;
    const hasBranch = Boolean(p.branch);
    if (wide) {
      const rowY = hasBranch ? S.y + S.h * 0.36 : S.cy + (p.load ? 20 : 0);
      const arrowGap = 54;
      const bw = Math.min(350, (S.w - arrowGap * Math.max(0, n - 1)) / n);
      const bh = Math.min(180, S.h * 0.32);
      const totalW = n * bw + Math.max(0, n - 1) * arrowGap;
      const x0 = S.cx - totalW / 2 + bw / 2;
      const nodeX = (i) => x0 + i * (bw + arrowGap);

      for (let i = 0; i < n - 1; i++) {
        const x1 = nodeX(i) + bw / 2 + 6, x2 = nodeX(i + 1) - bw / 2 - 6;
        const k = g.prog(t, 0.2 + i * 0.25, 0.55 + i * 0.25, E.inOutCubic);
        g.arrow(x1, rowY, x2, rowY, g.rgba(T.muted, 0.85), 4, k, 14);
        if (k >= 1) {
          const col = ROLE[nodes[i + 1].role] || T.primary;
          for (let j = 0; j < 2; j++) {
            const u = (t * 1.15 + j * 0.5 + i * 0.19) % 1;
            c.save(); g.glow(col, 18); g.circle(g.lerp(x1, x2, u), rowY, 8, col); c.restore();
          }
        }
      }
      if (hasBranch && n >= 2) {
        const bi = Math.min(n - 1, Math.max(0, p.branch.from ?? 1));
        const bx = nodeX(bi), by = rowY + bh / 2 + 128;
        const cw = Math.min(320, bw), ch = 128;
        const kb = g.cueProg(p.branch.cue || 'cache', t) || g.prog(t, 0.65, 1.1, E.outBack);
        g.arrow(bx, rowY + bh / 2 + 6, bx, by - ch / 2 - 6, ROLE.cache, 4, kb, 14);
        c.save(); c.translate(bx, by); c.scale(kb, kb);
        g.card(-cw / 2, -ch / 2, cw, ch, { color: ROLE.cache, r: 20, glow: 22 });
        g.icon(p.branch.icon || 'database', 0, -28, 40, ROLE.cache);
        g.text(p.branch.label || 'CACHE', 0, 14, { size: 24, weight: 800, family: g.MONO, maxWidth: cw - 24 });
        if (p.branch.hit) g.text(p.branch.hit, 0, 42, { size: 20, weight: 700, color: T.good, family: g.MONO, maxWidth: cw - 24 });
        c.restore();
      }
      nodes.forEach((nd, i) => {
        const x = nodeX(i);
        const k = g.prog(t, 0.08 + i * 0.22, 0.45 + i * 0.22, E.outBack);
        const col = nd.color || ROLE[nd.role] || T.primary;
        const cf = nd.cue ? g.cueFlash(nd.cue, t, 0.55) : 0;
        const pulse = cf > 0 ? 1 + 0.055 * cf : 1;
        c.save(); c.translate(x, rowY); c.scale(k * pulse, k * pulse);
        g.card(-bw / 2, -bh / 2, bw, bh, { color: col, alpha: g.clamp(k), glow: 18 + cf * 32, lw: cf > 0 ? 5 : 3 });
        g.icon(nd.icon || 'chip', 0, -bh * 0.22, 46, col);
        g.text(nd.label || '', 0, 14, { size: 28, weight: 800, maxWidth: bw - 28 });
        if (nd.sub) g.text(nd.sub, 0, 48, { size: 21, weight: 600, color: T.muted, maxWidth: bw - 28 });
        c.restore();
      });
      return;
    }

    const compact = !wide && S.h < 750;
    const topY = S.y + (p.load ? (compact ? 110 : 148) : (compact ? 42 : 54));
    const botY = S.y + S.h - (compact ? 124 : 46);
    const mainX = hasBranch ? S.x + S.w * 0.36 : S.cx;
    const bw = hasBranch ? Math.min(480, S.w * 0.62) : Math.min(620, S.w - 40);
    const gapY = n > 1 ? (botY - topY) / (n - 1) : 0;
    const bh = Math.min(compact ? 100 : 124, Math.max(76, gapY * 0.62));

    // Connections + streaming packets
    for (let i = 0; i < n - 1; i++) {
      const y1 = topY + i * gapY + bh / 2 + 6;
      const y2 = topY + (i + 1) * gapY - bh / 2 - 6;
      const k = g.prog(t, 0.2 + i * 0.25, 0.55 + i * 0.25, E.inOutCubic);
      g.arrow(mainX, y1, mainX, y2, g.rgba(T.muted, 0.85), 4, k, 15);
      if (k >= 1) {
        const col = ROLE[nodes[i + 1].role] || T.primary;
        for (let j = 0; j < 2; j++) {
          const u = (t * 1.15 + j * 0.5 + i * 0.19) % 1;
          c.save(); g.glow(col, 18);
          g.circle(mainX, g.lerp(y1, y2, u), 9, col);
          c.restore();
        }
      }
    }

    // Optional side branch (e.g. KV Cache / CDN hit sidecar)
    if (hasBranch && n >= 2) {
      const bi = Math.min(n - 1, Math.max(0, p.branch.from ?? 1));
      const by = topY + bi * gapY;
      const bx = S.x + S.w * 0.82;
      const cw = Math.min(260, S.w * 0.3);
      const kb = g.cueProg(p.branch.cue || 'cache', t) || g.prog(t, 0.65, 1.1, E.outBack);
      g.arrow(mainX + bw / 2 + 6, by, bx - cw / 2 - 6, by, ROLE.cache, 4, kb, 14);
      c.save(); c.translate(bx, by); c.scale(kb, kb);
      g.card(-cw / 2, -bh * 0.56, cw, bh * 1.12, { color: ROLE.cache, r: 20, glow: 22 });
      g.icon(p.branch.icon || 'database', 0, -28, 42, ROLE.cache);
      g.text(p.branch.label || 'CACHE', 0, 14, { size: 24, weight: 800, family: g.MONO, maxWidth: cw - 20 });
      if (p.branch.hit) g.text(p.branch.hit, 0, 42, { size: 20, weight: 700, color: T.good, family: g.MONO, maxWidth: cw - 20 });
      c.restore();
    }

    // Nodes
    nodes.forEach((nd, i) => {
      const y = topY + i * gapY;
      const k = g.prog(t, 0.08 + i * 0.22, 0.45 + i * 0.22, E.outBack);
      const col = nd.color || ROLE[nd.role] || T.primary;
      const cf = nd.cue ? g.cueFlash(nd.cue, t, 0.55) : 0;
      const pulse = cf > 0 ? 1 + 0.055 * cf : 1;
      c.save(); c.translate(mainX, y); c.scale(k * pulse, k * pulse);
      g.card(-bw / 2, -bh / 2, bw, bh, { color: col, alpha: g.clamp(k), glow: 18 + cf * 32, lw: cf > 0 ? 5 : 3 });
      g.icon(nd.icon || 'chip', -bw / 2 + 54, 0, Math.min(54, bh * 0.52), col);
      const tx = -bw / 2 + 102;
      if (nd.sub) {
        g.text(nd.label || '', tx, -16, { size: 34, weight: 800, align: 'left', maxWidth: bw - 122 });
        g.text(nd.sub, tx, 22, { size: 24, weight: 600, align: 'left', color: T.muted, maxWidth: bw - 122 });
      } else {
        g.text(nd.label || '', tx, 0, { size: 36, weight: 800, align: 'left', maxWidth: bw - 122 });
      }
      c.restore();
    });
  },
});
