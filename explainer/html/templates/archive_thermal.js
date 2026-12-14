/* archive_thermal — thermal / heat-map subject on a void canvas with an orbiting hand-drawn ring.
 * With params.src (your OWN photo, subject on a dark or plain background) the photo is gradient-mapped
 * black -> crimson -> orange -> white and stepped at 12fps. Without src a drawn head-profile silhouette is used.
 * params: { src?: "explainers/<id>/assets/me.jpg", words?: ["तुम्ही सांगत", "नाही."], side?: "right"|"left",
 *           ring?: true, canvas?: "void", threshold?: 0.12 } */
MX.template('archive_thermal', {
  fluid: true,
  init(g, p) {
    const im = p.src ? g.img(p.src) : null;
    if (!im) return { map: null };
    // gradient-map once (deterministic): luminance -> thermal LUT
    const w = 540, h = Math.round(540 * im.height / im.width);
    const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const x = cv.getContext('2d');
    x.drawImage(im, 0, 0, w, h);
    const d = x.getImageData(0, 0, w, h), a = d.data, th = p.threshold ?? 0.12;
    const stops = [[0, [10, 10, 11]], [0.28, [120, 18, 22]], [0.55, [230, 70, 10]], [0.8, [255, 160, 40]], [1, [255, 253, 240]]];
    const lut = (v) => { for (let i = 1; i < stops.length; i++) if (v <= stops[i][0]) { const [p0, c0] = stops[i - 1], [p1, c1] = stops[i]; const k = (v - p0) / (p1 - p0); return c0.map((q, j) => q + (c1[j] - q) * k); } return stops[stops.length - 1][1]; };
    for (let i = 0; i < a.length; i += 4) {
      let v = (0.2126 * a[i] + 0.7152 * a[i + 1] + 0.0722 * a[i + 2]) / 255;
      v = v < th ? 0 : Math.pow((v - th) / (1 - th), 0.85);
      const [r, gg, b] = lut(v); a[i] = r; a[i + 1] = gg; a[i + 2] = b; a[i + 3] = v <= 0 ? 0 : 255;
    }
    x.putImageData(d, 0, 0);
    return { map: cv };
  },
  render(g, t, dur, p, st) {
    const { ctx: c, stage: S, theme: T, E } = g;
    const ink = g.inkOn(Object.assign({ canvas: 'void' }, p));
    const step = Math.floor(t * 12), r = g.rng(step * 13 + 1);
    const right = (p.side || 'right') === 'right';
    const cx = right ? S.x + S.w * 0.62 : S.x + S.w * 0.38, cy = S.cy - 40;
    const jx = (r() - 0.5) * 4, jy = (r() - 0.5) * 4; // stepped micro-shake (posterised footage feel)
    const tq = g.step(t, 12);
    const breathe = 1 + 0.022 * Math.sin(tq * 3.4);
    // expanding thermal pulse waves behind the silhouette
    c.save();
    for (let w = 0; w < 3; w++) {
      const ph = ((tq * 0.65 + w / 3) % 1);
      c.strokeStyle = g.rgba('#FF6B00', (1 - ph) * 0.35); c.lineWidth = 4 * (1 - ph) + 1;
      c.beginPath(); c.arc(cx, cy - 120, 120 + ph * 380, 0, Math.PI * 2); c.stroke();
    }
    c.restore();
    const ringOn = p.ring !== false, rk = g.prog(t, 0.15, 0.65, E.outCubic);
    const rx = 315 * rk, ry = 76 * rk, tilt = -0.32 + Math.sin(tq * 1.8) * 0.06, spin = g.step(t, 24) * 2.4;
    const ring = (front) => { // back half dimmer, front half bright, a hot dash orbits
      if (!ringOn || rk <= 0) return;
      c.save(); c.translate(cx + jx, cy - 260 + jy); c.rotate(tilt);
      c.strokeStyle = g.rgba('#FFFDF5', front ? 0.95 : 0.35); c.lineWidth = front ? 5 : 3; c.lineCap = 'round';
      c.beginPath(); c.ellipse(0, 0, rx, ry, 0, front ? 0 : Math.PI, front ? Math.PI : Math.PI * 2); c.stroke();
      const a = (spin % (Math.PI * 2)); const isFront = Math.sin(a) > 0;
      if (isFront === front) { c.fillStyle = front ? '#FFFDF5' : g.rgba('#FFFDF5', 0.5); c.beginPath(); c.ellipse(Math.cos(a) * rx, Math.sin(a) * ry, 9, 6, 0, 0, Math.PI * 2); c.fill(); }
      c.restore();
    };
    ring(false);
    c.save(); c.translate(cx + jx, cy + jy); c.scale(breathe * (right ? 1 : -1), breathe);
    if (st.map) {
      const im = st.map, sc = Math.min(S.w * 0.95 / im.width, (S.h + 200) / im.height);
      c.drawImage(im, -im.width * sc / 2, -im.height * sc / 2, im.width * sc, im.height * sc);
    } else {
      // drawn profile: head facing left, neck, shoulder; thermal radial fill
      const P = new Path2D('M 60 -420 C 160 -420 230 -340 230 -230 C 230 -150 200 -90 160 -50 L 170 40 C 260 70 330 120 360 260 L 360 420 L -300 420 L -300 300 C -250 170 -150 110 -40 90 L -30 30 C -70 20 -90 -10 -95 -40 C -120 -45 -135 -60 -125 -80 L -150 -120 C -160 -135 -150 -148 -132 -150 C -130 -200 -120 -240 -100 -280 C -70 -370 -20 -420 60 -420 Z');
      const gr = c.createRadialGradient(-20, -190, 10, 40, -60, 520);
      gr.addColorStop(0, '#FFFDF5'); gr.addColorStop(0.18, '#FFC060'); gr.addColorStop(0.42, '#FF6B00'); gr.addColorStop(0.7, '#B71C1C'); gr.addColorStop(1, '#2A0607');
      c.fillStyle = gr; c.fill(P);
      const hot = c.createRadialGradient(10, 320, 10, 10, 320, 320); hot.addColorStop(0, 'rgba(255,253,245,0.85)'); hot.addColorStop(1, 'rgba(255,107,0,0)');
      c.save(); c.clip(P); c.fillStyle = hot; c.fillRect(-320, 0, 700, 440); c.restore();
    }
    c.restore();
    ring(true);
    const words = (p.words || []).map(String);
    const tx = right ? S.x + 10 : S.x + S.w - 10, ty = S.cy - 40 - (words.length - 1) * 40;
    words.forEach((w, i) => {
      const ta = 0.2 + i * Math.min(0.45, dur * 0.14);
      const t24 = g.step(t, 24);
      if (t24 >= ta) {
        const k = g.clamp((t24 - ta) / (4 / 24));
        const slide = (right ? -45 : 45) * (1 - k);
        const bob = Math.sin(tq * 3.2 + i) * 3;
        g.text(w, tx + slide, ty + i * 82 + bob, { size: 62, weight: 700, color: ink, align: right ? 'left' : 'right', maxWidth: S.w * 0.36 });
      }
    });
  },
});
