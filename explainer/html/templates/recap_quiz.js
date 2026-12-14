/* recap_quiz — end-of-lesson retrieval quiz: questions appear one by one, each answer is revealed
 * after a short think gap; a closing prompt asks viewers to explain in comments.
 * params: { title?: "३ प्रश्नांची उजळणी", items: [{q: "...", a: "..."}], prompt?: "Comment मध्ये ..." } */
MX.template('recap_quiz', {
  fluid: true,
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const items = (p.items || []).slice(0, 5);
    const n = items.length;
    if (!n) return;
    const head = p.title ? 80 : 10;
    const foot = p.prompt ? 90 : 10;
    const slot = Math.max(1.6, (dur - 1.2) / n);      // each item gets an equal slice of the scene
    const gap = 16;
    const rh = Math.min(g.wide ? 150 : 170, (S.h - head - foot - gap * (n - 1)) / n);
    const palette = [T.primary, T.accent, T.good, '#7C3AED', '#0F766E'];

    if (p.title) g.text(p.title, S.cx, S.y + 34, { size: 46, weight: 800, color: T.primary, alpha: g.prog(t, 0, 0.35, E.outCubic), maxWidth: S.w - 40 });

    items.forEach((it, i) => {
      const t0 = 0.3 + i * slot;
      const kq = g.prog(t, t0, t0 + 0.4, E.outBack);
      if (t < t0) return;
      const ka = g.prog(t, t0 + slot * 0.55, t0 + slot * 0.55 + 0.4, E.outCubic);
      const y = S.y + head + i * (rh + gap);
      const col = palette[i % palette.length];
      c.save(); c.translate(S.cx, y + rh / 2); c.scale(kq, kq);
      g.card(-S.w / 2, -rh / 2, S.w, rh, { color: col, r: 20, alpha: g.clamp(kq), glow: 10 });
      g.text('Q' + (i + 1), -S.w / 2 + 50, 0, { size: 32, weight: 800, color: col, family: g.MONO });
      const qy = t >= t0 + slot * 0.55 ? -rh * 0.18 : 0;
      g.text(it.q || '', -S.w / 2 + 100, qy, { size: g.wide ? 32 : 34, weight: 800, align: 'left', maxWidth: S.w - 150 });
      if (t >= t0 + slot * 0.55) {
        g.text('→ ' + (it.a || ''), -S.w / 2 + 100, rh * 0.2, { size: g.wide ? 28 : 30, weight: 700, align: 'left', color: T.good, alpha: ka, maxWidth: S.w - 150 });
      }
      c.restore();
    });

    if (p.prompt) {
      const kp = g.prog(t, 0.3 + n * slot - 0.2, 0.3 + n * slot + 0.3, E.outBack);
      if (t >= 0.1 + n * slot) {
        const pw = Math.min(S.w, g.measure(p.prompt, 30, 800) + 60);
        c.save(); c.translate(S.cx, S.y + S.h - foot / 2); c.scale(kp, kp);
        g.rrect(-pw / 2, -28, pw, 56, 28, T.accent);
        g.text(p.prompt, 0, 2, { size: 30, weight: 800, color: g.cartoon ? '#FFFFFF' : '#05070D', maxWidth: S.w - 40 });
        c.restore();
      }
    }
  },
});
