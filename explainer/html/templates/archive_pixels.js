/* archive_pixels — 8-bit pixel sprites on paper: a whip-spinning sprite wheel, then hard cuts on a void canvas,
 * one sprite + one word each (like "action / intention / curiosity"), with a boiling 4-point sparkle and cursor.
 * Sprites are original 12x12 pixel art: heart camera book bulb coin star chip pencil globe.
 * params: { title?: "शिकण्याची साधनं", items?: [{ sprite: "camera", word: "कृती" }, ...], canvas?: "paper",
 *           wheel?: ["heart", "book", ...] (defaults to all) } */
(function () {
  const PAL = { k: '#121111', r: '#E53935', y: '#FDD835', w: '#F4F4F2', s: '#546E7A', g: '#43A047', o: '#FF8A00', b: '#1E88E5' };
  const SPR = {
    heart: ['', '..kk....kk..', '.krrk..krrk.', 'krwrrkkrrrrk', 'krrrrrrrrrrk', 'krrrrrrrrrrk', '.krrrrrrrrk.', '..krrrrrrk..', '...krrrrk...', '....krrk....', '.....kk.....', ''],
    camera: ['', '', '...kkkk.....', 'kkkksssskkkk', 'ksssskkssssk', 'kssskwwksssk', 'ksskwbbwkssk', 'ksskwbbwkssk', 'kssskwwksssk', 'ksssskkssyyk', 'kkkkkkkkkkkk', ''],
    book: ['', '.kkkkk.kkkkk', '.kwwwkkkwwwk', '.kwsswkwsswk', '.kwwwwkwwwwk', '.kwsswkwsswk', '.kwwwwkwwwwk', '.kwsswkwsswk', '.kwwwwkwwwwk', '.krrrrkrrrrk', '.kkkkkkkkkkk', ''],
    bulb: ['....kkkk....', '...kyyyyk...', '..kyywyyyk..', '..kywyyyyk..', '..kyyyyyyk..', '..kyyyyyyk..', '...kyyyyk...', '....kyyk....', '....kssk....', '....kssk....', '....kssk....', '.....kk.....'],
    coin: ['....kkkk....', '..kkyyyykk..', '.kyyoooooyk.', '.kyoyyyyoyk.', 'kyoyywyyyoyk', 'kyoyyyyyyoyk', 'kyoyyyyyyoyk', 'kyoyyyyyyoyk', '.kyoyyyyoyk.', '.kyyoooooyk.', '..kkyyyykk..', '....kkkk....'],
    star: ['.....kk.....', '....kyyk....', '....kyyk....', 'kkkkkyykkkkk', 'kyyyyyyyyyyk', '.kyyyyyyyyk.', '..kyyyyyyk..', '..kyyyyyyk..', '.kyyykkyyyk.', '.kyyk..kyyk.', 'kyk......kyk', 'kk........kk'],
    chip: ['', '..k.k.k.k...', '.kkkkkkkkk..', 'kkssssssskk.', '.ksgggggsk..', 'kksgwgggskk.', '.ksgggggsk..', 'kksgggggskk.', '.kssssssskk.', '.kkkkkkkkk..', '..k.k.k.k...', ''],
    pencil: ['..........kk', '.........kyk', '........kyyk', '.......kyyk.', '......kyyk..', '.....kyyk...', '....kyyk....', '...kyyk.....', '..kwwk......', '.kwwk.......', 'kkk.........', 'k...........'],
    globe: ['....kkkk....', '..kkbbggkk..', '.kbbbggggbk.', '.kbbggggbbk.', 'kbbbbggbbbbk', 'kbggbbbbbggk', 'kbgggbbbgggk', 'kbbggbbbbggk', '.kbbbbbggbk.', '.kbbbbggbbk.', '..kkbbbbkk..', '....kkkk....'],
  };
  const draw = (c, name, x, y, px, alpha = 1) => {
    const rows = SPR[name] || SPR.star; c.save(); c.globalAlpha *= alpha;
    rows.forEach((row, j) => { for (let i = 0; i < 12; i++) { const ch = (row || '')[i]; if (ch && PAL[ch]) { c.fillStyle = PAL[ch]; c.fillRect(Math.round(x + (i - 6) * px), Math.round(y + (j - 6) * px), Math.ceil(px), Math.ceil(px)); } } });
    c.restore();
  };
  MX.template('archive_pixels', {
    fluid: true,
    render(g, t, dur, p) {
      const { ctx: c, stage: S, theme: T, E } = g;
      const items = (p.items || []).slice(0, 5);
      const A = items.length ? Math.min(dur * 0.4, 2.4) : dur;
      const wheel = (p.wheel && p.wheel.length ? p.wheel : Object.keys(SPR)).slice(0, 10);
      const ink = g.inkOn(p);
      if (t < A) {
        const tq = g.step(t, 24), k = g.prog(tq, 0, A * 0.85, E.outCubic), out = g.prog(tq, A - 0.18, A, E.inCubic);
        const rot = k * Math.PI * 2 * 1.35, R0 = 310 * (1 + out * 1.6);
        if (p.title) g.text(p.title, S.cx, S.y + 30, { size: 64, weight: 700, color: ink, alpha: 1 - out });
        wheel.forEach((nm, i) => {
          const a = rot + (i / wheel.length) * Math.PI * 2, x = S.cx + Math.cos(a) * R0, y = S.cy + 40 + Math.sin(a) * R0;
          const blurN = Math.round(g.clamp(1 - k) * 3); // smear copies while spinning fast
          for (let b = blurN; b >= 0; b--) draw(c, nm, x - Math.cos(a + Math.PI / 2) * b * 14, y - Math.sin(a + Math.PI / 2) * b * 14, 9, b ? 0.18 : 1 - out);
        });
        const hp = 1 + 0.2 * g.pulse(tq, A * 0.85, 0.12);
        draw(c, items[0] ? items[0].sprite : 'heart', S.cx, S.cy + 40, 15 * hp, 1 - out);
        // ink flecks boil around the wheel
        const r = g.rng(Math.floor(t * 12) * 7 + 3);
        for (let i = 0; i < 14; i++) { const a = r() * 6.28, d = 420 + r() * 90; c.fillStyle = g.rgba(ink, 0.55 * (1 - out)); c.beginPath(); c.arc(S.cx + Math.cos(a) * d, S.cy + 40 + Math.sin(a) * d, 2 + r() * 5, 0, 6.28); c.fill(); }
        return;
      }
      // hard cuts: one item per slice on void (cue-synced when cues a/b/c exist)
      const n = items.length;
      const cueIds = ['a', 'b', 'c', 'd', 'e'];
      const cTimes = g.cue ? items.map((_, idx) => g.cue(cueIds[idx])?.t).filter((v) => typeof v === 'number') : [];
      let i = 0, tl = 0;
      if (cTimes.length === n && cTimes.every((v, idx) => idx === 0 || v > cTimes[idx - 1])) {
        const starts = cTimes.map((v, idx) => (idx === 0 ? Math.min(A, v) : v));
        i = starts.reduce((acc, st, idx) => (t >= st ? idx : acc), 0);
        tl = Math.max(0, t - starts[i]);
      } else {
        const sl = (dur - A) / n;
        i = Math.min(n - 1, Math.floor((t - A) / sl));
        tl = t - A - i * sl;
      }
      const it = items[i];
      c.fillStyle = '#090909'; c.fillRect(0, 0, g.W, g.H);
      const tq12 = g.step(t, 12);
      const pop = 1 + 0.28 * (1 - g.clamp(tl / (3 / 24))) + 0.04 * Math.sin(tq12 * 8);
      const sx = S.cx, sy = S.cy - 120 + Math.sin(tq12 * 7 + i) * 12;
      // animated radiating starburst rays behind the pixel sprite
      c.save(); c.strokeStyle = g.rgba(T.primary || '#FFD400', 0.22); c.lineWidth = 4;
      for (let ray = 0; ray < 10; ray++) {
        const ang = (ray / 10) * Math.PI * 2 + tq12 * 0.9;
        c.beginPath(); c.moveTo(sx + Math.cos(ang) * 165, sy + Math.sin(ang) * 165); c.lineTo(sx + Math.cos(ang) * 260, sy + Math.sin(ang) * 260); c.stroke();
      }
      c.restore();
      const sk = g.prog(tl, 0, 0.22, E.outCubic); // red speed streaks fly in from the left, stepped
      c.save(); c.fillStyle = T.accent; [[-60, 10], [-10, 26], [40, 14]].forEach(([dy, hh], j) => { const len = 280 * sk * (1 - j * 0.18); c.fillRect(sx - 150 - len, sy + dy - hh / 2, len, hh); }); c.restore();
      draw(c, it.sprite, sx, sy, 20 * pop);
      const bs = Math.floor(t * 12) % 3, spk = [1, 0.7, 0.85][bs]; // 3-drawing boil cycle
      const stx = sx + 150, sty = sy - 140, L = 46 * spk;
      c.save(); c.fillStyle = '#F4F4F2'; c.beginPath(); c.moveTo(stx, sty - L); c.quadraticCurveTo(stx, sty, stx + L, sty); c.quadraticCurveTo(stx, sty, stx, sty + L); c.quadraticCurveTo(stx, sty, stx - L, sty); c.quadraticCurveTo(stx, sty, stx, sty - L); c.fill(); c.restore();
      const word = String(it.word || ''), size = 96;
      g.text(word, sx, sy + 300, { size, weight: 700, color: '#F4F4F2' });
      const ul = g.prog(tl, 0.15, 0.45); const uw = g.measure(word, size, 700); c.fillStyle = T.accent; c.fillRect(sx - uw / 2, sy + 360, uw * ul, 10);
      if (Math.floor(t * 4) % 2 === 0) { const ww = g.measure(word, size, 700); c.fillStyle = '#F4F4F2'; c.fillRect(sx + ww / 2 + 14, sy + 300 - size * 0.48, 7, size * 0.92); }
    },
  });
})();
