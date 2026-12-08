/* spec_card — one chip, big and clear: name, maker, rank badge, and 3-5 facts that pop in one by one.
 * The presenter automatically points at each fact as it appears (hostTarget).
 * params: { name: "थ्रेडरिपर प्रो 9995WX", maker: "एएमडी", kind: "cpu"|"gpu"|"ai", badge?: "नंबर 1",
 *           stats: [{icon:"users", label:"कोअर्स", value:"96"}], color?: "#hex" } */
MX.template('spec_card', {
  fluid: true,
  init() { return {}; },
  render(g, t, dur, p, st) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const col = p.color || (p.kind === 'gpu' ? '#1FAA59' : p.kind === 'ai' ? '#8B5CF6' : T.primary);
    const stats = (p.stats || []).slice(0, 5);
    // chip drawing (top-left), name on the right
    const k = g.prog(t, 0, 0.5, E.outBack);
    const cx = S.x + 130, cy = S.y + 120, cs = 200;
    c.save(); c.translate(cx, cy); c.scale(k, k); c.rotate(Math.sin(t * 1.4) * 0.03);
    for (let i = 0; i < 6; i++) for (const sd of [-1, 1]) { g.rrect(-cs / 2 + 22 + i * 30, sd * (cs / 2 + 4) - 10, 14, 20, 3, '#B8C0CC', g.ink, 2); g.rrect(sd * (cs / 2 + 4) - 10, -cs / 2 + 22 + i * 30, 20, 14, 3, '#B8C0CC', g.ink, 2); }
    g.sketchRect(-cs / 2, -cs / 2, cs, cs, 22, g.tint(col, 0.35), g.ink, 6);
    g.sketchRect(-cs / 2 + 30, -cs / 2 + 30, cs - 60, cs - 60, 12, '#FFFFFF', g.ink, 4);
    g.icon(p.kind === 'gpu' ? 'video' : p.kind === 'ai' ? 'brain' : 'chip', 0, 0, 80, col);
    c.restore();
    const nx = S.x + 270;
    g.text(p.maker || '', nx, S.y + 60, { size: 40, weight: 700, align: 'left', color: g.rgba(g.ink, 0.65), alpha: g.prog(t, 0.2, 0.5) });
    const nameLines = g.wrap(p.name || '', S.x + S.w - nx, 60, 800);
    nameLines.slice(0, 2).forEach((ln, i) => g.text(ln, nx, S.y + 120 + i * 66, { size: 60, weight: 800, align: 'left', alpha: g.prog(t, 0.3, 0.7), maxWidth: S.x + S.w - nx }));
    if (p.badge) {
      const kb = g.prog(t, 0.6, 1.0, E.outElastic), bx = S.x + S.w - 70, by = S.y + 10;
      c.save(); c.translate(bx, by); c.scale(kb, kb); c.rotate(0.18);
      g.sketchCircle(0, 0, 62, '#FFC83D', g.ink, 5); g.text(p.badge, 0, 4, { size: 30, weight: 800, maxWidth: 104 }); c.restore();
    }
    // facts
    const y0 = S.y + 270, rh = Math.min(118, (S.y + S.h - y0) / Math.max(1, stats.length));
    const t0 = 0.9, slot = Math.max(0.6, (dur - t0 - 0.8) / Math.max(1, stats.length));
    let active = -1;
    stats.forEach((s, i) => {
      const a = t0 + i * slot, kk = g.prog(t, a, a + 0.4, E.outBack); if (t >= a) active = i;
      const y = y0 + i * rh, on = active === i;
      c.save(); c.translate((1 - g.clamp(kk)) * 260, 0); c.globalAlpha *= g.clamp(kk);
      g.card(S.x, y, S.w, rh - 18, { color: on ? T.accent : col, fill: on ? g.tint('#FFC83D', 0.45) : undefined });
      g.icon(s.icon || 'star', S.x + 60, y + (rh - 18) / 2, 56, g.ink);
      g.text(s.label || '', S.x + 115, y + (rh - 18) / 2, { size: 42, weight: 700, align: 'left', maxWidth: S.w * 0.45 });
      g.text(s.value || '', S.x + S.w - 30, y + (rh - 18) / 2, { size: 56, weight: 800, align: 'right', color: on ? '#C2410C' : g.ink, maxWidth: S.w * 0.42 });
      c.restore();
    });
    st.hostTarget = active >= 0 ? [S.x + S.w - 120, y0 + active * rh + (rh - 18) / 2] : [S.x + S.w - 120, S.y + 120];
  },
});
