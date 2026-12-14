/* image_seq — plays a pre-rendered frame sequence (e.g. a Codex/Blender render or AI frames), full-bleed.
 * params: { seq: { dir: "explainers/<id>/assets/clip", count: 210, ext: "jpg", pad: 4, fps: 30 },
 *           label?: "...", credit?: "..." }
 * Frame k (1-based) is <dir>/<k zero-padded>.<ext>. Holds the last frame if the scene runs longer.
 * Pure function of t: frame = clamp(floor(t * fps) + 1, 1, count). */
MX.template('image_seq', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T } = g;
    const q = p.seq || {};
    const n = Math.max(1, q.count | 0), fps = q.fps || 30;
    const k = Math.min(n, Math.max(1, Math.floor(t * fps) + 1));
    const im = g.img(MX.seqSrc(q, k));
    const W = c.canvas.width, H = c.canvas.height;
    if (im) {
      const sc = Math.max(W / im.width, H / im.height);
      const iw = im.width * sc, ih = im.height * sc;
      c.drawImage(im, (W - iw) / 2, (H - ih) / 2, iw, ih);
    } else {
      g.text('frames: ' + (q.dir || '?'), S.cx, S.cy, { size: 30, family: g.MONO, color: T.muted });
    }
    if (p.credit) g.text(p.credit, S.x + S.w, S.y + S.h - 20, { size: 22, weight: 600, align: 'right', color: g.rgba(T.text, 0.8) });
    if (p.label) g.text(p.label, S.cx, S.y + S.h - 90, { size: 58, weight: 800, alpha: g.prog(t, 0.4, 0.8), maxWidth: S.w, glow: 14 });
  },
});
