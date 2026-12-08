/* image_kenburns — a licensed/owned image with slow pan-zoom, framed, optional label.
 * params: { src: "explainers/<id>/assets/photo.jpg", label?: "...", credit?: "Photo: ...", zoom?: [1.0,1.15], pan?: [-0.03,0.03] } */
MX.template('image_kenburns', {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const im = g.img(p.src);
    const x = S.x - 30, y = S.y, w = S.w + 60, h = S.h - (p.label ? 130 : 20);
    const k = g.prog(t, 0, 0.5, E.outCubic);
    g.card(x - 8, y - 8, w + 16, h + 16, { color: T.primary, r: 30, alpha: k });
    c.save(); c.beginPath(); c.roundRect(x, y, w, h, 24); c.clip();
    if (im) {
      const u = g.prog(t, 0, dur, E.linear); const [z0, z1] = p.zoom || [1.0, 1.15]; const [p0, p1] = p.pan || [-0.03, 0.03];
      const z = g.lerp(z0, z1, u); const sc = Math.max(w / im.width, h / im.height) * z;
      const iw = im.width * sc, ih = im.height * sc;
      c.globalAlpha = k; c.drawImage(im, x + (w - iw) / 2 + g.lerp(p0, p1, u) * w, y + (h - ih) / 2, iw, ih);
    } else { g.rrect(x, y, w, h, 24, g.rgba(T.muted, 0.2)); g.text('image: ' + (p.src || '?'), S.cx, S.cy, { size: 30, family: g.MONO, color: T.muted }); }
    const v = c.createLinearGradient(0, y + h * 0.6, 0, y + h); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.6)');
    c.fillStyle = v; c.fillRect(x, y, w, h); c.restore();
    if (p.credit) g.text(p.credit, x + w - 20, y + h - 26, { size: 22, weight: 600, align: 'right', color: g.rgba(T.text, 0.8) });
    if (p.label) g.text(p.label, S.cx, y + h + 75, { size: 58, weight: 800, alpha: g.prog(t, 0.4, 0.8), maxWidth: S.w, glow: 14 });
  },
});
