/* memory_shelves — where data lives, as a kitchen: डबा on the counter (cache) → कपाट (RAM) → गोडाऊन (SSD).
 * The closer it is, the faster the chef gets it. A hand/arrow fetches from each in turn.
 * params: { items?: [{name:"कॅशे", what:"ओट्यावरचा डबा", time:"क्षणात", icon:"bolt"}, ...] } */
MX.template('memory_shelves', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const items = p.items || [
      { name: 'कॅशे', what: 'ओट्यावरचा डबा', time: 'क्षणात', icon: 'bolt' },
      { name: 'रॅम', what: 'स्वयंपाकघरातलं कपाट', time: 'थोडा वेळ', icon: 'clock' },
      { name: 'एसएसडी', what: 'बाहेरचं गोडाऊन', time: 'खूप वेळ', icon: 'database' },
    ];
    const cols = ['#1FAA59', '#F59E0B', '#EF4444'];
    const rh = (S.h - 40) / items.length;
    const slot = (dur - 0.8) / items.length;
    items.forEach((it, i) => {
      const y = S.y + 20 + i * rh, a = 0.3 + i * slot;
      const k = g.prog(t, a, a + 0.4, E.outBack), on = t >= a && t < a + slot;
      const w = S.w * (0.55 + i * 0.2); // further = bigger but slower
      c.save(); c.globalAlpha *= g.clamp(k * 1.2); c.translate((1 - g.clamp(k)) * 200, 0);
      g.card(S.x, y, S.w, rh - 24, { color: cols[i], fill: on ? g.tint(cols[i], 0.3) : undefined });
      // object drawing
      const ox = S.x + 90, oy = y + (rh - 24) / 2;
      if (i === 0) { g.sketchRect(ox - 50, oy - 30, 100, 70, 16, '#E5E7EB', g.ink, 5); g.sketchRect(ox - 56, oy - 44, 112, 20, 8, '#9CA3AF', g.ink, 4); }
      if (i === 1) { g.sketchRect(ox - 50, oy - 60, 100, 120, 8, '#D6A86A', g.ink, 5); g.line(ox, oy - 60, ox, oy + 60, g.ink, 4); g.circle(ox - 10, oy, 5, g.ink); g.circle(ox + 10, oy, 5, g.ink); }
      if (i === 2) { g.sketchPath([[ox - 62, oy - 10], [ox, oy - 62], [ox + 62, oy - 10]], false, g.ink, 5, '#B91C1C'); g.sketchRect(ox - 52, oy - 10, 104, 70, 4, '#F3E8D2', g.ink, 5); g.sketchRect(ox - 18, oy + 20, 36, 40, 4, '#8B5A2B', g.ink, 4); }
      g.text(it.name, S.x + 180, oy - 26, { size: 52, weight: 800, align: 'left', color: cols[i] });
      g.text(it.what, S.x + 180, oy + 30, { size: 38, weight: 700, align: 'left', color: g.rgba(g.ink, 0.75), maxWidth: S.w - 420 });
      g.icon(it.icon || 'clock', S.x + S.w - 220, oy, 50, g.ink);
      g.text(it.time, S.x + S.w - 30, oy, { size: 44, weight: 800, align: 'right', family: g.HAND });
      c.restore();
    });
    // fetch arrow travelling to the active row
    const idx = Math.min(items.length - 1, Math.max(0, Math.floor((t - 0.3) / slot)));
    const u = g.clamp(((t - 0.3) % slot) / (slot * (0.35 + idx * 0.3)));
    const ty = S.y + 20 + idx * rh + (rh - 24) / 2;
    if (t > 0.5) { c.save(); c.globalAlpha *= 0.9; g.arrow(S.x + S.w + 30, ty - 60, S.x + S.w + 30 - 0, ty, '#D2322A', 6, u, 18); c.restore(); }
  },
});
