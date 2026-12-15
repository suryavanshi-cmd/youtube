/* phone_screen — one big phone filling the stage: a fake SMS thread (debit alert / scam link) or a dial-pad call.
 * params (mode "sms"): { name?: "BK-ALERT", msgs: [{ from?, text, big?, kind?: "debit"|"link"|"normal", at? }],
 *                        link?: "text inside the last message that gets tapped", tap?: seconds,
 *                        stamp?: { text, sub?, at?: seconds }, coins?: true }
 * params (mode "call"): { number: "1930", status?: "Calling...", banner: "Marathi line", sub?: "Marathi line" } */
const PS = {
  render(g, t, dur, p) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const RED = '#E5243B', GREEN = '#1FAA59', INK = g.ink || T.text || '#1D1D24';
    const LAT = "'Archivo', 'Mukta'";
    const mode = p.mode || 'sms';
    const pw = 660, ph = 930, px = S.cx - pw / 2, py = S.y - 20;
    const k0 = g.prog(t, 0, 0.3, E.outBack);
    const buzz = mode === 'sms' && t < 1.4 ? Math.sin(t * 75) * 7 * (1 - t / 1.4) : 0;

    c.save();
    c.translate(S.cx + buzz, py + ph / 2 + (1 - k0) * 140);
    const sc0 = 0.86 + 0.14 * k0;
    c.scale(sc0, sc0);
    c.translate(-S.cx, -(py + ph / 2));
    c.globalAlpha *= g.prog(t, 0, 0.12);

    // body + screen
    g.sketchRect(px, py, pw, ph, 70, '#2B2D3A', INK, 6);
    g.rrect(px + 22, py + 22, pw - 44, ph - 44, 52, '#F6F7FB');
    g.rrect(px + pw / 2 - 70, py + 34, 140, 26, 13, '#2B2D3A');
    g.text('10:42', px + 70, py + 50, { size: 26, weight: 700, color: T.muted, family: LAT, align: 'left' });
    g.text('5G ▮▮▮', px + pw - 70, py + 50, { size: 24, weight: 700, color: T.muted, family: LAT, align: 'right' });

    if (mode === 'call') PS.call(g, t, p, px, py, pw, ph, c, T, E, RED, GREEN, INK, LAT);
    else PS.sms(g, t, p, px, py, pw, ph, c, T, E, RED, GREEN, INK, LAT);
    c.restore();

    if (mode === 'sms' && p.stamp) PS.stamp(g, t, p, px, py, pw, ph, c, T, E, RED, INK);
    if (mode === 'sms' && p.coins) {
      for (let i = 0; i < 6; i++) {
        const ph0 = ((t * 0.7 + i / 6) % 1);
        if (t < 0.6) continue;
        const x = S.cx + (i % 2 ? 1 : -1) * (355 + ph0 * 40), y = py + 520 - 430 * ph0;
        g.icon('rupee', x, y, 64, RED, Math.sin(ph0 * Math.PI) * 0.9);
      }
    }
  },

  sms(g, t, p, px, py, pw, ph, c, T, E, RED, GREEN, INK, LAT) {
    // header
    g.rrect(px + 22, py + 80, pw - 44, 120, 0, '#FFFFFF');
    g.line(px + 22, py + 200, px + pw - 22, py + 200, g.rgba(INK, 0.15), 3);
    g.circle(px + 90, py + 140, 36, p.alert === false ? T.primary : RED);
    g.icon('shield', px + 90, py + 140, 36, '#FFFFFF');
    g.text(p.name || 'BK-ALERT', px + 150, py + 140, { size: 42, weight: 800, align: 'left', family: LAT, maxWidth: 400 });
    const msgs = p.msgs || [];
    let y = py + 235;
    let linkPos = null;
    msgs.forEach((m, i) => {
      const at = m.at ?? (0.05 + i * 0.9);
      const k = g.prog(t, at, at + 0.3, E.outBack);
      const bw = pw - 90, size = m.size || 36;
      const lines = g.wrap(m.text || '', bw - 56, size, 600);
      const bigH = m.big ? 110 : 0;
      const bh = 40 + bigH + lines.length * (size + 14) + 30;
      const col = m.kind === 'debit' ? RED : m.kind === 'link' ? T.primary : INK;
      const fill = m.kind === 'debit' ? '#FFECEE' : m.kind === 'link' ? '#EAF1FF' : '#FFFFFF';
      c.save();
      c.translate(px + 45 + bw / 2, y + bh / 2 + (1 - k) * 50);
      c.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k);
      c.globalAlpha *= g.clamp(k * 1.6);
      g.rrect(-bw / 2, -bh / 2, bw, bh, 34, fill, g.rgba(col, 0.85), 4);
      let cy = -bh / 2 + 36;
      g.text(m.from || 'SMS', -bw / 2 + 30, cy, { size: 26, weight: 700, color: T.muted, align: 'left', family: LAT, maxWidth: bw - 60 });
      cy += 34;
      if (m.big) {
        g.text(m.big, -bw / 2 + 30, cy + 44, { size: 96, weight: 800, color: RED, align: 'left', family: g.devanagari(m.big) ? null : LAT, maxWidth: bw - 60 });
        cy += bigH;
      }
      lines.forEach((ln, li) => {
        const ly = cy + 24 + li * (size + 14);
        g.text(ln, -bw / 2 + 30, ly, { size, weight: 600, align: 'left', maxWidth: bw - 60, color: m.kind === 'link' && p.link && ln.includes(p.link) ? T.primary : INK });
      });
      c.restore();
      if (m.kind === 'link' && p.link) {
        const li = lines.findIndex((ln) => ln.includes(p.link));
        const ly = li >= 0 ? li : lines.length - 1;
        linkPos = { x: px + 45 + 160, y: y + 40 + bigH + 34 + 24 + ly * (size + 14), bh };
      }
      y += bh + 26;
    });

    // tap on the link
    if (p.tap != null && linkPos) {
      const tt = p.tap;
      const kIn = g.prog(t, tt - 0.6, tt, E.outCubic);
      const press = g.prog(t, tt, tt + 0.15) * (1 - g.prog(t, tt + 0.25, tt + 0.5));
      if (t > tt - 0.6) {
        const fx = linkPos.x + 60 + (1 - kIn) * 260, fy = linkPos.y + 28 + (1 - kIn) * 320;
        for (let r = 0; r < 2; r++) {
          const rk = g.prog(t, tt + r * 0.18, tt + 0.7 + r * 0.18);
          if (t >= tt) g.circle(linkPos.x + 60, linkPos.y, 30 + rk * 110, null, g.rgba(RED, 0.7 * (1 - rk)), 8);
        }
        c.save(); c.translate(fx, fy); c.rotate(-0.35); c.scale(1 - press * 0.1, 1 - press * 0.1);
        g.rrect(-34, -20, 68, 190, 34, '#E9B58A', INK, 6);
        g.rrect(-18, 30, 36, 8, 4, g.rgba(INK, 0.25));
        c.restore();
      }
      // link turns red + shake after tap
      if (t > tt + 0.1) {
        const kw = g.prog(t, tt + 0.1, tt + 0.4, E.outBack);
        g.rrect(px + 70, py + ph - 170, pw - 140, 110, 30, RED, INK, 4);
        g.icon('cross', px + 125, py + ph - 115, 38, '#FFFFFF');
        g.text(p.tapNote || 'खोटी लिंक!', px + 175, py + ph - 115, { size: 52, weight: 800, color: '#FFFFFF', align: 'left', maxWidth: pw - 290, alpha: kw });
      }
    }
  },

  stamp(g, t, p, px, py, pw, ph, c, T, E, RED, INK) {
    const st = p.stamp, at = st.at ?? 0.9;
    if (t < at) return;
    const k = g.prog(t, at, at + 0.22, E.outCubic);
    const s = 2.3 - 1.3 * k;
    const sh = t > at + 0.2 && t < at + 0.5 ? Math.sin(t * 110) * 9 * (at + 0.5 - t) * 3 : 0;
    const w = 700, h = st.sub ? 330 : 260;
    c.save();
    c.translate(540 + sh, py + ph * 0.79);
    c.rotate(-0.2);
    c.scale(s, s);
    c.globalAlpha *= g.clamp(k * 2);
    g.rrect(-w / 2, -h / 2, w, h, 28, g.rgba('#FFFFFF', 0.94), RED, 14);
    g.rrect(-w / 2 + 18, -h / 2 + 18, w - 36, h - 36, 18, null, g.rgba(RED, 0.6), 5);
    g.text(st.text, 0, st.sub ? -38 : 0, { size: 170, weight: 800, color: RED, family: g.devanagari(st.text) ? null : "'Archivo', 'Mukta'", maxWidth: w - 80 });
    if (st.sub) g.text(st.sub, 0, 92, { size: 62, weight: 800, color: RED, maxWidth: w - 80 });
    c.restore();
    g.burst(23, 540, py + ph * 0.79, t, at + 0.15, { n: 40, speed: 600, life: 0.9 });
  },

  call(g, t, p, px, py, pw, ph, c, T, E, RED, GREEN, INK, LAT) {
    const num = String(p.number || '1930');
    const step = 0.42, t0 = 0.3;
    const shown = Math.min(num.length, Math.max(0, Math.floor((t - t0) / step + 1)));
    g.text(num.slice(0, shown) || ' ', S_CX(px, pw), py + 150, { size: 150, weight: 800, family: LAT, color: INK });
    const called = t0 + num.length * step + 0.2;
    g.text(t > called ? (p.status || 'Calling...') : 'Dial', px + pw / 2, py + 245, { size: 36, weight: 700, color: t > called ? GREEN : T.muted, family: LAT });
    const keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#'];
    const kw = 170, kh = 104, gx = 18, gy = 16;
    const x0 = px + pw / 2 - (kw * 3 + gx * 2) / 2, y0 = py + 285;
    keys.forEach((kc, i) => {
      const r = Math.floor(i / 3), cc = i % 3;
      const kx = x0 + cc * (kw + gx), ky = y0 + r * (kh + gy);
      let hot = 0;
      for (let d = 0; d < num.length; d++) if (num[d] === kc) { const ts = t0 + d * step; hot = Math.max(hot, g.prog(t, ts, ts + 0.08) * (1 - g.prog(t, ts + 0.2, ts + 0.35))); }
      g.rrect(kx, ky + hot * 4, kw, kh, 30, hot > 0.01 ? g.mix('#FFFFFF', T.primary, 0.45 * hot + 0.0) : '#FFFFFF', g.rgba(INK, 0.35), 3);
      g.text(kc, kx + kw / 2, ky + kh / 2 + 4 + hot * 4, { size: 58, weight: 800, family: LAT });
    });
    // call button
    const by = y0 + 4 * (kh + gy) + 6;
    const pul = t > called ? 1 + Math.sin(t * 9) * 0.04 : 1;
    c.save(); c.translate(px + pw / 2, by + 48); c.scale(pul, pul);
    g.rrect(-150, -48, 300, 96, 48, GREEN, INK, 4);
    g.icon('phone', 0, 0, 44, '#FFFFFF');
    c.restore();
    // result banner
    const bt = called + 0.55;
    if (t > bt && p.banner) {
      const k = g.prog(t, bt, bt + 0.35, E.outBack);
      c.save(); c.translate(px + pw / 2, py + 520); c.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k); c.globalAlpha *= g.clamp(k * 1.5);
      const w = pw - 80, h = p.sub ? 300 : 240;
      g.rrect(-w / 2, -h / 2, w, h, 36, '#FFFFFF', GREEN, 10);
      g.icon('lock', 0, -h / 2 + 70, 60, GREEN);
      g.text(p.banner, 0, -h / 2 + 150, { size: 60, weight: 800, color: GREEN, maxWidth: w - 50 });
      if (p.sub) g.text(p.sub, 0, -h / 2 + 228, { size: 40, weight: 700, color: T.muted, maxWidth: w - 50 });
      c.restore();
      g.burst(31, px + pw / 2, py + 520, t, bt + 0.1, { n: 30, speed: 500, life: 0.9 });
    }
  },
};
MX.template('phone_screen', PS);
function S_CX(px, pw) { return px + pw / 2; }
