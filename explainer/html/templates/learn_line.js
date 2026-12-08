/* learn_line — machine learning in one picture: points, a guessed line, error bars, the line nudges closer each try.
 * params: { x_label: "अभ्यासाचे तास", y_label: "गुण", points?: [[x,y],...], tries?: 12, try_label?: "प्रयत्न", err_label?: "चूक" } */
MX.template('learn_line', {
  fluid: true,
  init(g, p) {
    const pts = p.points || [[1, 35], [2, 42], [3, 50], [4, 54], [5, 63], [6, 70], [7, 74], [8, 83]];
    const n = pts.length, mx = pts.reduce((a, q) => a + q[0], 0) / n, my = pts.reduce((a, q) => a + q[1], 0) / n;
    let m = 0, b = my, path = [];
    const tries = p.tries ?? 12, lr = 0.012;
    for (let s = 0; s <= tries; s++) {
      const loss = pts.reduce((a, [x, y]) => a + (m * x + b - y) ** 2, 0) / n;
      path.push([m, b, loss]);
      let dm = 0, db = 0; pts.forEach(([x, y]) => { const e = m * x + b - y; dm += 2 * e * x / n; db += 2 * e / n; });
      m -= lr * dm * 2.2; b -= lr * db * 6;
    }
    return { pts, path, mx, my };
  },
  render(g, t, dur, p, st) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const { pts, path } = st;
    const px0 = S.x + 90, py0 = S.y + S.h - 170, pw = S.w - 140, ph = S.h - 260;
    const X = (x) => px0 + (x / 9) * pw, Y = (y) => py0 - ((y - 20) / 75) * ph;
    // axes
    const ka = g.prog(t, 0, 0.5);
    g.line(px0, py0, px0 + pw, py0, g.ink, 5, ka); g.line(px0, py0, px0, py0 - ph, g.ink, 5, ka);
    g.text(p.x_label || 'अभ्यासाचे तास', px0 + pw / 2, py0 + 55, { size: 36, weight: 700, alpha: ka });
    c.save(); c.translate(px0 - 50, py0 - ph / 2); c.rotate(-Math.PI / 2); g.text(p.y_label || 'गुण', 0, 0, { size: 36, weight: 700, alpha: ka }); c.restore();
    // progress through tries
    const u = g.prog(t, 1.4, dur - 0.8, E.inOutSine), s = Math.min(path.length - 1, Math.floor(u * (path.length - 1)));
    const fr = u * (path.length - 1) - s, nx = path[Math.min(path.length - 1, s + 1)];
    const m = g.lerp(path[s][0], nx[0], fr), b = g.lerp(path[s][1], nx[1], fr);
    const showLine = path.length > 1 && t > 1.0;
    // error bars
    if (showLine) pts.forEach(([x, y]) => { const ly = m * x + b; c.save(); c.setLineDash([8, 8]); g.line(X(x), Y(y), X(x), Y(ly), '#EF4444', 4); c.restore(); });
    // points
    pts.forEach(([x, y], i) => { const k = g.prog(t, 0.3 + i * 0.07, 0.6 + i * 0.07, E.outBack); g.sketchCircle(X(x), Y(y), 15 * k, T.primary, g.ink, 4); });
    // line
    if (showLine) { const kl = g.prog(t, 1.0, 1.4); c.save(); c.globalAlpha *= kl; g.line(X(0.3), Y(m * 0.3 + b), X(8.7), Y(m * 8.7 + b), T.good, 9); c.restore(); }
    // try counter + loss meter
    const loss = g.lerp(path[s][2], nx[2], fr), l0 = path[0][2];
    const bx = S.x + 40, by = S.y + 10;
    g.text(`${p.try_label || 'प्रयत्न'} #${showLine ? s + 1 : 0}`, bx, by + 30, { size: 44, weight: 800, align: 'left', family: g.HAND });
    g.text(p.err_label || 'चूक', S.x + S.w - 330, by + 30, { size: 40, weight: 800, align: 'right', color: '#B91C1C' });
    g.rrect(S.x + S.w - 310, by + 10, 300, 40, 20, '#F3F4F6', g.ink, 4);
    g.rrect(S.x + S.w - 310, by + 10, Math.max(30, 300 * g.clamp(loss / l0)), 40, 20, g.mix('#1FAA59', '#EF4444', g.clamp(loss / l0)));
    if (s >= path.length - 2 && fr > 0.5) { const kd = g.prog(t, dur - 1.0, dur - 0.6, E.outBack); g.text(p.done_label || 'शिकलं! ✓', S.cx, by + 100, { size: 56, weight: 800, family: g.HAND, color: '#137A3F', alpha: kd }); }
  },
});
