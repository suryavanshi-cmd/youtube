/* three_parallax — Real Three.js (WebGL) 3D cinematic image-to-video animator.
 * Turns any painting/photo into a full-bleed 3D relief scene with perspective camera
 * choreography (push-in, drone glide, orbit, tilt-up), shader wind/water/torch flicker,
 * and 3D atmospheric layers (embers, drifting valley mist, volumetric sunbeams, incense
 * smoke, falling marigold petals). Pure function of t: seeded RNG, zero cross-frame state.
 *
 * params: {
 *   src: "explainers/<id>/assets/image.jpg",
 *   motion?: "push_in"|"drone_glide"|"orbit"|"tilt_up"|"sea_track"|"coronation_dolly"|"hero_rise",
 *   depth?: number (default 0.42),
 *   wind?: boolean,       // subtle upper-region cloth/flag wave in shader
 *   water?: boolean,      // animated lower-region ocean ripple + sun glint
 *   flicker?: boolean,    // warm dancing torch/diya chiaroscuro light
 *   embers?: boolean,     // rising 3D glowing fire embers
 *   mist?: boolean,       // drifting 3D valley clouds / monsoon mist
 *   rays?: boolean,       // volumetric golden sunbeams
 *   petals?: boolean,     // fluttering 3D marigold petals
 *   smoke?: boolean,      // rising incense / torch smoke wisps
 *   bpm?: number,         // optional subtle beat-synced zoom/glow pulse
 *   label?: string,
 *   credit?: string
 * }
 */
(function () {
  let THREE = null, R = null;
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const smooth = (u) => u * u * (3 - 2 * u);
  const rng = (seed) => () => {
    seed |= 0;
    seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };

  function makeRadialTex(stops) {
    const c = document.createElement('canvas');
    c.width = c.height = 128;
    const x = c.getContext('2d');
    const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
    for (const [o, col] of stops) g.addColorStop(o, col);
    x.fillStyle = g;
    x.fillRect(0, 0, 128, 128);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }

  function makeMistTex() {
    const c = document.createElement('canvas');
    c.width = 256;
    c.height = 128;
    const x = c.getContext('2d');
    const r = rng(404);
    for (let i = 0; i < 18; i++) {
      const px = 40 + r() * 176, py = 32 + r() * 64, rad = 32 + r() * 52;
      const g = x.createRadialGradient(px, py, 0, px, py, rad);
      g.addColorStop(0, 'rgba(255,244,225,0.22)');
      g.addColorStop(0.55, 'rgba(255,232,200,0.09)');
      g.addColorStop(1, 'rgba(255,232,200,0)');
      x.fillStyle = g;
      x.fillRect(0, 0, 256, 128);
    }
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }

  function makeRayTex() {
    const c = document.createElement('canvas');
    c.width = 128;
    c.height = 256;
    const x = c.getContext('2d');
    const g = x.createLinearGradient(0, 0, 0, 256);
    g.addColorStop(0, 'rgba(255,224,140,0.45)');
    g.addColorStop(0.55, 'rgba(255,175,75,0.16)');
    g.addColorStop(1, 'rgba(255,140,40,0)');
    x.fillStyle = g;
    x.beginPath();
    x.moveTo(46, 0);
    x.lineTo(82, 0);
    x.lineTo(126, 256);
    x.lineTo(2, 256);
    x.closePath();
    x.fill();
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }

  const MOTIONS = {
    push_in:          { from: [-0.06, -0.02, 3.22, -2.5,  0.8], to: [ 0.05,  0.03, 2.78,  2.2, -0.6] },
    drone_glide:      { from: [-0.16,  0.12, 3.28, -3.5, -1.8], to: [ 0.10, -0.03, 2.72,  2.8,  0.8] },
    orbit:            { from: [-0.22, -0.02, 3.16, -5.0,  0.6], to: [ 0.22,  0.03, 2.84,  5.0, -0.6] },
    tilt_up:          { from: [ 0.03, -0.14, 3.20,  1.5,  2.6], to: [-0.04,  0.12, 2.76, -1.6, -1.6] },
    sea_track:        { from: [-0.18, -0.05, 3.18, -4.0,  1.0], to: [ 0.18,  0.02, 2.80,  3.8, -0.4] },
    coronation_dolly: { from: [ 0.00, -0.06, 3.26, -1.5,  1.4], to: [ 0.00,  0.04, 2.74,  1.5, -0.6] },
    hero_rise:        { from: [ 0.06, -0.12, 3.24,  2.8,  2.0], to: [-0.05,  0.08, 2.76, -2.4, -1.2] },
  };

  const VERT = /* glsl */ `
    uniform sampler2D uMap;
    uniform float uTime;
    uniform float uDepth;
    uniform float uWind;
    uniform float uWater;
    varying vec2 vUv;
    varying float vWave;

    void main() {
      vUv = uv;
      vec3 pos = position;
      vec4 tex = texture2D(uMap, uv);
      float luma = dot(tex.rgb, vec3(0.299, 0.587, 0.114));

      // Gentle radial foreground bulge + luma relief for real 3D parallax
      float radial = 1.0 - smoothstep(0.0, 0.85, length(uv - vec2(0.5, 0.48)));
      float disp = (luma * 0.62 + radial * 0.48) * uDepth;
      pos.z += disp;

      float wave = 0.0;
      // Upper-region cloth/flag wind ripple
      if (uWind > 0.5) {
        float flagMask = smoothstep(0.42, 0.72, uv.y) * (1.0 - smoothstep(0.88, 0.99, uv.y));
        float w = sin(uv.x * 11.0 - uTime * 5.2 + uv.y * 3.5) * 0.5
                + sin(uv.x * 19.0 - uTime * 7.8) * 0.25;
        wave = w * flagMask;
        pos.z += wave * 0.065;
        pos.x += wave * 0.012;
      }

      // Lower-region ocean swell ripple
      if (uWater > 0.5) {
        float seaMask = 1.0 - smoothstep(0.26, 0.52, uv.y);
        float sw = sin(uv.x * 16.0 + uTime * 3.8 + uv.y * 20.0) * 0.5
                 + cos(uv.x * 9.0 - uTime * 2.6 + uv.y * 12.0) * 0.5;
        wave += sw * seaMask;
        pos.z += sw * seaMask * 0.04;
      }

      vWave = wave;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
    }
  `;

  const FRAG = /* glsl */ `
    uniform sampler2D uMap;
    uniform float uTime;
    uniform float uWind;
    uniform float uWater;
    uniform float uFlicker;
    uniform float uPulse;
    varying vec2 vUv;
    varying float vWave;

    void main() {
      vec2 uv = vUv;
      // Subtle UV refraction on water or wind zones
      if (uWater > 0.5) {
        float seaMask = 1.0 - smoothstep(0.26, 0.52, uv.y);
        uv.x += sin(uv.y * 42.0 + uTime * 4.2 + uv.x * 8.0) * 0.0045 * seaMask;
        uv.y += cos(uv.x * 28.0 - uTime * 3.1) * 0.0025 * seaMask;
      }
      if (uWind > 0.5) {
        float flagMask = smoothstep(0.45, 0.72, uv.y) * (1.0 - smoothstep(0.88, 0.99, uv.y));
        uv.y += vWave * 0.006 * flagMask;
      }

      vec4 col = texture2D(uMap, clamp(uv, 0.002, 0.998));

      // Wind highlight shimmer across cloth folds
      if (uWind > 0.5) {
        col.rgb += vec3(0.08, 0.045, 0.01) * max(vWave, 0.0);
      }

      // Ocean golden sun-glint shimmer
      if (uWater > 0.5) {
        float seaMask = 1.0 - smoothstep(0.24, 0.48, vUv.y);
        float glint = pow(max(0.0, sin(vUv.x * 55.0 + uTime * 5.0) * cos(vUv.y * 38.0 - uTime * 3.4)), 6.0);
        col.rgb += vec3(1.0, 0.82, 0.45) * glint * seaMask * 0.28;
      }

      // Warm flickering torch / diya chiaroscuro glow
      if (uFlicker > 0.5) {
        float fl = 0.5 + 0.3 * sin(uTime * 11.0) + 0.2 * sin(uTime * 17.3 + 1.2);
        float centerGlow = 1.0 - smoothstep(0.05, 0.72, length(vUv - vec2(0.5, 0.46)));
        col.rgb *= (0.94 + fl * 0.14);
        col.rgb += vec3(0.14, 0.065, 0.01) * fl * centerGlow;
      }

      // Subtle beat pulse warmth
      col.rgb *= (1.0 + uPulse * 0.07);

      // Gentle cinematic vignette
      float vig = smoothstep(0.95, 0.28, length((vUv - 0.5) * vec2(1.05, 1.15)));
      col.rgb *= mix(0.72, 1.04, vig);

      gl_FragColor = vec4(col.rgb, 1.0);
    }
  `;

  MX.template('three_parallax', {
    fluid: true,
    async preload() {
      if (!THREE) THREE = await import('/explainer/html/vendor/three.module.min.js');
    },
    init(g, p) {
      if (!THREE) throw new Error('three_parallax: three.js not loaded');
      const W = g.ctx.canvas.width, H = g.ctx.canvas.height;
      if (!R) {
        const cv = document.createElement('canvas');
        R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true });
        R.setPixelRatio(1);
        R.outputColorSpace = THREE.SRGBColorSpace;
      }
      R.setSize(W, H, false);

      const scene = new THREE.Scene();
      scene.background = new THREE.Color('#0B0604');

      const aspect = W / H; // 0.5625 for 9:16
      const camera = new THREE.PerspectiveCamera(42, aspect, 0.1, 50);

      // Build texture from preloaded image (fallback to warm canvas if missing)
      const im = g.img(p.src);
      let tex;
      if (im) {
        tex = new THREE.Texture(im);
        tex.colorSpace = THREE.SRGBColorSpace;
        tex.needsUpdate = true;
      } else {
        const fc = document.createElement('canvas');
        fc.width = 64; fc.height = 64;
        const fx = fc.getContext('2d');
        fx.fillStyle = '#2A180D'; fx.fillRect(0, 0, 64, 64);
        tex = new THREE.CanvasTexture(fc);
      }

      // Oversized 3D relief plane so orbiting/tilting never exposes black borders
      const planeH = 2.95;
      const planeW = planeH * aspect * 1.15;
      const geo = new THREE.PlaneGeometry(planeW, planeH, 64, 96);
      const mat = new THREE.ShaderMaterial({
        uniforms: {
          uMap: { value: tex },
          uTime: { value: 0 },
          uDepth: { value: p.depth ?? 0.36 },
          uWind: { value: p.wind ? 1.0 : 0.0 },
          uWater: { value: p.water ? 1.0 : 0.0 },
          uFlicker: { value: p.flicker ? 1.0 : 0.0 },
          uPulse: { value: 0 },
        },
        vertexShader: VERT,
        fragmentShader: FRAG,
      });
      const relief = new THREE.Mesh(geo, mat);
      scene.add(relief);

      const updaters = [];
      const r = rng(1674 + (p.src ? p.src.length * 37 : 0));

      // 1. Volumetric golden sunbeams (3D additive planes)
      if (p.rays) {
        const rTex = makeRayTex();
        const raySpecs = [
          { x: 0.42, y: 0.72, z: 0.58, rot: -0.42, sx: 0.75, sy: 2.3, ph: 0.0 },
          { x: 0.14, y: 0.78, z: 0.64, rot: -0.28, sx: 0.58, sy: 2.1, ph: 1.7 },
          { x: 0.62, y: 0.66, z: 0.52, rot: -0.56, sx: 0.64, sy: 2.0, ph: 3.1 },
        ];
        for (const s of raySpecs) {
          const rm = new THREE.MeshBasicMaterial({
            map: rTex,
            transparent: true,
            opacity: 0.24,
            blending: THREE.AdditiveBlending,
            depthWrite: false,
          });
          const m = new THREE.Mesh(new THREE.PlaneGeometry(s.sx, s.sy), rm);
          m.position.set(s.x, s.y, s.z);
          m.rotation.z = s.rot;
          scene.add(m);
          updaters.push((t) => {
            rm.opacity = 0.14 + 0.12 * (0.5 + 0.5 * Math.sin(t * 1.4 + s.ph));
            m.rotation.z = s.rot + Math.sin(t * 0.5 + s.ph) * 0.04;
          });
        }
      }

      // 2. Drifting 3D valley mist / monsoon clouds
      if (p.mist) {
        const mTex = makeMistTex();
        const mists = [];
        for (let i = 0; i < 8; i++) {
          const mm = new THREE.MeshBasicMaterial({
            map: mTex,
            transparent: true,
            opacity: 0.22 + r() * 0.16,
            depthWrite: false,
          });
          const sc = 0.9 + r() * 0.9;
          const m = new THREE.Mesh(new THREE.PlaneGeometry(sc * 1.6, sc * 0.75), mm);
          const x0 = -1.1 + r() * 2.2, y0 = -0.88 + r() * 0.78, z0 = 0.42 + r() * 0.45;
          const spd = 0.05 + r() * 0.08;
          m.position.set(x0, y0, z0);
          scene.add(m);
          mists.push({ m, x0, y0, spd, ph: r() * 6.28 });
        }
        updaters.push((t) => {
          for (const d of mists) {
            const x = ((d.x0 + t * d.spd + 1.4) % 2.8) - 1.4;
            d.m.position.x = x;
            d.m.position.y = d.y0 + Math.sin(t * 0.7 + d.ph) * 0.03;
          }
        });
      }

      // 3. Rising sacred incense / torch smoke wisps
      if (p.smoke) {
        const sTex = makeRadialTex([
          [0, 'rgba(255,232,204,0.22)'],
          [0.45, 'rgba(220,190,160,0.09)'],
          [1, 'rgba(200,170,140,0)'],
        ]);
        const wisps = [];
        for (let i = 0; i < 12; i++) {
          const sm = new THREE.SpriteMaterial({
            map: sTex,
            transparent: true,
            opacity: 0.25,
            depthWrite: false,
          });
          const sp = new THREE.Sprite(sm);
          const base = {
            x: (r() - 0.5) * 0.85,
            y0: -0.75 + r() * 0.5,
            z: 0.45 + r() * 0.4,
            spd: 0.16 + r() * 0.14,
            ph: r() * 6.28,
            sc: 0.28 + r() * 0.34,
          };
          scene.add(sp);
          wisps.push({ sp, sm, ...base });
        }
        updaters.push((t) => {
          for (const w of wisps) {
            const cyc = ((t * w.spd + w.ph * 0.2) % 1.4);
            w.sp.position.set(
              w.x + Math.sin(t * 1.3 + w.ph) * 0.09,
              w.y0 + cyc * 0.95,
              w.z
            );
            const s = w.sc * (0.7 + cyc * 0.8);
            w.sp.scale.set(s, s * 1.25, 1);
            w.sm.opacity = Math.sin(clamp(cyc / 1.4) * Math.PI) * 0.32;
          }
        });
      }

      // 4. Rising 3D glowing golden/saffron fire embers
      if (p.embers) {
        const eTex = makeRadialTex([
          [0, 'rgba(255,248,200,1)'],
          [0.3, 'rgba(255,158,36,0.9)'],
          [0.7, 'rgba(255,80,10,0.35)'],
          [1, 'rgba(255,60,0,0)'],
        ]);
        const embers = [];
        const count = 90;
        for (let i = 0; i < count; i++) {
          const em = new THREE.SpriteMaterial({
            map: eTex,
            transparent: true,
            blending: THREE.AdditiveBlending,
            depthWrite: false,
          });
          const sp = new THREE.Sprite(em);
          const z = 0.38 + r() * 0.95;
          const sz = (0.011 + r() * 0.021) * (0.65 + z * 0.45);
          sp.scale.set(sz, sz, 1);
          scene.add(sp);
          embers.push({
            sp,
            em,
            x0: (r() - 0.5) * 1.55,
            y0: -1.15 + r() * 2.3,
            z,
            spd: 0.16 + r() * 0.32,
            drift: (r() - 0.3) * 0.14,
            ph: r() * 6.28,
          });
        }
        updaters.push((t) => {
          for (const e of embers) {
            const y = ((e.y0 + t * e.spd + 1.25) % 2.5) - 1.25;
            const x = e.x0 + Math.sin(t * 2.1 + e.ph) * 0.08 + t * e.drift * 0.25;
            e.sp.position.set(((x + 0.9) % 1.8) - 0.9, y, e.z);
            e.em.opacity = (0.45 + 0.55 * Math.sin(t * 5.2 + e.ph) ** 2) * (1.0 - smooth(Math.abs(y) / 1.25));
          }
        });
      }

      // 5. Fluttering 3D marigold petals (Raigad Coronation / celebration)
      if (p.petals) {
        const pGeo = new THREE.PlaneGeometry(0.045, 0.028);
        const cols = ['#FF8C00', '#FFA800', '#FFD166', '#FF6B00'];
        const petals = [];
        for (let i = 0; i < 55; i++) {
          const pm = new THREE.MeshBasicMaterial({
            color: cols[i % cols.length],
            side: THREE.DoubleSide,
            transparent: true,
            opacity: 0.88,
          });
          const m = new THREE.Mesh(pGeo, pm);
          scene.add(m);
          petals.push({
            m,
            x0: (r() - 0.5) * 1.45,
            y0: -1.1 + r() * 2.2,
            z: 0.45 + r() * 0.85,
            spd: 0.14 + r() * 0.22,
            ph: r() * 6.28,
            rx: 1.5 + r() * 3.0,
            ry: 1.2 + r() * 2.6,
          });
        }
        updaters.push((t) => {
          for (const pt of petals) {
            const y = 1.15 - ((1.15 - pt.y0 + t * pt.spd) % 2.3);
            pt.m.position.set(
              pt.x0 + Math.sin(t * 1.6 + pt.ph) * 0.12,
              y,
              pt.z + Math.cos(t * 1.2 + pt.ph) * 0.06
            );
            pt.m.rotation.set(t * pt.rx + pt.ph, t * pt.ry, Math.sin(t + pt.ph));
          }
        });
      }

      return { scene, camera, mat, updaters };
    },
    render(g, t, dur, p, st) {
      const c = g.ctx, W = c.canvas.width, H = c.canvas.height;
      const u = clamp(t / Math.max(dur, 0.01));
      const k = smooth(u);

      // Beat-synced subtle zoom & warmth pulse
      const bpm = p.bpm || 0;
      const beatPhase = bpm > 0 ? (t * bpm / 60) % 1 : 0;
      const pulse = bpm > 0 ? Math.exp(-beatPhase * 6.5) : 0;

      // Update shader uniforms & 3D particle layers
      st.mat.uniforms.uTime.value = t;
      st.mat.uniforms.uPulse.value = pulse;
      for (const fn of st.updaters) fn(t);

      // 3D perspective camera trajectory
      const mot = MOTIONS[p.motion] || MOTIONS.push_in;
      const cx = lerp(mot.from[0], mot.to[0], k);
      const cy = lerp(mot.from[1], mot.to[1], k);
      const cz = lerp(mot.from[2], mot.to[2], k) - pulse * 0.035;
      const ry = lerp(mot.from[3], mot.to[3], k) * Math.PI / 180;
      const rx = lerp(mot.from[4], mot.to[4], k) * Math.PI / 180;

      // Subtle cinematic handheld breathing
      st.camera.position.set(
        cx + Math.sin(t * 1.1) * 0.012,
        cy + Math.cos(t * 0.9) * 0.008,
        cz
      );
      st.camera.lookAt(
        Math.sin(ry) * 0.25,
        Math.sin(rx) * 0.22,
        0.15
      );

      R.render(st.scene, st.camera);
      c.drawImage(R.domElement, 0, 0, W, H);

      // Top & bottom subtle gradient scrims so Marathi OST and karaoke captions stay razor sharp
      const topG = c.createLinearGradient(0, 0, 0, 340);
      topG.addColorStop(0, 'rgba(10,5,3,0.72)');
      topG.addColorStop(1, 'rgba(10,5,3,0)');
      c.fillStyle = topG;
      c.fillRect(0, 0, W, 340);

      const botG = c.createLinearGradient(0, H - 520, 0, H);
      botG.addColorStop(0, 'rgba(10,5,3,0)');
      botG.addColorStop(0.55, 'rgba(10,5,3,0.58)');
      botG.addColorStop(1, 'rgba(10,5,3,0.88)');
      c.fillStyle = botG;
      c.fillRect(0, H - 520, W, 520);

      // Subtle glowing label above caption safe zone
      const { stage: S } = g;
      if (p.label) {
        const a = g.prog(t, 0.25, 0.75);
        g.text(p.label, S.cx, H - 455, {
          size: 56,
          weight: 800,
          alpha: a,
          color: '#FFF8EE',
          glow: 18,
          maxWidth: W - 120,
        });
      }
      if (p.credit) {
        g.text(p.credit, W - 44, H - 62, {
          size: 20,
          weight: 600,
          align: 'right',
          color: 'rgba(255,244,224,0.55)',
        });
      }
    },
  });
})();
