/* flow_chain — pipeline of 2-5 nodes, arrows draw, data packets stream through.
 * params: { nodes: [{icon:"database", label:"SSD"}], direction?: "vertical"|"horizontal", packet_color?: "#hex" } */
MX.template('flow_chain', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const nodes = (p.nodes || []).slice(0, 5); const n = nodes.length; if (!n) return;
    const vert = (p.direction || 'vertical') === 'vertical';
    const pos = nodes.map((_, i) => {
      const f = n === 1 ? 0.5 : i / (n - 1);
      return vert ? [S.cx + (i % 2 ? 140 : -140) * (n > 3 ? 1 : 0), S.y + 90 + f * (S.h - 180)] : [S.x + 110 + f * (S.w - 220), S.cy];
    });
    const bw = vert ? 520 : Math.min(200, (S.w - 40) / n), bh = vert ? Math.min(150, (S.h - 60) / n - 30) : 260;
    // links
    for (let i = 0; i < n - 1; i++) {
      const [x1, y1] = pos[i], [x2, y2] = pos[i + 1];
      const k = g.prog(t, 0.3 + i * 0.35, 0.7 + i * 0.35, E.inOutCubic);
      const off = vert ? bh / 2 + 8 : bw / 2 + 8;
      const ax = vert ? x1 : x1 + off, ay = vert ? y1 + off : y1, bx = vert ? x2 : x2 - off, by = vert ? y2 - off : y2;
      g.arrow(ax, ay, bx, by, g.rgba(T.muted, 0.8), 5, k);
      // packets
      if (k >= 1) for (let j = 0; j < 3; j++) {
        const u = ((t * 0.9 + j / 3 + i * 0.13) % 1);
        c.save(); g.glow(p.packet_color || T.accent, 24);
        g.circle(g.lerp(ax, bx, u), g.lerp(ay, by, u), 10, p.packet_color || T.accent); c.restore();
      }
    }
    // nodes
    nodes.forEach((nd, i) => {
      const [x, y] = pos[i];
      const k = g.prog(t, 0.1 + i * 0.35, 0.5 + i * 0.35, E.outBack);
      const cf = nd.cue ? g.cueFlash(nd.cue, t, 0.5) : 0;
      const live = Math.max(cf, g.pulse((t * 0.9 + i * 0.13) % 1, 0.98, 0.1));
      const col = nd.color || (i === n - 1 ? T.good : T.primary);
      c.save(); c.translate(x, y); c.scale(k * (1 + cf * 0.06), k * (1 + cf * 0.06));
      g.card(-bw / 2, -bh / 2, bw, bh, { color: col, alpha: g.clamp(k), glow: 18 + live * 30 });
      if (vert) {
        g.icon(nd.icon || 'gear', -bw / 2 + bh * 0.55, 0, bh * 0.55, col);
        g.text(nd.label || '', bh * 0.35, 0, { size: Math.min(56, bh * 0.38), weight: 700, maxWidth: bw - bh * 1.2 });
      } else {
        g.icon(nd.icon || 'gear', 0, -40, 90, col);
        g.text(nd.label || '', 0, 70, { size: 40, weight: 700, maxWidth: bw - 20 });
      }
      c.restore();
    });
  },
});
