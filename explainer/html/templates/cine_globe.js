/* cine_globe — cinematic dark 3D Earth (three.js): geodesic wire shell, dotted land-like point cloud,
 * glowing arcs between cities with travelling light pulses, slow camera dolly. Full-frame, ignores the stage.
 * params: { seed?: 7, arcs?: 14, label?: "जग जोडलेलं आहे", sub?: "Data • Network",
 *           orbit?: 0.06 (rad/s), dolly?: [6.4, 4.6] (camera distance start→end), color?: "#5BC8FF", accent?: "#FFB547" } */
(() => {
  let R = null;                         // one WebGL renderer shared by every cine_* scene (state-free between frames)
  function renderer(W, H) {
    const T = window.THREE;
    if (!R || R.w !== W || R.h !== H) {
      const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
      const r = new T.WebGLRenderer({ canvas: cv, antialias: true, alpha: false, preserveDrawingBuffer: true });
      r.setPixelRatio(1); r.setSize(W, H, false); r.outputColorSpace = T.SRGBColorSpace;
      R = { r, cv, w: W, h: H };
    }
    return R;
  }
  function glowTex(T) {                 // soft radial sprite for additive "bloom"
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
    const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = gr; x.fillRect(0, 0, 64, 64); const t = new T.CanvasTexture(c); return t;
  }
  const v3 = (T, lat, lon, r) => { const a = lat * Math.PI / 180, b = lon * Math.PI / 180; return new T.Vector3(r * Math.cos(a) * Math.sin(b), r * Math.sin(a), r * Math.cos(a) * Math.cos(b)); };

  MX.template('cine_globe', {
    fluid: true,
    init(g, p, dur) {
      const T = window.THREE; if (!T) return null;
      const rnd = g.rng(p.seed ?? 7);
      const col = new T.Color(p.color || '#5BC8FF'), acc = new T.Color(p.accent || '#FFB547');
      const scene = new T.Scene(); scene.background = new T.Color('#03060D'); scene.fog = new T.FogExp2('#03060D', 0.06);
      const world = new T.Group(); scene.add(world);
      // dark core so back-side points are hidden
      world.add(new T.Mesh(new T.SphereGeometry(0.985, 64, 48), new T.MeshBasicMaterial({ color: '#050B16' })));
      // geodesic wire shell
      const shell = new T.LineSegments(new T.WireframeGeometry(new T.IcosahedronGeometry(1.06, 5)),
        new T.LineBasicMaterial({ color: col, transparent: true, opacity: 0.10, blending: T.AdditiveBlending, depthWrite: false }));
      world.add(shell);
      // "land" point cloud: fibonacci sphere masked by a few seeded blobs (continents-like, not real geography)
      const blobs = Array.from({ length: 9 }, () => ({ c: v3(T, rnd() * 140 - 60, rnd() * 360 - 180, 1).normalize(), r: 0.35 + rnd() * 0.45 }));
      const pts = []; const N = 9000;
      for (let i = 0; i < N; i++) {
        const y = 1 - (i / (N - 1)) * 2, rr = Math.sqrt(1 - y * y), th = i * 2.399963;
        const v = new T.Vector3(Math.cos(th) * rr, y, Math.sin(th) * rr);
        if (blobs.some((b) => v.distanceTo(b.c) < b.r)) pts.push(v.x * 1.001, v.y * 1.001, v.z * 1.001);
      }
      const pg = new T.BufferGeometry(); pg.setAttribute('position', new T.Float32BufferAttribute(pts, 3));
      world.add(new T.Points(pg, new T.PointsMaterial({ color: col, size: 0.012, transparent: true, opacity: 0.85 })));
      // cities + arcs
      const glow = glowTex(T);
      const cities = Array.from({ length: (p.arcs ?? 14) + 4 }, () => blobs[Math.floor(rnd() * blobs.length)].c.clone()
        .add(new T.Vector3(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).multiplyScalar(0.35)).normalize());
      const arcs = [];
      for (let i = 0; i < (p.arcs ?? 14); i++) {
        const a = cities[i], b = cities[(i + 1 + Math.floor(rnd() * 5)) % cities.length];
        const mid = a.clone().add(b).normalize().multiplyScalar(1 + 0.25 + a.distanceTo(b) * 0.35);
        const curve = new T.QuadraticBezierCurve3(a.clone().multiplyScalar(1.005), mid, b.clone().multiplyScalar(1.005));
        const geo = new T.BufferGeometry().setFromPoints(curve.getPoints(80));
        const line = new T.Line(geo, new T.LineBasicMaterial({ color: i % 3 === 0 ? acc : col, transparent: true, opacity: 0.0, blending: T.AdditiveBlending, depthWrite: false }));
        world.add(line);
        const pulse = new T.Sprite(new T.SpriteMaterial({ map: glow, color: i % 3 === 0 ? acc : col, blending: T.AdditiveBlending, depthWrite: false, transparent: true }));
        pulse.scale.setScalar(0.09); world.add(pulse);
        arcs.push({ curve, line, pulse, t0: 0.4 + rnd() * Math.max(0.5, dur * 0.45), speed: 0.35 + rnd() * 0.4 });
      }
      for (const c of cities) { const s = new T.Sprite(new T.SpriteMaterial({ map: glow, color: acc, blending: T.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.9 })); s.position.copy(c.clone().multiplyScalar(1.01)); s.scale.setScalar(0.05); world.add(s); }
      // atmosphere rim + stars
      const rim = new T.Sprite(new T.SpriteMaterial({ map: glow, color: col, blending: T.AdditiveBlending, transparent: true, opacity: 0.35, depthWrite: false }));
      rim.scale.setScalar(3.1); scene.add(rim);
      const st = []; for (let i = 0; i < 1500; i++) { const v = new T.Vector3(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).normalize().multiplyScalar(18 + rnd() * 20); st.push(v.x, v.y, v.z); }
      const sg = new T.BufferGeometry(); sg.setAttribute('position', new T.Float32BufferAttribute(st, 3));
      scene.add(new T.Points(sg, new T.PointsMaterial({ color: '#9FB7D9', size: 0.05, transparent: true, opacity: 0.7 })));
      const cam = new T.PerspectiveCamera(g.wide ? 32 : 42, g.W / g.H, 0.05, 100);
      world.rotation.x = 0.35;
      return { scene, world, cam, arcs, rim };
    },
    render(g, t, dur, p, st) {
      const { ctx: c, E } = g;
      if (!st) { g.text('three.js missing', g.W / 2, g.H / 2, { size: 40 }); return; }
      const T = window.THREE; const rr = renderer(g.W, g.H);
      const [d0, d1] = p.dolly || [6.4, 4.6];
      const k = E.inOutCubic ? E.inOutCubic(g.clamp(t / Math.max(1, dur))) : g.clamp(t / Math.max(1, dur));
      const dist = d0 + (d1 - d0) * k;
      st.world.rotation.y = -0.6 + t * (p.orbit ?? 0.06) * 2;
      const lift = g.wide ? 0.0 : 0.35;
      st.cam.position.set(0, 0.35 - 0.2 * k + lift, dist); st.cam.lookAt(0, 0.12 + lift * 0.6, 0);
      st.rim.position.set(0, 0, -0.2);
      for (const a of st.arcs) {                       // pure function of t: no state carried across frames
        const u = (t - a.t0) * a.speed;
        a.line.material.opacity = g.clamp(u * 3) * 0.75;
        const v = ((u % 1) + 1) % 1;
        a.pulse.visible = u > 0; a.pulse.position.copy(a.curve.getPoint(v));
        a.pulse.material.opacity = u > 0 ? Math.sin(v * Math.PI) : 0;
      }
      rr.r.render(st.scene, st.cam);
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(rr.cv, 0, 0); c.restore();
      // vignette
      const vg = c.createRadialGradient(g.W / 2, g.H / 2, Math.min(g.W, g.H) * 0.35, g.W / 2, g.H / 2, Math.max(g.W, g.H) * 0.75);
      vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.65)'); c.fillStyle = vg; c.fillRect(0, 0, g.W, g.H);
      if (p.label) {
        const kl = g.prog(t, 0.8, 1.6, E.outCubic);
        const y = g.wide ? g.H * 0.80 : g.H * 0.70;
        g.text(p.label, g.W / 2, y, { size: g.wide ? 64 : 72, weight: 800, color: '#FFFFFF', alpha: kl, maxWidth: g.W - 160 });
        if (p.sub) g.text(p.sub, g.W / 2, y + (g.wide ? 64 : 80), { size: g.wide ? 30 : 36, weight: 600, color: p.color || '#5BC8FF', alpha: kl * 0.9, family: g.MONO });
      }
    },
  });
})();
