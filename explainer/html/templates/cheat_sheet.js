/* cheat_sheet — High-contrast Instagram-Save & DM-Share reference card with SAVE badge.
 * params: { title?: "CHEAT SHEET", badge?: "SAVE 📌", rows: [{tag, title, detail, icon?, color?, cue?}] } */
MX.template('cheat_sheet', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const rows = (p.rows || []).slice(0, 5);
    const n = rows.length;
    if (!n) return;

    const palette = g.cartoon ? [T.primary, T.accent, T.good, '#7C3AED', '#0F766E'] : [T.primary, T.accent, T.good, '#A78BFA', '#FFC83D'];
    const wide = g.wide;
    const tight = !wide && S.h < 750;
    const headerH = p.title ? 72 : 14;
    const footerH = tight ? 126 : 86;
    const gap = wide ? 20 : (tight ? 12 : 18);
    const cols = wide && n >= 2 ? 2 : 1;
    const gridRows = Math.ceil(n / cols);
    const colGap = 24;
    const colW = cols === 2 ? (S.w - colGap) / 2 : S.w;
    const rh = Math.min(wide ? 185 : 142, (S.h - headerH - footerH - gap * Math.max(0, gridRows - 1)) / gridRows);

    if (p.title) {
      const kt = g.prog(t, 0, 0.35, E.outCubic);
      g.text(p.title, S.x + 8, S.y + 26, { size: 38, weight: 800, align: 'left', color: T.primary, alpha: kt, maxWidth: S.w - 220 });
    }

    rows.forEach((rw, i) => {
      const colIdx = i % cols;
      const rowIdx = Math.floor(i / cols);
      const cx = cols === 2 ? S.x + colIdx * (colW + colGap) + colW / 2 : S.cx;
      const y = S.y + headerH + rowIdx * (rh + gap);
      const cueK = rw.cue ? g.cueProg(rw.cue, t, 0.35) : 0;
      const k = cueK > 0 ? cueK : g.prog(t, 0.12 + i * 0.22, 0.48 + i * 0.22, E.outBack);
      const col = rw.color || palette[i % palette.length];
      c.save();
      c.translate(cx, y + rh / 2);
      c.scale(k, k);
      g.card(-colW / 2, -rh / 2, colW, rh, { color: col, r: 20, alpha: g.clamp(k), glow: 14 });
      g.rrect(-colW / 2 + 18, -rh / 2 + 18, 128, rh - 36, 14, g.rgba(col, 0.2), col, 2);
      g.text(rw.tag || String(i + 1), -colW / 2 + 82, 2, { size: 24, family: g.MONO, weight: 800, color: col, maxWidth: 114 });
      g.text(rw.title || '', -colW / 2 + 166, -16, { size: wide ? 31 : 34, weight: 800, align: 'left', maxWidth: colW - 238 });
      if (rw.detail) g.text(rw.detail, -colW / 2 + 166, 22, { size: wide ? 23 : 25, weight: 600, align: 'left', color: T.muted, maxWidth: colW - 238 });
      if (rw.icon) g.icon(rw.icon, colW / 2 - 42, 0, 40, col);
      c.restore();
    });

    const ks = g.prog(t, Math.max(0.8, dur * 0.65), Math.max(1.2, dur * 0.65 + 0.35), E.outBack);
    if (ks > 0) {
      const badge = p.badge || 'SAVE THIS 📌';
      const bw = Math.min(S.w, g.measure(badge, 32, 800) + 56);
      const by = S.y + headerH + gridRows * (rh + gap) + 22;
      c.save(); c.translate(S.cx, by); c.scale(ks, ks);
      g.glow(T.accent, 20);
      g.rrect(-bw / 2, -26, bw, 52, 26, T.accent);
      g.noGlow();
      g.text(badge, 0, 2, { size: 30, weight: 800, color: g.cartoon ? '#FFFFFF' : '#05070D' });
      c.restore();
    }
  },
});
