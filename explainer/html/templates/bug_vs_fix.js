/* bug_vs_fix — Fireship/NeetCode-style failure/error shock card flipping into the clean fix.
 * params: { bad: {title, code?, stat?}, good: {title, code?, stat?}, fix_at?: 0.45, fix_cue?: "fix", shake?: true } */
MX.template('bug_vs_fix', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const bad = p.bad || {};
    const good = p.good || {};
    const ERR = '#FF3B5C';
    const cueK = p.fix_cue ? g.cueProg(p.fix_cue, t, 0.45) : 0;
    const fixT = (p.fix_at ?? 0.45) * dur;
    const kFix = cueK > 0 ? cueK : g.prog(t, fixT, fixT + 0.45, E.outBack);

    const tight = !g.wide && S.h < 750;
    const wideSplit = g.wide;
    const avail = tight ? S.h - 96 : S.h;
    const gap = wideSplit ? 36 : (tight ? 40 : 60);
    const cw = wideSplit ? (S.w - gap) / 2 : S.w;
    const ch = wideSplit ? Math.min(480, S.h - 40) : (avail - gap) / 2;
    const bxBad = wideSplit ? S.x + cw / 2 : S.cx;
    const bxGood = wideSplit ? S.x + cw + gap + cw / 2 : S.cx;
    const byBad = wideSplit ? S.cy : S.y + ch / 2;
    const byGood = wideSplit ? S.cy : S.y + ch + gap + ch / 2;

    // Bad / Naive Bottleneck card with deterministic jitter before fix
    const kb = g.prog(t, 0, 0.35, E.outBack);
    const shakeAmp = p.shake !== false && t < fixT + 0.3 ? Math.sin(t * 58) * 7 * (1 - g.clamp(t / (fixT + 0.3)) * 0.4) : 0;
    c.save();
    c.translate(bxBad + shakeAmp, byBad);
    c.scale(kb, kb);
    g.card(-cw / 2, -ch / 2, cw, ch, { color: ERR, r: 24, glow: 24 });
    g.circle(-cw / 2 + 56, -ch / 2 + 56, 26, ERR);
    g.icon('cross', -cw / 2 + 56, -ch / 2 + 56, 28, '#FFFFFF');
    g.text(bad.title || 'SLOW / CRASH', -cw / 2 + 102, -ch / 2 + 56, { size: wideSplit ? 34 : 38, weight: 800, align: 'left', color: ERR, maxWidth: cw - 130 });
    if (bad.code) {
      g.rrect(-cw / 2 + 28, -42, cw - 56, 86, 14, g.rgba(ERR, 0.14), g.rgba(ERR, 0.45), 2);
      g.text(bad.code, 0, 2, { size: wideSplit ? 25 : 30, family: g.MONO, weight: 700, maxWidth: cw - 92 });
    }
    if (bad.stat) {
      g.text(bad.stat, 0, ch / 2 - 44, { size: wideSplit ? 34 : 38, weight: 800, color: ERR, maxWidth: cw - 60 });
    }
    c.restore();

    // Good / Clean Fix card + spark burst
    if (kFix > 0) {
      c.save();
      c.translate(bxGood, byGood);
      c.scale(kFix, kFix);
      g.card(-cw / 2, -ch / 2, cw, ch, { color: T.good, r: 24, glow: 28 });
      g.circle(-cw / 2 + 56, -ch / 2 + 56, 26, T.good);
      g.icon('check', -cw / 2 + 56, -ch / 2 + 56, 28, g.cartoon ? '#FFFFFF' : '#05070D');
      g.text(good.title || 'OPTIMIZED FIX', -cw / 2 + 102, -ch / 2 + 56, { size: wideSplit ? 34 : 38, weight: 800, align: 'left', color: T.good, maxWidth: cw - 130 });
      if (good.code) {
        g.rrect(-cw / 2 + 28, -42, cw - 56, 86, 14, g.rgba(T.good, 0.14), g.rgba(T.good, 0.55), 2);
        g.text(good.code, 0, 2, { size: wideSplit ? 25 : 30, family: g.MONO, weight: 700, maxWidth: cw - 92 });
      }
      if (good.stat) {
        g.text(good.stat, 0, ch / 2 - 44, { size: wideSplit ? 36 : 40, weight: 800, color: T.good, maxWidth: cw - 60 });
      }
      c.restore();
      const burstT = p.fix_cue && g.cue(p.fix_cue) ? g.cue(p.fix_cue).t : fixT;
      g.burst(42, bxGood, byGood, t, burstT, { n: 28, speed: 460 });
    }
  },
});
