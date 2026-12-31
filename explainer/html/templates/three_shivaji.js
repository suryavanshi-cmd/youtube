/* three_shivaji — Real Three.js (WebGL) stylized cartoon-realistic 3D character animation.
 * Original procedural articulated 3D characters (Chhatrapati Shivaji Maharaj, Rajmata Jijabai,
 * Maratha Mavala warriors, noble white warhorse) + 3D Sahyadri forts, Raireshwar temple,
 * Sindhudurg sea fort & rocking warships, Raigad golden Sinhasan throne, vertex-animated
 * saffron Bhagwa flag, animated ocean waves, flickering torches, mist, embers & marigold petals.
 * Toon-shaded with inverted-hull outlines. Pure function of t: seeded RNG, zero cross-frame state.
 *
 * params: {
 *   mode: "horse_ride"|"shivneri_dawn"|"raireshwar_oath"|"pratapgad_battle"|"maratha_navy"|"raigad_coronation"|"bhagwa_flag",
 *   cam?: { from:[azDeg, elDeg, dist, lookY], to:[...] },
 *   bpm?: number,
 *   label?: string,
 *   credit?: string
 * }
 */
(function () {
  let THREE = null, R = null;
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const smooth = (u) => u * u * (3 - 2 * u);
  const outCubic = (u) => 1 - Math.pow(1 - clamp(u), 3);
  function blinkFactor(t, offset = 0) {
    const cyc = (t + offset) % 3.45;
    if (cyc > 3.22 && cyc < 3.38) return 1 - 0.92 * Math.sin(((cyc - 3.22) / 0.16) * Math.PI);
    return 1;
  }
  const rng = (seed) => () => {
    seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };

  function glowTex(inner, outer) {
    const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
    const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, inner); g.addColorStop(1, outer);
    x.fillStyle = g; x.fillRect(0, 0, 128, 128);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  }

  function skyTex(top, mid, bottom) {
    const c = document.createElement('canvas'); c.width = 8; c.height = 256; const x = c.getContext('2d');
    const g = x.createLinearGradient(0, 0, 0, 256);
    g.addColorStop(0, top); g.addColorStop(0.55, mid); g.addColorStop(1, bottom);
    x.fillStyle = g; x.fillRect(0, 0, 8, 256);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  }

  function makePalette() {
    const grad = new THREE.DataTexture(new Uint8Array([85, 150, 212, 255]), 4, 1, THREE.RedFormat);
    grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true;
    const toon = (c, o = {}) => new THREE.MeshToonMaterial(Object.assign({ color: c, gradientMap: grad }, o));
    const OUT = new THREE.ShaderMaterial({
      side: THREE.BackSide, uniforms: { w: { value: 0.011 } },
      vertexShader: 'uniform float w; void main(){ gl_Position = projectionMatrix*modelViewMatrix*vec4(position+normal*w,1.0); }',
      fragmentShader: 'void main(){ gl_FragColor = vec4(0.11,0.05,0.025,1.0); }',
    });
    const grp = (parent, pos = [0, 0, 0], rot = [0, 0, 0]) => {
      const g = new THREE.Group(); g.position.set(...pos); g.rotation.set(...rot); parent.add(g); return g;
    };
    const mk = (geo, mat, parent, pos = [0, 0, 0], rot = [0, 0, 0], scl = [1, 1, 1], outline = true) => {
      const m = new THREE.Mesh(geo, mat);
      m.position.set(...pos); m.rotation.set(...rot); m.scale.set(...scl);
      m.castShadow = true; m.receiveShadow = true;
      parent.add(m);
      if (outline) m.add(new THREE.Mesh(geo, OUT));
      return m;
    };
    const capsule = (len, r) => new THREE.CapsuleGeometry(r, Math.max(0.001, len - 2 * r), 6, 14);
    const sph = (r, w = 18, h = 12) => new THREE.SphereGeometry(r, w, h);
    const ring = (r, tube) => new THREE.TorusGeometry(r, tube, 8, 24);
    return {
      toon, OUT, grp, mk, capsule, sph, ring,
      M: {
        skin: toon('#D59B6F'), skinD: toon('#B87B50'),
        cream: toon('#F7EFE0'), creamD: toon('#E2D2B8'),
        saffron: toon('#F26B1D', { emissive: '#3D1500' }),
        saffronB: toon('#FF851B', { emissive: '#5A2000' }),
        crimson: toon('#9E1B1B', { emissive: '#2A0505' }),
        maroon: toon('#7A1626', { emissive: '#220408' }),
        gold: toon('#FFD152', { emissive: '#6E4700' }),
        pearl: toon('#FFF9EE', { emissive: '#443E32' }),
        dark: toon('#1B1310'), hair: toon('#1D1614'),
        white: toon('#FAF8F2'), horseW: toon('#F2EFE9'), horseD: toon('#D5CFC4'),
        steel: toon('#D9E2EC', { emissive: '#2B3A4A' }),
        wood: toon('#6E4323'), woodD: toon('#4A2B15'),
        stone: toon('#7B6B5B'), stoneD: toon('#54473B'), stoneL: toon('#9A8876'),
        grass: toon('#3E6B38'), rock: toon('#5C4A3B'),
        marigold: toon('#FF9B00', { emissive: '#552800' }),
        cavity: toon('#3A0B10'),
      },
    };
  }

  // ---------------------------------------------------------------- Articulated Chhatrapati Shivaji Maharaj
  function buildShivaji(scene, P, opts = {}) {
    const { grp, mk, capsule, sph, ring, M } = P;
    const young = !!opts.young;
    const root = grp(scene);
    if (young) root.scale.setScalar(0.82);
    const body = grp(root);

    // Flared Angarkha lower coat + golden trim
    mk(new THREE.CylinderGeometry(0.24, 0.42, 0.68, 24), M.cream, body, [0, -0.22, 0], [0, 0, 0], [1.05, 1, 0.92]);
    mk(ring(0.41, 0.025), M.gold, body, [0, -0.54, 0], [Math.PI / 2, 0, 0], [1.05, 0.92, 1]);
    // Saffron Kamarbandh (royal waist sash)
    mk(new THREE.CylinderGeometry(0.255, 0.265, 0.16, 22), M.saffron, body, [0, 0.06, 0], [0, 0, 0], [1.05, 1, 0.92]);
    mk(ring(0.26, 0.024), M.gold, body, [0, 0.13, 0], [Math.PI / 2, 0, 0], [1.05, 0.92, 1]);

    // Spine + Chest Angarkha + Saffron Shela sash + Pearl Kantha necklaces
    const spine = grp(body, [0, 0.12, 0]);
    mk(capsule(0.76, 0.235), M.cream, spine, [0, 0.38, 0], [0, 0, 0], [1.14, 1, 0.84]);
    // Diagonal saffron Shela draped across torso + continuous vertex-waving tail cloth behind shoulder
    mk(new THREE.BoxGeometry(0.14, 0.72, 0.44), M.saffron, spine, [0.02, 0.4, 0.02], [0, 0, 0.45]);
    mk(new THREE.BoxGeometry(0.16, 0.05, 0.46), M.gold, spine, [0.02, 0.4, 0.02], [0, 0, 0.45], [1, 1, 1], false);
    const shelaTail = grp(spine, [-0.19, 0.68, -0.14]);
    const stL = 0.68;
    const stGeo = new THREE.PlaneGeometry(0.16, stL, 2, 10);
    stGeo.translate(0, -stL / 2, 0);
    const stPa = stGeo.attributes.position;
    const stBase = new Float32Array(stPa.array.length);
    for (let i = 0; i < stPa.count; i++) {
      const v = clamp(-stPa.getY(i) / stL);
      stPa.setZ(i, stPa.getZ(i) - 0.12 * v);
      stBase[i * 3] = stPa.getX(i); stBase[i * 3 + 1] = stPa.getY(i); stBase[i * 3 + 2] = stPa.getZ(i);
    }
    stGeo.computeVertexNormals();
    const stMat = new THREE.MeshStandardMaterial({ color: '#F26B1D', emissive: '#3D1500', roughness: 0.55, side: THREE.DoubleSide });
    const stMesh = new THREE.Mesh(stGeo, stMat); stMesh.castShadow = true; shelaTail.add(stMesh);
    shelaTail.update = (t, spd) => {
      for (let i = 0; i < stPa.count; i++) {
        const v = clamp(-stBase[i * 3 + 1] / stL);
        stPa.setZ(i, stBase[i * 3 + 2] + Math.sin(v * 4.0 - t * spd) * 0.12 * v);
        stPa.setX(i, stBase[i * 3] + Math.cos(v * 2.8 - t * spd * 0.8) * 0.045 * v);
      }
      stPa.needsUpdate = true; stGeo.computeVertexNormals();
    };
    // Pearl necklaces (kantha)
    mk(ring(0.18, 0.022), M.pearl, spine, [0, 0.70, 0.05], [1.22, 0, 0]);
    mk(ring(0.21, 0.018), M.gold, spine, [0, 0.63, 0.06], [1.15, 0, 0]);
    // Neck
    mk(new THREE.CylinderGeometry(0.085, 0.1, 0.16, 14), M.skin, spine, [0, 0.82, 0]);

    // Head + Expressive Face + Eyes/Brows/Mouth + Beard + Royal Jiretop with Kalgi & Plume
    const head = grp(spine, [0, 1.0, 0]);
    mk(sph(0.205, 22, 16), M.skin, head, [0, 0, 0], [0, 0, 0], [0.96, 1.05, 0.96]);
    const eyes = [], brows = [];
    for (const s of [-1, 1]) {
      const eg = grp(head, [0.072 * s, 0.03, 0.175]);
      mk(sph(0.036, 12, 10), M.white, eg, [0, 0, 0], [0, 0, 0], [1.15, 0.88, 0.5], false);
      mk(sph(0.02, 10, 8), M.dark, eg, [0.001 * s, -0.002, 0.017], [0, 0, 0], [1, 1, 0.5], false);
      mk(sph(0.009, 8, 6), M.white, eg, [0.008 * s, 0.008, 0.024], [0, 0, 0], [1, 1, 0.5], false);
      eyes.push(eg);
      const bg = grp(head, [0.074 * s, 0.078, 0.178]);
      mk(capsule(0.09, 0.014), M.hair, bg, [0, 0, 0], [0, 0, Math.PI / 2 - 0.14 * s], [1, 1, 0.7], false);
      brows.push(bg);
      mk(sph(0.045, 10, 8), M.skinD, head, [0.195 * s, 0.0, -0.01], [0, 0, 0], [0.45, 1.0, 0.75]);
      mk(sph(0.02, 8, 8), M.pearl, head, [0.205 * s, -0.045, 0.0], [0, 0, 0], [1, 1, 1], false);
    }
    // Nose & Chandrakor crimson tilak
    mk(new THREE.ConeGeometry(0.026, 0.075, 8), M.skinD, head, [0, -0.01, 0.20], [Math.PI * 0.45, 0, 0], [1, 1, 1], false);
    mk(new THREE.TorusGeometry(0.025, 0.008, 6, 14, Math.PI), M.crimson, head, [0, 0.095, 0.192], [0, 0, Math.PI], [1, 0.9, 1], false);
    const mouth = mk(sph(0.024, 12, 10), M.cavity, head, [0, -0.08, 0.184], [0, 0, 0], [1.2, 0.25, 0.4], false);
    mouth.visible = false;
    if (!young) {
      // Proud Maratha moustache & neat regal beard
      mk(new THREE.TorusGeometry(0.055, 0.016, 6, 14, Math.PI), M.hair, head, [0, -0.068, 0.175], [0, 0, 0], [1.2, 0.8, 1], false);
      mk(sph(0.14, 16, 12), M.hair, head, [0, -0.105, 0.065], [0, 0, 0], [1.05, 0.9, 0.95], false);
    } else {
      mk(new THREE.TorusGeometry(0.032, 0.008, 6, 12, Math.PI), M.crimson, head, [0, -0.08, 0.185], [0, 0, Math.PI], [1.1, 0.7, 1], false);
    }
    // Royal Jiretop / Pagadi headgear
    mk(ring(0.205, 0.045), M.saffron, head, [0, 0.125, -0.01], [Math.PI / 2 - 0.1, 0, 0], [1.02, 1.08, 1]);
    mk(ring(0.21, 0.022), M.gold, head, [0, 0.155, -0.01], [Math.PI / 2 - 0.1, 0, 0], [1.02, 1.06, 1]);
    mk(new THREE.CylinderGeometry(0.13, 0.195, 0.18, 18), M.cream, head, [0, 0.22, -0.02]);
    mk(new THREE.ConeGeometry(0.13, 0.12, 16), M.gold, head, [0, 0.35, -0.02]);
    // Kalgi jewel + white royal feather plume
    mk(sph(0.032, 10, 8), M.crimson, head, [0, 0.22, 0.175]);
    const plume = grp(head, [0, 0.26, 0.15]);
    mk(capsule(0.24, 0.032), M.white, plume, [0, 0.1, -0.04], [-0.45, 0, 0.12], [0.7, 1.1, 1.2]);

    // Articulated Arms + Wrists + Fingers
    function arm(side) {
      const sh = grp(spine, [0.35 * side, 0.65, 0]);
      mk(sph(0.105), M.cream, sh);
      mk(capsule(0.36, 0.078), M.cream, sh, [0, -0.18, 0]);
      const el = grp(sh, [0, -0.36, 0]);
      mk(sph(0.072), M.creamD, el);
      mk(capsule(0.33, 0.065), M.cream, el, [0, -0.16, 0]);
      mk(ring(0.066, 0.016), M.gold, el, [0, -0.29, 0], [Math.PI / 2, 0, 0]);
      const hand = grp(el, [0, -0.34, 0]);
      mk(sph(0.064), M.skin, hand, [0, 0, 0], [0, 0, 0], [0.95, 1.1, 0.72]);
      const fingers = [];
      for (let f = 0; f < 4; f++) {
        const fg = grp(hand, [(f - 1.5) * 0.024 * side, -0.044, 0.01]);
        mk(capsule(0.062, 0.012), M.skin, fg, [0, -0.028, 0], [0, 0, 0], [1, 1, 1], false);
        fingers.push(fg);
      }
      const thumb = grp(hand, [-0.048 * side, -0.02, 0.024]);
      mk(capsule(0.052, 0.013), M.skin, thumb, [0, -0.022, 0], [0, 0, 0.5 * side], [1, 1, 1], false);
      return { sh, el, hand, fingers, thumb };
    }
    const L = arm(1), Rr = arm(-1);

    // Bhavani Talwar (curved Maratha sword in right hand)
    const sword = grp(Rr.hand, [0, -0.02, 0.04], [Math.PI * 0.45, 0, 0]);
    mk(new THREE.CylinderGeometry(0.02, 0.022, 0.18, 10), M.gold, sword, [0, 0, 0]);
    mk(new THREE.BoxGeometry(0.14, 0.025, 0.035), M.gold, sword, [0, 0.09, 0]);
    mk(new THREE.BoxGeometry(0.032, 0.78, 0.012), M.steel, sword, [0, 0.49, 0.02], [0.06, 0, 0]);
    mk(new THREE.ConeGeometry(0.022, 0.12, 6), M.steel, sword, [0, 0.92, 0.055], [0.12, 0, 0]);

    // Articulated Legs
    function leg(side) {
      const hp = grp(body, [0.15 * side, -0.28, 0]);
      mk(capsule(0.42, 0.095), M.creamD, hp, [0, -0.21, 0]);
      const kn = grp(hp, [0, -0.42, 0]);
      mk(capsule(0.4, 0.075), M.creamD, kn, [0, -0.2, 0]);
      mk(sph(0.085), M.woodD, kn, [0, -0.4, 0.06], [0, 0, 0], [0.9, 0.65, 1.5]);
      return { hp, kn };
    }
    const hL = leg(1), hR = leg(-1);

    return { root, body, spine, head, eyes, brows, mouth, shelaTail, L, Rr, hL, hR, sword, plume };
  }

  // ---------------------------------------------------------------- Articulated Rajmata Jijabai
  function buildJijabai(scene, P) {
    const { grp, mk, capsule, sph, ring, M } = P;
    const root = grp(scene);
    const body = grp(root);
    // Royal Maroon & Gold Nauvari Saree
    mk(new THREE.CylinderGeometry(0.22, 0.42, 1.05, 24), M.maroon, body, [0, -0.42, 0]);
    mk(ring(0.41, 0.03), M.gold, body, [0, -0.92, 0], [Math.PI / 2, 0, 0]);
    const spine = grp(body, [0, 0.1, 0]);
    mk(capsule(0.66, 0.2), M.maroon, spine, [0, 0.33, 0], [0, 0, 0], [1.02, 1, 0.82]);
    // Golden saree pallu drape
    mk(new THREE.BoxGeometry(0.14, 0.68, 0.38), M.gold, spine, [-0.04, 0.34, 0.02], [0, 0, -0.35], [1, 1, 1], false);
    mk(ring(0.15, 0.018), M.gold, spine, [0, 0.64, 0.04], [1.2, 0, 0]);
    mk(new THREE.CylinderGeometry(0.07, 0.085, 0.14, 14), M.skin, spine, [0, 0.72, 0]);

    const head = grp(spine, [0, 0.89, 0]);
    mk(sph(0.185, 20, 14), M.skin, head, [0, 0, 0], [0, 0, 0], [0.95, 1.04, 0.95]);
    mk(sph(0.19, 18, 12), M.hair, head, [0, 0.04, -0.04]);
    mk(sph(0.095, 12, 10), M.hair, head, [0, -0.02, -0.2]); // Traditional Marathi Ambada bun
    mk(ring(0.095, 0.016), M.marigold, head, [0, -0.02, -0.19], [0, 0, 0], [1, 1, 1], false);
    // Maroon pallu veil over head (raised cleanly above eyebrows & kumkum bindi)
    mk(new THREE.SphereGeometry(0.21, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.44), M.maroon, head, [0, 0.045, -0.03]);
    const eyes = [];
    for (const s of [-1, 1]) {
      const eg = grp(head, [0.065 * s, 0.02, 0.16]);
      mk(sph(0.032), M.white, eg, [0, 0, 0], [0, 0, 0], [1.1, 0.85, 0.5], false);
      mk(sph(0.018), M.dark, eg, [0.001 * s, -0.002, 0.015], [0, 0, 0], [1, 1, 0.5], false);
      mk(sph(0.008), M.white, eg, [0.007 * s, 0.007, 0.022], [0, 0, 0], [1, 1, 0.5], false);
      eyes.push(eg);
    }
    mk(sph(0.022), M.crimson, head, [0, 0.075, 0.178], [0, 0, 0], [1, 1, 0.4], false); // Kumkum bindi
    mk(new THREE.TorusGeometry(0.028, 0.007, 6, 12, Math.PI), M.crimson, head, [0, -0.065, 0.174], [0, 0, Math.PI], [1.1, 0.7, 1], false);
    const jijaMouth = mk(sph(0.022), M.cavity, head, [0, -0.072, 0.172], [0, 0, 0], [1.2, 0.25, 0.4], false);
    jijaMouth.visible = false;

    function arm(side) {
      const sh = grp(spine, [0.29 * side, 0.56, 0]);
      mk(capsule(0.32, 0.065), M.maroon, sh, [0, -0.16, 0]);
      const el = grp(sh, [0, -0.32, 0]);
      mk(capsule(0.29, 0.055), M.skin, el, [0, -0.14, 0]);
      mk(ring(0.058, 0.014), M.gold, el, [0, -0.25, 0], [Math.PI / 2, 0, 0]);
      const hand = grp(el, [0, -0.29, 0]);
      mk(sph(0.054), M.skin, hand, [0, 0, 0], [0, 0, 0], [0.95, 1.1, 0.7]);
      const fingers = [];
      for (let f = 0; f < 4; f++) {
        const fg = grp(hand, [(f - 1.5) * 0.02 * side, -0.038, 0.008]);
        mk(capsule(0.052, 0.01), M.skin, fg, [0, -0.022, 0], [0, 0, 0], [1, 1, 1], false);
        fingers.push(fg);
      }
      return { sh, el, hand, fingers };
    }
    return { root, body, spine, head, eyes, mouth: jijaMouth, L: arm(1), Rr: arm(-1) };
  }

  // ---------------------------------------------------------------- Articulated Maratha Mavala Warrior
  function buildMavala(scene, P, opts = {}) {
    const { grp, mk, capsule, sph, ring, M } = P;
    const root = grp(scene);
    const body = grp(root);
    const turbanMat = opts.turban === 'white' ? M.cream : M.saffron;
    mk(new THREE.CylinderGeometry(0.21, 0.34, 0.62, 18), M.creamD, body, [0, -0.22, 0]);
    mk(new THREE.CylinderGeometry(0.22, 0.23, 0.13, 18), M.saffron, body, [0, 0.05, 0]);
    const spine = grp(body, [0, 0.1, 0]);
    mk(capsule(0.7, 0.21), M.cream, spine, [0, 0.35, 0], [0, 0, 0], [1.08, 1, 0.82]);
    mk(new THREE.CylinderGeometry(0.078, 0.09, 0.14, 12), M.skin, spine, [0, 0.74, 0]);

    const head = grp(spine, [0, 0.91, 0]);
    mk(sph(0.185, 16, 12), M.skin, head);
    const eyes = [];
    for (const s of [-1, 1]) {
      const eg = grp(head, [0.065 * s, 0.025, 0.16]);
      mk(sph(0.03), M.white, eg, [0, 0, 0], [0, 0, 0], [1.1, 0.85, 0.5], false);
      mk(sph(0.017), M.dark, eg, [0.001 * s, -0.001, 0.013], [0, 0, 0], [1, 1, 0.5], false);
      eyes.push(eg);
    }
    mk(new THREE.TorusGeometry(0.048, 0.014, 6, 12, Math.PI), M.hair, head, [0, -0.055, 0.16], [0, 0, 0], [1.15, 0.8, 1], false);
    // Traditional Mavala Pheta turban
    mk(ring(0.19, 0.055), turbanMat, head, [0, 0.11, -0.01], [Math.PI / 2 - 0.12, 0, 0.12]);
    mk(sph(0.17, 14, 10), turbanMat, head, [0, 0.16, -0.02], [0, 0, 0], [1.05, 0.7, 1.05]);

    function arm(side) {
      const sh = grp(spine, [0.31 * side, 0.58, 0]);
      mk(capsule(0.33, 0.07), M.cream, sh, [0, -0.16, 0]);
      const el = grp(sh, [0, -0.33, 0]);
      mk(capsule(0.3, 0.06), M.cream, el, [0, -0.15, 0]);
      const hand = grp(el, [0, -0.31, 0]);
      mk(sph(0.065), M.skin, hand);
      return { sh, el, hand };
    }
    const L = arm(1), Rr = arm(-1);

    // Optional flaming Mashal torch in left hand
    let flame = null;
    if (opts.torch) {
      const tr = grp(L.hand, [0, 0, 0.04], [Math.PI * 0.42, 0, 0]);
      mk(new THREE.CylinderGeometry(0.025, 0.032, 0.65, 10), M.wood, tr, [0, 0.25, 0]);
      mk(new THREE.CylinderGeometry(0.065, 0.035, 0.14, 12), M.dark, tr, [0, 0.58, 0]);
      const flTex = glowTex('rgba(255,245,170,1)', 'rgba(255,95,0,0)');
      flame = new THREE.Sprite(new THREE.SpriteMaterial({
        map: flTex, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false,
      }));
      flame.scale.set(0.55, 0.72, 1);
      flame.position.set(0, 0.76, 0);
      tr.add(flame);
    }

    // Articulated Hip & Knee Legs
    function mLeg(side) {
      const hp = grp(body, [0.13 * side, -0.28, 0]);
      mk(capsule(0.38, 0.088), M.creamD, hp, [0, -0.19, 0]);
      const kn = grp(hp, [0, -0.38, 0]);
      mk(capsule(0.36, 0.072), M.creamD, kn, [0, -0.18, 0]);
      mk(sph(0.075), M.woodD, kn, [0, -0.36, 0.05], [0, 0, 0], [0.9, 0.65, 1.45]);
      return { hp, kn };
    }
    const hL = mLeg(1), hR = mLeg(-1);
    return { root, body, spine, head, eyes, L, Rr, hL, hR, flame };
  }

  // ---------------------------------------------------------------- Articulated Noble White Maratha Warhorse
  function buildHorse(scene, P) {
    const { grp, mk, capsule, sph, M } = P;
    const root = grp(scene);
    const body = grp(root, [0, 1.25, 0]);

    // Muscular barrel torso
    mk(capsule(1.55, 0.42), M.horseW, body, [0, 0, 0], [Math.PI / 2, 0, 0], [0.92, 1.0, 1.02]);
    // Ornate Royal Crimson & Gold Saddlecloth
    mk(new THREE.CylinderGeometry(0.45, 0.46, 0.72, 20), M.crimson, body, [0, 0.04, 0.02], [Math.PI / 2, 0, 0], [0.96, 1, 1.04]);
    mk(new THREE.BoxGeometry(0.86, 0.1, 0.78), M.gold, body, [0, -0.34, 0.02], [0, 0, 0], [1, 1, 1], false);

    // Articulated Neck + Head + Flowing Mane + Twitching Ears + Blinking Eyes + Bridle
    const neck = grp(body, [0, 0.22, 0.62]);
    mk(capsule(0.82, 0.21), M.horseW, neck, [0, 0.32, 0.18], [0.42, 0, 0], [0.82, 1, 1.05]);
    const mane = [];
    for (let i = 0; i < 5; i++) {
      mane.push(mk(sph(0.11, 10, 8), M.horseD, neck, [0, 0.15 + i * 0.14, 0.0 + i * 0.05], [0, 0, 0], [0.55, 1.1, 1.2], false));
    }
    const head = grp(neck, [0, 0.68, 0.34]);
    mk(capsule(0.56, 0.145), M.horseW, head, [0, -0.06, 0.2], [1.18, 0, 0], [0.85, 1.0, 0.9]);
    // Ears & Blinking Eyes
    const eyes = [], ears = [];
    for (const s of [-1, 1]) {
      const ear = grp(head, [0.08 * s, 0.13, 0.01]);
      mk(new THREE.ConeGeometry(0.05, 0.18, 8), M.horseW, ear, [0, 0.05, 0.01], [-0.15, 0, -0.2 * s]);
      ears.push(ear);
      const eg = grp(head, [0.115 * s, 0.02, 0.16]);
      mk(sph(0.032), M.dark, eg, [0, 0, 0], [0, 0, 0], [0.6, 1, 1], false);
      eyes.push(eg);
    }
    // Golden bridle strap (flush around muzzle)
    mk(new THREE.TorusGeometry(0.132, 0.016, 6, 18), M.gold, head, [0, -0.07, 0.23], [Math.PI * 0.38, 0, 0], [0.88, 1.0, 1]);

    // 2-Segment Articulated Flowing Horse Tail
    const tail = grp(body, [0, 0.14, -0.74]);
    mk(capsule(0.46, 0.1), M.horseD, tail, [0, -0.22, -0.08], [-0.32, 0, 0], [0.85, 1.0, 1.1]);
    const tailTip = grp(tail, [0, -0.4, -0.16]);
    mk(capsule(0.46, 0.085), M.horseD, tailTip, [0, -0.2, -0.06], [-0.25, 0, 0], [0.85, 1.0, 1.05]);

    // 4 Articulated Legs (upper + lower + hoof)
    function hLeg(x, z) {
      const hip = grp(body, [x, -0.22, z]);
      mk(capsule(0.58, 0.115), M.horseW, hip, [0, -0.28, 0]);
      const kn = grp(hip, [0, -0.56, 0]);
      mk(capsule(0.54, 0.085), M.horseW, kn, [0, -0.26, 0]);
      mk(new THREE.CylinderGeometry(0.075, 0.095, 0.12, 10), M.dark, kn, [0, -0.54, 0.02]);
      return { hip, kn };
    }
    const FL = hLeg(0.24, 0.52), FR = hLeg(-0.24, 0.52);
    const BL = hLeg(0.24, -0.52), BR = hLeg(-0.24, -0.52);

    return { root, body, neck, head, eyes, ears, mane, tail, tailTip, FL, FR, BL, BR };
  }

  // ---------------------------------------------------------------- Vertex-Animated 3D Saffron Bhagwa Flag
  function buildBhagwaFlag(scene, P, pos = [0, 0, 0], scale = 1.0) {
    const { grp, mk, M } = P;
    const g = grp(scene, pos);
    g.scale.setScalar(scale);
    // Wooden pole + golden Kalash finial
    mk(new THREE.CylinderGeometry(0.045, 0.06, 4.4, 12), M.wood, g, [0, 2.2, 0]);
    mk(new THREE.ConeGeometry(0.09, 0.28, 12), M.gold, g, [0, 4.5, 0]);

    // Swallowtail saffron cloth mesh (subdivided so vertices wave smoothly!)
    const segX = 24, segY = 12, W = 2.3, H = 1.35;
    const geo = new THREE.PlaneGeometry(W, H, segX, segY);
    geo.translate(W / 2, 0, 0);
    // Carve swallowtail V-notch on the right edge
    const posA = geo.attributes.position;
    const base = new Float32Array(posA.array.length);
    for (let i = 0; i < posA.count; i++) {
      let x = posA.getX(i), y = posA.getY(i);
      const u = x / W; // 0 at pole .. 1 at tip
      const v = Math.abs(y / (H * 0.5)); // 0 at center .. 1 at top/bottom
      if (u > 0.55) {
        const notch = (1 - v) * 0.72 * ((u - 0.55) / 0.45);
        x -= notch;
        posA.setX(i, x);
      }
      base[i * 3] = posA.getX(i);
      base[i * 3 + 1] = posA.getY(i);
      base[i * 3 + 2] = posA.getZ(i);
    }
    const clothMat = new THREE.MeshStandardMaterial({
      color: '#F26419', emissive: '#591C00', roughness: 0.65, side: THREE.DoubleSide,
    });
    const cloth = new THREE.Mesh(geo, clothMat);
    cloth.position.set(0.04, 3.62, 0);
    g.add(cloth);

    const update = (t) => {
      for (let i = 0; i < posA.count; i++) {
        const bx = base[i * 3], by = base[i * 3 + 1];
        const u = clamp(bx / W);
        const z = (Math.sin(bx * 2.8 - t * 6.0 + by * 1.4) * 0.26
                 + Math.sin(bx * 5.2 - t * 9.2) * 0.08) * (u * u);
        const dy = Math.cos(bx * 2.1 - t * 4.5) * 0.07 * u;
        posA.setZ(i, z);
        posA.setY(i, by + dy);
      }
      posA.needsUpdate = true;
      geo.computeVertexNormals();
    };
    return { g, update };
  }

  // ---------------------------------------------------------------- Common Atmospheric Helpers
  function addLightsAndSky(scene, top, mid, bot, sunPos) {
    const sky = new THREE.Mesh(
      new THREE.SphereGeometry(80, 24, 16),
      new THREE.MeshBasicMaterial({ map: skyTex(top, mid, bot), side: THREE.BackSide, depthWrite: false })
    );
    scene.add(sky);
    scene.add(new THREE.HemisphereLight('#FFE4B8', '#332018', 1.15));
    const dl = new THREE.DirectionalLight('#FFD28A', 2.0);
    dl.position.set(sunPos[0], sunPos[1], sunPos[2]);
    dl.castShadow = true;
    dl.shadow.mapSize.set(1024, 1024);
    dl.shadow.camera.near = 1; dl.shadow.camera.far = 30;
    dl.shadow.camera.left = -7; dl.shadow.camera.right = 7;
    dl.shadow.camera.top = 7; dl.shadow.camera.bottom = -7;
    scene.add(dl);
    const rim = new THREE.DirectionalLight('#FF7A24', 0.9);
    rim.position.set(-sunPos[0] * 0.8, 3, -4);
    scene.add(rim);

    // Glowing Sun disc
    const sTex = glowTex('rgba(255,244,195,1)', 'rgba(255,130,30,0)');
    const sun = new THREE.Sprite(new THREE.SpriteMaterial({
      map: sTex, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false,
    }));
    sun.position.set(sunPos[0] * 2.2, sunPos[1] * 1.4, -24);
    sun.scale.set(16, 16, 1);
    scene.add(sun);
  }

  function addEmbers(scene, upd, count = 65, spread = 6) {
    const r = rng(1674);
    const eTex = glowTex('rgba(255,245,190,1)', 'rgba(255,90,0,0)');
    const pts = [];
    for (let i = 0; i < count; i++) {
      const sm = new THREE.SpriteMaterial({ map: eTex, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false });
      const sp = new THREE.Sprite(sm);
      const sz = 0.08 + r() * 0.14;
      sp.scale.set(sz, sz, 1);
      scene.add(sp);
      pts.push({ sp, sm, x0: (r() - 0.5) * spread, y0: r() * 5, z0: (r() - 0.5) * spread, spd: 0.4 + r() * 0.7, ph: r() * 6.28 });
    }
    upd.push((t) => {
      for (const e of pts) {
        const y = (e.y0 + t * e.spd) % 5.5;
        e.sp.position.set(e.x0 + Math.sin(t * 1.9 + e.ph) * 0.35, y, e.z0 + Math.cos(t * 1.5 + e.ph) * 0.25);
        e.sm.opacity = (0.4 + 0.6 * Math.sin(t * 5 + e.ph) ** 2) * Math.sin(clamp(y / 5.5) * Math.PI);
      }
    });
  }

  function addPetals(scene, upd, count = 50) {
    const r = rng(16740);
    const geo = new THREE.PlaneGeometry(0.11, 0.065);
    const cols = ['#FF8C00', '#FFA800', '#FFD166', '#FF6A00'];
    const pts = [];
    for (let i = 0; i < count; i++) {
      const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: cols[i % 4], side: THREE.DoubleSide }));
      scene.add(m);
      pts.push({ m, x0: (r() - 0.5) * 5.2, y0: r() * 5.5, z0: (r() - 0.5) * 4.5, spd: 0.45 + r() * 0.55, ph: r() * 6.28 });
    }
    upd.push((t) => {
      for (const p of pts) {
        const y = 5.2 - ((5.2 - p.y0 + t * p.spd) % 5.6);
        p.m.position.set(p.x0 + Math.sin(t * 1.8 + p.ph) * 0.35, y, p.z0 + Math.cos(t * 1.4 + p.ph) * 0.25);
        p.m.rotation.set(t * 2.4 + p.ph, t * 2.1, Math.sin(t + p.ph));
      }
    });
  }

  function addFortHills(scene, P) {
    const { mk, M } = P;
    const specs = [
      [-6.5, -1.5, -12, 5.2, 5.5], [6.0, -1.8, -14, 5.8, 6.2],
      [0.0, -2.5, -18, 8.0, 7.2], [-11, -2.0, -16, 6.5, 5.0], [11, -2.0, -16, 6.2, 5.4],
    ];
    for (const [x, y, z, r, h] of specs) {
      mk(new THREE.ConeGeometry(r, h, 7), M.stoneD, scene, [x, y, z], [0, x, 0], [1.4, 1, 1], false);
    }
  }

  function applyExpressiveShivaji(shiv, t, speechAmt = 0, cueBoost = 0, windSpd = 3.2) {
    const b = blinkFactor(t, 0.3);
    for (const e of shiv.eyes) e.scale.y = b;
    for (const br of shiv.brows) br.position.y = 0.078 + speechAmt * 0.006 + cueBoost * 0.01;
    shiv.mouth.visible = speechAmt > 0.14;
    shiv.mouth.scale.y = 0.22 + speechAmt * 0.48;
    const sw = Math.sin(t * 2.1);
    if (shiv.shelaTail.update) shiv.shelaTail.update(t, windSpd);
    shiv.plume.rotation.z = Math.sin(t * (windSpd * 1.4)) * 0.13 + sw * 0.04;
    // Right hand fingers firmly curl around sword hilt if sword is visible
    const rCurl = shiv.sword.visible ? 1.32 : 0.2;
    shiv.Rr.fingers.forEach((f, i) => { f.rotation.x = -rCurl + Math.sin(t * 2.5 + i) * 0.03; });
    shiv.L.fingers.forEach((f, i) => { f.rotation.x = -0.35 - i * 0.08 + Math.sin(t * 2.2 + i) * 0.04; });
  }

  function animateMavalaIdle(m, t, idx = 0) {
    const ph = idx * 1.3;
    for (const e of m.eyes) e.scale.y = blinkFactor(t, 0.5 + ph);
    const step = Math.sin(t * 2.4 + ph);
    m.body.position.y = 0.92 + Math.abs(step) * 0.016;
    m.spine.rotation.x = Math.sin(t * 2.0 + ph) * 0.03;
    m.head.rotation.y = Math.sin(t * 1.2 + ph) * 0.08;
    m.hL.hp.rotation.x = Math.max(0, step) * 0.09;
    m.hL.kn.rotation.x = Math.max(0, step) * 0.14;
    m.hR.hp.rotation.x = Math.max(0, -step) * 0.09;
    m.hR.kn.rotation.x = Math.max(0, -step) * 0.14;
  }

  // ---------------------------------------------------------------- Scene Builders per Mode
  function buildMode(scene, mode, P, upd) {
    const { grp, mk, sph, ring, M } = P;

    if (mode === 'horse_ride' || mode === 'bhagwa_flag') {
      addLightsAndSky(scene, '#1E1A3E', '#C45B28', '#FFBC6B', [4, 6, 4]);
      addFortHills(scene, P);
      // Sahyadri rocky cliff ridge
      mk(new THREE.CylinderGeometry(2.6, 3.8, 1.4, 10), M.rock, scene, [0, -0.7, 0]);
      mk(new THREE.CylinderGeometry(2.5, 2.7, 0.22, 10), M.grass, scene, [0, 0.05, 0], [0, 0, 0], [1, 1, 1], false);

      const flag = buildBhagwaFlag(scene, P, [-0.95, 0.0, -0.85], mode === 'bhagwa_flag' ? 1.25 : 1.0);
      upd.push((t) => flag.update(t));
      addEmbers(scene, upd, 75, 6.5);

      if (mode === 'horse_ride') {
        const horse = buildHorse(scene, P);
        horse.root.position.set(0.05, 0.1, 0.1);
        horse.root.rotation.y = 0.32;
        const shiv = buildShivaji(scene, P);
        shiv.root.position.set(0, 1.72, -0.02);
        horse.root.add(shiv.root);

        // Seated legs straddling horse
        shiv.hL.hp.rotation.set(-0.35, 0, 0.42); shiv.hL.kn.rotation.x = 0.55;
        shiv.hR.hp.rotation.set(-0.35, 0, -0.42); shiv.hR.kn.rotation.x = 0.55;

        upd.push((t, speechAmt, cueBoost) => {
          const g = t * 5.2;
          // Heroic energetic horse trot/canter cycle with ear twitches & 2-segment tail!
          for (const e of horse.eyes) e.scale.y = blinkFactor(t, 0.8);
          horse.ears[0].rotation.z = Math.sin(t * 5.5) * 0.16;
          horse.ears[1].rotation.z = -Math.sin(t * 5.5 + 0.5) * 0.16;
          horse.mane.forEach((mn, idx) => { mn.position.z = idx * 0.05 + Math.sin(t * 9 - idx) * 0.025; });
          horse.body.position.y = 1.25 + Math.sin(g) * 0.09;
          horse.body.rotation.x = Math.cos(g) * 0.06 - 0.04;
          horse.neck.rotation.x = -0.18 + Math.sin(g - 0.6) * 0.1;
          horse.head.rotation.x = 0.15 + Math.sin(g - 1.2) * 0.08;
          horse.tail.rotation.x = -0.25 + Math.sin(g * 1.1) * 0.22;
          horse.tail.rotation.z = Math.cos(t * 3.2) * 0.14;
          horse.tailTip.rotation.x = Math.sin(g * 1.1 - 0.7) * 0.24;
          horse.tailTip.rotation.z = Math.cos(t * 3.2 - 0.7) * 0.2;

          horse.FL.hip.rotation.x = Math.sin(g) * 0.55 - 0.1;
          horse.FL.kn.rotation.x = Math.max(0, -Math.cos(g)) * 0.7;
          horse.FR.hip.rotation.x = Math.sin(g + 0.9) * 0.55 - 0.1;
          horse.FR.kn.rotation.x = Math.max(0, -Math.cos(g + 0.9)) * 0.7;
          horse.BL.hip.rotation.x = Math.sin(g + Math.PI) * 0.48;
          horse.BL.kn.rotation.x = Math.max(0, Math.cos(g + Math.PI)) * 0.5;
          horse.BR.hip.rotation.x = Math.sin(g + Math.PI + 0.8) * 0.48;
          horse.BR.kn.rotation.x = Math.max(0, Math.cos(g + Math.PI + 0.8)) * 0.5;

          // Maharaj riding motion + expressive face + triumphant Bhavani sword raise!
          applyExpressiveShivaji(shiv, t, speechAmt, cueBoost, 6.2);
          shiv.root.position.y = 1.72 + Math.sin(g - 0.2) * 0.07;
          shiv.spine.rotation.x = 0.04 + Math.cos(g) * 0.04;
          shiv.head.rotation.y = Math.sin(t * 0.9) * 0.16;
          // Left hand holding reins
          shiv.L.sh.rotation.set(-0.65, 0, 0.18); shiv.L.el.rotation.x = -0.55;
          // Right arm dynamically raising sword toward the sky
          const lift = outCubic(clamp((t - 0.35) / 1.6));
          shiv.Rr.sh.rotation.set(-0.6 - lift * 1.85 - cueBoost * 0.15, 0, -0.22 - Math.sin(t * 2.2) * 0.08);
          shiv.Rr.el.rotation.x = -0.35 + lift * 0.2;
        });
      } else {
        // Bhagwa flag hero scene: dramatic stone bastion + towering waving flag
        mk(new THREE.CylinderGeometry(1.5, 1.8, 2.0, 14), M.stone, scene, [-0.95, -0.8, -0.85]);
        for (let k = 0; k < 8; k++) {
          const a = (k / 8) * Math.PI * 2;
          mk(new THREE.BoxGeometry(0.42, 0.36, 0.35), M.stoneL, scene, [-0.95 + Math.cos(a) * 1.4, 0.35, -0.85 + Math.sin(a) * 1.4], [0, -a, 0]);
        }
      }
      return mode === 'bhagwa_flag'
        ? { from: [-18, 6, 6.2, 2.8], to: [14, 14, 5.2, 3.4] }
        : { from: [-24, 10, 6.8, 1.85], to: [22, 14, 5.6, 2.05] };
    }

    if (mode === 'shivneri_dawn') {
      addLightsAndSky(scene, '#2B2B5C', '#D97B3A', '#FFE099', [6, 5, 2]);
      addFortHills(scene, P);
      // Stone rampart deck of Shivneri Fort
      mk(new THREE.BoxGeometry(6.5, 1.2, 4.2), M.stone, scene, [0, -0.6, 0]);
      for (let i = -3; i <= 3; i++) {
        mk(new THREE.BoxGeometry(0.65, 0.55, 0.38), M.stoneL, scene, [i * 0.92, 0.25, -1.9]);
      }
      const flag = buildBhagwaFlag(scene, P, [-2.2, 0.1, -1.6], 0.72);
      upd.push((t) => flag.update(t));

      // Rajmata Jijabai + Young Shivaji standing on ramparts
      const jija = buildJijabai(scene, P);
      jija.root.position.set(-0.55, 0.95, 0.2);
      jija.root.rotation.y = 0.35;
      const young = buildShivaji(scene, P, { young: true });
      young.root.position.set(0.55, 0.85, 0.35);
      young.root.rotation.y = -0.25;

      upd.push((t, speechAmt, cueBoost) => {
        // Jijabai blinks, speaks gently, turns to Shivaji, points toward Sahyadri horizon
        for (const e of jija.eyes) e.scale.y = blinkFactor(t, 0.7);
        jija.mouth.visible = speechAmt > 0.12;
        jija.mouth.scale.y = 0.25 + speechAmt * 0.75;
        jija.spine.rotation.x = Math.sin(t * 1.8) * 0.03;
        jija.head.rotation.y = 0.22 + Math.sin(t * 1.1) * 0.12;
        jija.Rr.sh.rotation.set(-1.1 - Math.sin(t * 1.4) * 0.15, 0, -0.35);
        jija.Rr.el.rotation.x = -0.25;
        jija.Rr.fingers.forEach((f, i) => { f.rotation.x = i === 0 ? -0.05 : -1.1; }); // extended pointing finger!
        jija.L.sh.rotation.set(-0.45, 0, 0.2);
        // Young Shivaji looks up with resolve, speaks/blinks, and raises his sword
        applyExpressiveShivaji(young, t, speechAmt, cueBoost, 2.8);
        young.head.rotation.y = -0.28 + Math.sin(t * 1.2) * 0.15;
        young.head.rotation.x = -0.14;
        const lift = outCubic(clamp((t - 0.45) / 1.4));
        young.Rr.sh.rotation.set(-0.5 - lift * 1.45 - cueBoost * 0.15, 0, -0.2);
        young.Rr.el.rotation.x = -0.35;
        young.L.sh.rotation.set(-0.25, 0, 0.15);
      });
      addEmbers(scene, upd, 40, 5);
      return { from: [-20, 10, 5.4, 1.35], to: [18, 12, 4.6, 1.45] };
    }

    if (mode === 'raireshwar_oath') {
      addLightsAndSky(scene, '#120806', '#2A120A', '#4A1F0E', [0, 6, 4]);
      // Stone temple floor + carved pillars
      mk(new THREE.CylinderGeometry(4.2, 4.4, 0.4, 16), M.stoneD, scene, [0, -0.2, 0]);
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2 + 0.3;
        mk(new THREE.CylinderGeometry(0.24, 0.28, 4.6, 8), M.stone, scene, [Math.cos(a) * 3.1, 2.2, Math.sin(a) * 3.1]);
      }
      // Central basalt Shivling Altar + Marigold garland + flickering diyas
      mk(new THREE.BoxGeometry(1.15, 0.55, 1.15), M.stone, scene, [0, 0.28, 0]);
      mk(new THREE.CylinderGeometry(0.32, 0.38, 0.16, 18), M.dark, scene, [0, 0.62, 0]);
      mk(new THREE.CapsuleGeometry(0.14, 0.24, 8, 14), M.dark, scene, [0, 0.84, 0]);
      mk(ring(0.24, 0.045), M.marigold, scene, [0, 0.72, 0], [Math.PI / 2, 0, 0]);

      // Young Shivaji + 4 Mavala warriors in a circle taking the Swarajya Oath!
      const shiv = buildShivaji(scene, P, { young: true });
      shiv.root.position.set(0, 0.85, -1.25);
      shiv.sword.visible = false;

      const mavs = [];
      const angles = [-1.15, -0.58, 0.58, 1.15];
      for (let i = 0; i < 4; i++) {
        const a = angles[i];
        const m = buildMavala(scene, P, { turban: i % 2 ? 'white' : 'saffron', torch: i === 0 || i === 3 });
        m.root.position.set(Math.sin(a) * 1.45, 0.92, -Math.cos(a) * 1.35 + 0.35);
        m.root.lookAt(0, 0.92, 0);
        mavs.push(m);
      }

      const fireLight = new THREE.PointLight('#FF8A2B', 4.5, 12);
      fireLight.position.set(0, 2.2, 0.5);
      scene.add(fireLight);

      upd.push((t, speechAmt, cueBoost) => {
        fireLight.intensity = 3.8 + Math.sin(t * 11) * 0.55 + Math.sin(t * 17.5) * 0.35;
        const oath = outCubic(clamp((t - 0.28) / 1.35));
        applyExpressiveShivaji(shiv, t, speechAmt, cueBoost, 2.2);
        // Shivaji raises right hand high, extends left over Shivling
        shiv.Rr.sh.rotation.set(-2.35 * oath - 0.2 - cueBoost * 0.12, 0, -0.18);
        shiv.Rr.el.rotation.x = -0.25;
        shiv.L.sh.rotation.set(-1.05 * oath, 0, 0.15);
        shiv.head.rotation.x = -0.12 * oath;
        // All 4 Mavalas blink, shift weight, extend oath hands & hold flickering torches!
        mavs.forEach((m, i) => {
          animateMavalaIdle(m, t, i);
          m.Rr.sh.rotation.set(-1.15 * oath - Math.sin(t * 2 + i) * 0.06, 0, -0.15);
          m.Rr.el.rotation.x = -0.25;
          if (m.flame) {
            m.L.sh.rotation.set(-1.55, 0, 0.25);
            const fl = 0.85 + Math.sin(t * 13 + i * 2) * 0.22;
            m.flame.scale.set(0.5 * fl, 0.7 * fl, 1);
          } else {
            m.L.sh.rotation.set(-1.05 * oath, 0, 0.15);
          }
        });
      });
      addEmbers(scene, upd, 55, 4.5);
      return { from: [-32, 16, 5.2, 1.25], to: [32, 14, 4.6, 1.35] };
    }

    if (mode === 'pratapgad_battle') {
      addLightsAndSky(scene, '#1D1128', '#B83B1A', '#FF9A3C', [-5, 5, -3]);
      addFortHills(scene, P);
      // Dramatic Pratapgad bastion wall
      mk(new THREE.CylinderGeometry(2.8, 3.2, 2.2, 14), M.stone, scene, [0, -1.1, 0]);
      for (let k = 0; k < 10; k++) {
        const a = (k / 10) * Math.PI * 2;
        mk(new THREE.BoxGeometry(0.6, 0.5, 0.35), M.stoneL, scene, [Math.cos(a) * 2.55, 0.25, Math.sin(a) * 2.55], [0, -a, 0]);
      }
      const flag = buildBhagwaFlag(scene, P, [-1.6, 0.0, -1.1], 0.95);
      upd.push((t) => flag.update(t));

      const shiv = buildShivaji(scene, P);
      shiv.root.position.set(0, 0.95, 0.2);
      const m1 = buildMavala(scene, P, { turban: 'saffron', torch: true });
      m1.root.position.set(-1.15, 0.92, -0.35); m1.root.rotation.y = 0.4;
      const m2 = buildMavala(scene, P, { turban: 'white', torch: true });
      m2.root.position.set(1.15, 0.92, -0.25); m2.root.rotation.y = -0.4;

      upd.push((t, speechAmt, cueBoost) => {
        // Maharaj commanding Ganimi Kava with dynamic sword swing, blinking & head scan
        applyExpressiveShivaji(shiv, t, speechAmt, cueBoost, 4.6);
        shiv.spine.rotation.y = Math.sin(t * 1.4) * 0.22;
        shiv.Rr.sh.rotation.set(-1.55 - Math.sin(t * 3.0) * 0.38 - cueBoost * 0.2, 0, -0.3);
        shiv.Rr.el.rotation.x = -0.25;
        shiv.L.sh.rotation.set(-0.9, 0, 0.35);
        [m1, m2].forEach((m, i) => {
          animateMavalaIdle(m, t, i);
          m.L.sh.rotation.set(-1.8 + Math.sin(t * 2.8 + i) * 0.2, 0, 0.25);
          m.Rr.sh.rotation.set(-0.9 + Math.cos(t * 2.4 + i) * 0.25, 0, -0.2);
          if (m.flame) {
            const fl = 0.85 + Math.sin(t * 14 + i * 3) * 0.25;
            m.flame.scale.set(0.55 * fl, 0.78 * fl, 1);
          }
        });
      });
      addEmbers(scene, upd, 80, 6);
      return { from: [24, 6, 5.8, 1.4], to: [-20, 15, 4.8, 1.6] };
    }

    if (mode === 'maratha_navy') {
      addLightsAndSky(scene, '#172542', '#C96F32', '#FFD080', [5, 5, -4]);
      // Vertex-animated 3D Arabian Sea
      const oGeo = new THREE.PlaneGeometry(42, 42, 32, 32);
      oGeo.rotateX(-Math.PI / 2);
      const oPos = oGeo.attributes.position;
      const ocean = new THREE.Mesh(oGeo, new THREE.MeshStandardMaterial({
        color: '#13546A', emissive: '#082230', roughness: 0.35, metalness: 0.25, flatShading: true,
      }));
      scene.add(ocean);

      // Distant 3D Sindhudurg Sea Fort on rocky island
      mk(new THREE.CylinderGeometry(4.2, 5.2, 2.2, 12), M.stone, scene, [-1.5, 0.7, -9.5]);
      mk(new THREE.CylinderGeometry(1.1, 1.3, 3.2, 10), M.stoneL, scene, [-3.6, 1.5, -8.5]);
      mk(new THREE.CylinderGeometry(1.1, 1.3, 3.0, 10), M.stoneL, scene, [1.2, 1.4, -8.6]);

      // Lead 3D Maratha Gurab Warship + Maharaj commanding from the bow!
      const ship = grp(scene, [0, 0.15, 0.6]);
      mk(new THREE.BoxGeometry(1.45, 0.55, 3.4), M.wood, ship, [0, 0.25, 0]);
      mk(new THREE.ConeGeometry(0.95, 1.35, 4), M.woodD, ship, [0, 0.25, 2.2], [Math.PI / 2, Math.PI / 4, 0]);
      mk(new THREE.CylinderGeometry(0.06, 0.08, 3.4, 10), M.woodD, ship, [0, 1.9, -0.3]);
      // Billowing triangular lateen sail
      const sail = mk(new THREE.PlaneGeometry(1.8, 2.2, 8, 8), M.cream, ship, [0.1, 2.1, -0.25], [0, 0.25, 0], [1, 1, 1], false);
      sail.material.side = THREE.DoubleSide;
      const flag = buildBhagwaFlag(ship, P, [0, 1.95, -0.3], 0.45);
      const shiv = buildShivaji(ship, P);
      shiv.root.position.set(0, 1.45, 1.15);

      // Flanking escort ship
      const ship2 = grp(scene, [2.7, 0.1, -2.5], [0, -0.2, 0]);
      mk(new THREE.BoxGeometry(1.0, 0.42, 2.4), M.woodD, ship2, [0, 0.2, 0]);
      mk(new THREE.CylinderGeometry(0.05, 0.06, 2.5, 8), M.wood, ship2, [0, 1.4, 0]);
      const s2 = mk(new THREE.PlaneGeometry(1.3, 1.6), M.creamD, ship2, [0.1, 1.5, 0], [0, 0.3, 0], [1, 1, 1], false);
      s2.material.side = THREE.DoubleSide;

      upd.push((t, speechAmt, cueBoost) => {
        flag.update(t);
        for (let i = 0; i < oPos.count; i++) {
          const x = oPos.getX(i), z = oPos.getZ(i);
          oPos.setY(i, Math.sin(x * 0.7 + t * 3.0) * 0.16 + Math.cos(z * 0.6 - t * 2.4) * 0.14);
        }
        oPos.needsUpdate = true; oGeo.computeVertexNormals();
        // Realistic ocean swell rocking on ships
        ship.position.y = 0.15 + Math.sin(t * 2.6) * 0.14;
        ship.rotation.z = Math.sin(t * 2.1) * 0.08;
        ship.rotation.x = Math.cos(t * 2.6) * 0.05;
        ship2.position.y = 0.1 + Math.sin(t * 2.6 + 1.4) * 0.14;
        ship2.rotation.z = Math.sin(t * 2.1 + 1.4) * 0.09;
        // Maharaj commanding with raised sword, blinking, speaking & wind-swept shela/plume
        applyExpressiveShivaji(shiv, t, speechAmt, cueBoost, 6.8);
        shiv.Rr.sh.rotation.set(-1.35 - Math.sin(t * 2.0) * 0.15 - cueBoost * 0.14, 0, -0.25);
        shiv.L.sh.rotation.set(-0.55, 0, 0.22);
      });
      return { from: [-28, 12, 6.2, 1.6], to: [24, 15, 5.4, 1.8] };
    }

    // Default: raigad_coronation (Grand 3D Golden Sinhasan + Chhatrapati Maharaj + Marigold Petals!)
    addLightsAndSky(scene, '#241638', '#C96A22', '#FFE08A', [0, 6, -4]);
    // Grand stepped stone throne platform
    mk(new THREE.BoxGeometry(3.8, 0.45, 3.2), M.stone, scene, [0, 0.22, 0]);
    mk(new THREE.BoxGeometry(2.9, 0.35, 2.4), M.stoneL, scene, [0, 0.62, 0]);
    // Golden Sinhasan Canopy (4 ornate pillars + golden dome)
    for (const [x, z] of [[-1.05, -0.85], [1.05, -0.85], [-1.05, 0.85], [1.05, 0.85]]) {
      mk(new THREE.CylinderGeometry(0.08, 0.1, 2.6, 12), M.gold, scene, [x, 2.05, z]);
    }
    mk(new THREE.BoxGeometry(2.45, 0.22, 2.05), M.gold, scene, [0, 3.4, 0]);
    mk(new THREE.SphereGeometry(0.95, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.55), M.gold, scene, [0, 3.48, 0]);
    mk(new THREE.ConeGeometry(0.14, 0.42, 10), M.gold, scene, [0, 4.55, 0]);
    // Ornate Golden Throne Seat
    mk(new THREE.BoxGeometry(1.15, 0.55, 0.85), M.gold, scene, [0, 1.05, -0.15]);
    mk(new THREE.BoxGeometry(1.15, 1.35, 0.18), M.crimson, scene, [0, 1.95, -0.52]);
    mk(ring(0.62, 0.06), M.gold, scene, [0, 2.45, -0.52]); // Royal halo arch behind throne

    // Chhatrapati Shivaji Maharaj seated/enthroned in royal splendor
    const shiv = buildShivaji(scene, P);
    shiv.root.position.set(0, 1.65, -0.05);
    shiv.hL.hp.rotation.x = -1.2; shiv.hL.kn.rotation.x = 1.2;
    shiv.hR.hp.rotation.x = -1.2; shiv.hR.kn.rotation.x = 1.2;

    // 2 Flanking Mavala Royal Guards with tall saffron banners
    const g1 = buildMavala(scene, P, { turban: 'saffron', torch: true });
    g1.root.position.set(-1.95, 0.92, 0.6); g1.root.rotation.y = 0.25;
    const g2 = buildMavala(scene, P, { turban: 'saffron', torch: true });
    g2.root.position.set(1.95, 0.92, 0.6); g2.root.rotation.y = -0.25;

    addPetals(scene, upd, 65);
    addEmbers(scene, upd, 45, 5.5);

    upd.push((t, speechAmt, cueBoost) => {
      applyExpressiveShivaji(shiv, t, speechAmt, cueBoost, 2.5);
      shiv.spine.rotation.x = Math.sin(t * 1.6) * 0.03;
      shiv.head.rotation.y = Math.sin(t * 0.9) * 0.14;
      const bless = outCubic(clamp((t - 0.35) / 1.35));
      shiv.Rr.sh.rotation.set(-0.9 - bless * 0.75 - cueBoost * 0.12, 0, -0.28);
      shiv.Rr.el.rotation.x = -0.4;
      shiv.L.sh.rotation.set(-0.65, 0, 0.22);
      [g1, g2].forEach((m, i) => {
        animateMavalaIdle(m, t, i);
        m.L.sh.rotation.set(-1.5, 0, 0.2);
        if (m.flame) {
          const fl = 0.85 + Math.sin(t * 12 + i * 2) * 0.22;
          m.flame.scale.set(0.5 * fl, 0.7 * fl, 1);
        }
      });
    });
    return { from: [-16, 10, 6.2, 1.9], to: [16, 12, 5.0, 2.0] };
  }

  MX.template('three_shivaji', {
    fluid: true,
    async preload() {
      if (!THREE) THREE = await import('/explainer/html/vendor/three.module.min.js');
    },
    init(g, p) {
      if (!THREE) throw new Error('three_shivaji: three.js not loaded');
      const W = g.ctx.canvas.width, H = g.ctx.canvas.height;
      if (!R) {
        const cv = document.createElement('canvas');
        R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true });
        R.setPixelRatio(1);
        R.outputColorSpace = THREE.SRGBColorSpace;
        R.shadowMap.enabled = true;
        R.shadowMap.type = THREE.PCFSoftShadowMap;
        R.toneMapping = THREE.ACESFilmicToneMapping;
        R.toneMappingExposure = 1.06;
      }
      R.setSize(W, H, false);
      const scene = new THREE.Scene();
      const P = makePalette();
      const upd = [];
      const defaultCam = buildMode(scene, p.mode || 'horse_ride', P, upd);
      const camera = new THREE.PerspectiveCamera(38, W / H, 0.1, 200);
      return { scene, camera, upd, defaultCam };
    },
    render(g, t, dur, p, st) {
      const c = g.ctx, W = c.canvas.width, H = c.canvas.height;
      const u = clamp(t / Math.max(dur, 0.01));
      const k = smooth(u);
      const speechAmt = g.speech ? g.speech(t) : 0;
      const cueBoost = (g.cues || []).reduce((mx, q) => Math.max(mx, g.cueFlash(q.id, t, 0.35)), 0);
      for (const fn of st.upd) fn(t, speechAmt, cueBoost);

      // Optional subtle beat zoom pulse
      const bpm = p.bpm || 0;
      const beatPulse = bpm > 0 ? Math.exp(-((t * bpm / 60) % 1) * 6.5) * 0.14 : 0;

      const cm = p.cam || st.defaultCam;
      const az = lerp(cm.from[0], cm.to[0], k) * Math.PI / 180;
      const el = lerp(cm.from[1], cm.to[1], k) * Math.PI / 180;
      const d = (lerp(cm.from[2], cm.to[2], k) - beatPulse) * (1 - cueBoost * 0.025);
      const ly = lerp(cm.from[3], cm.to[3], k);
      st.camera.position.set(d * Math.sin(az) * Math.cos(el), ly + d * Math.sin(el), d * Math.cos(az) * Math.cos(el));
      st.camera.lookAt(0, ly, 0);

      R.render(st.scene, st.camera);
      c.drawImage(R.domElement, 0, 0, W, H);

      // Subtle cinematic top/bottom scrim for crisp Marathi captions
      const botG = c.createLinearGradient(0, H - 460, 0, H);
      botG.addColorStop(0, 'rgba(10,5,3,0)');
      botG.addColorStop(0.6, 'rgba(10,5,3,0.52)');
      botG.addColorStop(1, 'rgba(10,5,3,0.84)');
      c.fillStyle = botG;
      c.fillRect(0, H - 460, W, 460);

      const { stage: S } = g;
      if (p.label) {
        g.text(p.label, S.cx, H - 475, {
          size: 54, weight: 800, alpha: g.prog(t, 0.25, 0.75),
          color: '#FFF8EE', glow: 18, maxWidth: W - 120,
        });
      }
      if (p.credit) {
        g.text(p.credit, W - 44, H - 62, {
          size: 20, weight: 600, align: 'right', color: 'rgba(255,244,224,0.55)',
        });
      }
    },
  });
})();
