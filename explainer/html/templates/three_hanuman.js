/* three_hanuman — Pixar/stylized cartoon-realistic Three.js (WebGL) 3D character animation.
 * Original procedural Lord Hanuman with soft PBR cartoon-realistic shading, soft shadows,
 * expressive blinking/lip-synced face & heroic brows, articulated wrists + 5-finger hands,
 * 7-segment traveling-wave tail, fluttering saffron sash & uttariya cloth, grounded gada grip,
 * anticipation & overlapping kinematics, and epic atmospheric worlds.
 * Pure function of t: no Date.now, seeded RNG only, zero cross-frame state.
 *
 * params: {
 *   pose: "stand_bless"|"anjali"|"leap"|"leap_up"|"carry"|"mace"|"portrait",
 *   cam:  { from:[azDeg, elDeg, dist, lookY], to:[...] }          // orbit camera, eased from -> to over the scene
 *   fly?: [[x,y,z],[x,y,z]], follow?: true, elev?: number,
 *   env:  { sky:[top,bottom], stars, sun:[x,y,z,r], moon:[x,y,z,r], clouds, wind, ocean, lanka:[x,y,z], mountain,
 *           ground, diyas, embers, petals, halo }
 *   big?: "text", sub?: "text", credit?: "text", zoom?: number, haloY?: number, mountainScale?: number
 * }
 * Needs explainer/html/vendor/three.module.min.js (three r170, MIT), loaded by preload().
 */
(function () {
  let THREE = null, R = null;
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const smooth = (u) => u * u * (3 - 2 * u);
  const outCubic = (u) => 1 - Math.pow(1 - clamp(u), 3);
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

  function skyTex(top, bottom) {
    const c = document.createElement('canvas'); c.width = 8; c.height = 256; const x = c.getContext('2d');
    const g = x.createLinearGradient(0, 0, 0, 256);
    g.addColorStop(0, top); g.addColorStop(0.65, bottom); g.addColorStop(1, bottom);
    x.fillStyle = g; x.fillRect(0, 0, 8, 256);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  }

  // Natural eye-blink factor (1 = open, 0.08 = closed) as pure function of t
  function blinkFactor(t, offset = 0) {
    const cyc = (t + offset) % 3.35;
    if (cyc > 3.12 && cyc < 3.28) {
      const u = (cyc - 3.12) / 0.16;
      return 1 - 0.92 * Math.sin(u * Math.PI);
    }
    return 1;
  }

  function makeMats() {
    const pbr = (color, roughness = 0.55, metalness = 0.05, extra = {}) =>
      new THREE.MeshStandardMaterial(Object.assign({ color, roughness, metalness }, extra));
    return {
      fur: pbr('#E98A2E', 0.56, 0.04, { emissive: '#3B1800', emissiveIntensity: 0.18 }),
      furWarm: pbr('#F49D40', 0.52, 0.04, { emissive: '#451D00', emissiveIntensity: 0.16 }),
      furD: pbr('#C25D16', 0.62, 0.04, { emissive: '#2A0F00', emissiveIntensity: 0.15 }),
      face: pbr('#F6AC72', 0.44, 0.03, { emissive: '#3E1A08', emissiveIntensity: 0.18 }),
      muzzle: pbr('#FAD4AE', 0.46, 0.02, { emissive: '#3B2212', emissiveIntensity: 0.14 }),
      cloth: pbr('#E03B1E', 0.46, 0.06, { emissive: '#4A0C04', emissiveIntensity: 0.16, side: THREE.DoubleSide }),
      sash: pbr('#FF8811', 0.44, 0.08, { emissive: '#4F1E00', emissiveIntensity: 0.18, side: THREE.DoubleSide }),
      gold: pbr('#FFD154', 0.22, 0.8, { emissive: '#6E4600', emissiveIntensity: 0.24 }),
      pearl: pbr('#FFF7E2', 0.3, 0.12, { emissive: '#3F3620', emissiveIntensity: 0.15 }),
      white: pbr('#FFFFFF', 0.16, 0.05),
      iris: pbr('#7D3208', 0.12, 0.18),
      pupil: pbr('#0E0805', 0.08, 0.28),
      cavity: pbr('#3D0E0D', 0.65, 0.02),
      tongue: pbr('#E86878', 0.4, 0.04),
      teeth: pbr('#FFFBF0', 0.2, 0.05),
      blush: pbr('#FF7B6B', 0.55, 0, { transparent: true, opacity: 0.32 }),
      tilak: pbr('#FF4A1C', 0.35, 0.05, { emissive: '#591200', emissiveIntensity: 0.25 }),
      ruby: pbr('#E3123E', 0.2, 0.32, { emissive: '#78001D', emissiveIntensity: 0.45 }),
      wood: pbr('#7D4B24', 0.66, 0.06),
      lip: pbr('#9E3324', 0.38, 0.05),
    };
  }

  // ---------------------------------------------------------------- Articulated Lord Hanuman
  function buildHanuman(scene, M) {
    const grp = (parent, pos = [0, 0, 0], rot = [0, 0, 0]) => {
      const g = new THREE.Group(); g.position.set(...pos); g.rotation.set(...rot); parent.add(g); return g;
    };
    const mk = (geo, mat, parent, pos = [0, 0, 0], rot = [0, 0, 0], scl = [1, 1, 1], castShadow = true) => {
      const m = new THREE.Mesh(geo, mat);
      m.position.set(...pos); m.rotation.set(...rot); m.scale.set(...scl);
      m.castShadow = castShadow; m.receiveShadow = true;
      parent.add(m); return m;
    };
    const cap = (len, r) => new THREE.CapsuleGeometry(r, Math.max(0.001, len - 2 * r), 8, 16);
    const sph = (r, w = 24, h = 16) => new THREE.SphereGeometry(r, w, h);
    const ring = (r, tube) => new THREE.TorusGeometry(r, tube, 10, 32);

    const root = grp(scene);
    const body = grp(root);

    // Sculpted dhoti (bottom-to-top LatheGeometry so normals face outward) + golden waistbelt + front drape
    mk(sph(0.27), M.furD, body, [0, 0, 0], [0, 0, 0], [1.14, 0.78, 0.9]);
    const dhotiPts = [
      new THREE.Vector2(0.42, -0.52),
      new THREE.Vector2(0.40, -0.45),
      new THREE.Vector2(0.35, -0.20),
      new THREE.Vector2(0.30, 0.00),
      new THREE.Vector2(0.26, 0.11),
    ];
    mk(new THREE.LatheGeometry(dhotiPts, 32), M.cloth, body, [0, 0, 0], [0, 0, 0], [1.02, 1, 0.92]);
    mk(ring(0.41, 0.025), M.gold, body, [0, -0.49, 0], [Math.PI / 2, 0, 0], [1.02, 0.92, 1]);
    mk(ring(0.285, 0.036), M.gold, body, [0, 0.08, 0], [Math.PI / 2, 0, 0], [1.02, 0.92, 1]);
    mk(sph(0.055, 14, 12), M.ruby, body, [0, 0.08, 0.275]);
    const dhotiSash = grp(body, [0, 0.02, 0.27]);
    mk(new THREE.CylinderGeometry(0.06, 0.115, 0.54, 14), M.sash, dhotiSash, [0, -0.26, 0.04], [0.16, 0, 0], [1.05, 1, 0.35]);

    // Sculpted Muscular Spine, Chest, Broad Shoulders, Janeu & Neck
    const spine = grp(body, [0, 0.12, 0]);
    const chest = grp(spine, [0, 0.42, 0]);
    mk(cap(0.84, 0.26), M.fur, chest, [0, 0, 0], [0, 0, 0], [1.24, 1, 0.84]);
    // Integrated pectoral contour (smoothly blended into upper torso instead of protruding spheres)
    for (const s of [-1, 1]) {
      mk(sph(0.15, 20, 14), M.fur, chest, [0.115 * s, 0.13, 0.085], [0, 0, 0], [1.18, 0.88, 0.62]);
    }
    mk(sph(0.155, 18, 14), M.face, spine, [0, 0.34, 0.155], [0, 0, 0], [1.16, 1.18, 0.42]);
    // Sacred Janeu thread across torso + golden necklace + ruby heart talisman
    mk(new THREE.TorusGeometry(0.37, 0.012, 8, 32), M.pearl, spine, [-0.02, 0.46, 0.02], [0.24, 0.25, -0.78], [1.05, 1.0, 0.62]);
    mk(new THREE.CylinderGeometry(0.105, 0.125, 0.17, 16), M.fur, spine, [0, 0.9, 0]);
    mk(ring(0.195, 0.028), M.gold, spine, [0, 0.81, 0.02], [1.16, 0, 0]);
    mk(ring(0.24, 0.018), M.gold, spine, [0, 0.71, 0.04], [1.2, 0, 0]);
    mk(new THREE.OctahedronGeometry(0.056), M.ruby, spine, [0, 0.59, 0.235]);

    // Continuous vertex-animated silk Uttariya (flush over shoulders, zero detached bars!)
    function makeScarf(side) {
      const top = grp(spine, [0.26 * side, 0.74, -0.04]);
      const W = 0.16, L = 0.86;
      const geo = new THREE.PlaneGeometry(W, L, 3, 14);
      geo.translate(0, -L / 2, 0);
      const pa = geo.attributes.position;
      const base = new Float32Array(pa.array.length);
      for (let i = 0; i < pa.count; i++) {
        const y = pa.getY(i), u = -y / L;
        // Arch smoothly backward over shoulder blade so cloth never clips torso
        const zArch = -0.14 * Math.sin(u * Math.PI * 0.72) - 0.16 * u;
        const xArch = side * 0.14 * u;
        pa.setX(i, pa.getX(i) + xArch);
        pa.setZ(i, pa.getZ(i) + zArch);
        base[i * 3] = pa.getX(i); base[i * 3 + 1] = pa.getY(i); base[i * 3 + 2] = pa.getZ(i);
      }
      geo.computeVertexNormals();
      const mesh = mk(geo, M.sash, top);
      return {
        top,
        update(t, spd, amp, phase) {
          for (let i = 0; i < pa.count; i++) {
            const v = clamp(-base[i * 3 + 1] / L);
            const wz = (Math.sin(v * 4.5 - t * spd + phase) * amp + Math.cos(v * 7.2 - t * spd * 1.3 + phase) * (amp * 0.28)) * v;
            const wx = Math.sin(v * 3.1 - t * spd * 0.85 + phase) * (amp * 0.45) * v * side;
            pa.setXYZ(i, base[i * 3] + wx, base[i * 3 + 1], base[i * 3 + 2] + wz);
          }
          pa.needsUpdate = true; geo.computeVertexNormals();
        },
      };
    }
    const scarfL = makeScarf(1), scarfR = makeScarf(-1);

    // Expressive Head: Pixar-proportioned face, blinking eyes, brows, hinged jaw & lip-sync mouth
    const head = grp(spine, [0, 1.06, 0]);
    mk(sph(0.22, 30, 22), M.fur, head, [0, 0, 0], [0, 0, 0], [1.0, 0.96, 0.96]);
    mk(sph(0.178, 26, 18), M.face, head, [0, -0.012, 0.085], [0, 0, 0], [1.02, 0.94, 0.72]);
    // Upper muzzle + nose + Ram-Tilak on forehead
    mk(sph(0.098, 22, 16), M.muzzle, head, [0, -0.042, 0.182], [0, 0, 0], [1.26, 0.68, 0.95]);
    mk(sph(0.032, 16, 12), M.pupil, head, [0, -0.022, 0.272], [0, 0, 0], [1.35, 0.85, 0.95]);
    mk(new THREE.BoxGeometry(0.014, 0.064, 0.01), M.tilak, head, [0, 0.112, 0.205]);
    mk(sph(0.013, 10, 8), M.gold, head, [0, 0.105, 0.212], [0, 0, 0], [1, 1, 0.5]);

    // Animated Jaw / Chin + Dark Cavity + Tongue + Teeth + Smile
    const jaw = grp(head, [0, -0.082, 0.145]);
    mk(sph(0.084, 20, 14), M.muzzle, jaw, [0, -0.024, 0.042], [0, 0, 0], [1.15, 0.68, 0.92]);
    const mouthCavity = mk(sph(0.052, 16, 12), M.cavity, head, [0, -0.084, 0.212], [0, 0, 0], [1.1, 0.18, 0.6]);
    const teeth = mk(new THREE.BoxGeometry(0.068, 0.015, 0.016), M.teeth, head, [0, -0.073, 0.244]);
    const tongue = mk(sph(0.032, 12, 10), M.tongue, jaw, [0, -0.004, 0.082], [0, 0, 0], [1.1, 0.45, 0.8]);
    const smile = mk(new THREE.TorusGeometry(0.05, 0.009, 8, 18, Math.PI), M.lip, head, [0, -0.084, 0.248], [0, 0, Math.PI], [1.25, 0.82, 1]);

    // Glossy Cartoon Eyes, Animated Eyebrows, Cheek Fur tufts & Ears
    const eyes = [], brows = [];
    for (const s of [-1, 1]) {
      const eg = grp(head, [0.082 * s, 0.048, 0.194]);
      mk(sph(0.052, 20, 14), M.white, eg, [0, 0, 0], [0, 0, 0], [1.04, 1.12, 0.56]);
      mk(sph(0.033, 18, 12), M.iris, eg, [0.003 * s, -0.002, 0.02], [0, 0, 0], [1, 1.06, 0.56]);
      mk(sph(0.019, 14, 10), M.pupil, eg, [0.004 * s, -0.003, 0.028], [0, 0, 0], [1, 1.05, 0.56]);
      mk(sph(0.011, 10, 8), M.white, eg, [0.013 * s, 0.013, 0.035], [0, 0, 0], [1, 1, 0.6]);
      eyes.push(eg);

      const bg = grp(head, [0.085 * s, 0.118, 0.196]);
      mk(cap(0.165, 0.021), M.furD, bg, [0, 0, 0], [0, 0, Math.PI / 2 + 0.1 * s], [1, 1, 0.8]);
      brows.push(bg);

      mk(sph(0.034, 12, 10), M.blush, head, [0.125 * s, -0.025, 0.168], [0, 0, 0], [1.1, 0.7, 0.4]);
      // Sideburn cheek tufts & ears with golden kundal rings
      mk(sph(0.056, 12, 10), M.furWarm, head, [0.175 * s, -0.05, 0.085], [0, 0, 0], [0.68, 1.15, 0.85]);
      mk(sph(0.072, 14, 10), M.furD, head, [0.215 * s, 0.015, -0.02], [0, 0, 0], [0.52, 1.1, 0.9]);
      mk(sph(0.042, 12, 8), M.face, head, [0.226 * s, 0.015, -0.01], [0, 0, 0], [0.36, 0.88, 0.76]);
      mk(ring(0.038, 0.011), M.gold, head, [0.23 * s, -0.058, 0.0], [0, Math.PI / 2, 0]);
    }

    // Ornate Golden Crown (Mukut) + Ruby Jewels
    mk(ring(0.208, 0.028), M.gold, head, [0, 0.148, 0], [Math.PI / 2, 0, 0], [1, 0.95, 1]);
    mk(new THREE.ConeGeometry(0.19, 0.35, 20), M.gold, head, [0, 0.335, 0], [0, 0, 0], [1, 1, 0.95]);
    for (let k = 0; k < 7; k++) {
      const a = -Math.PI * 0.45 + (k / 6) * Math.PI * 0.9;
      mk(new THREE.ConeGeometry(0.038, 0.11, 8), M.gold, head, [Math.sin(a) * 0.2, 0.2 + Math.cos(a) * 0.015, Math.cos(a) * 0.2]);
    }
    mk(sph(0.04, 14, 10), M.ruby, head, [0, 0.205, 0.206]);
    mk(sph(0.032, 14, 10), M.ruby, head, [0, 0.48, 0.0]);

    // Articulated Arms + Wrists + Palm + 5-Finger Kinematics
    function arm(side) {
      const sh = grp(spine, [0.42 * side, 0.69, 0]);
      mk(sph(0.128, 18, 14), M.furWarm, sh);
      mk(cap(0.4, 0.095), M.fur, sh, [0, -0.2, 0]);
      mk(ring(0.105, 0.022), M.gold, sh, [0, -0.15, 0], [Math.PI / 2, 0, 0]);
      const el = grp(sh, [0, -0.4, 0]);
      mk(sph(0.09, 16, 12), M.fur, el);
      mk(cap(0.36, 0.08), M.fur, el, [0, -0.18, 0]);
      mk(ring(0.088, 0.021), M.gold, el, [0, -0.3, 0], [Math.PI / 2, 0, 0]);
      const hand = grp(el, [0, -0.38, 0]);
      mk(sph(0.088, 16, 12), M.furD, hand, [0, -0.01, 0], [0, 0, 0], [1.02, 1.12, 0.72]);
      const fingers = [];
      for (let f = 0; f < 4; f++) {
        const fg = grp(hand, [(f - 1.5) * 0.034, -0.075, 0.01]);
        mk(cap(0.082, 0.017), M.face, fg, [0, -0.038, 0]);
        fingers.push(fg);
      }
      const thumb = grp(hand, [-0.076 * side, -0.028, 0.028]);
      mk(cap(0.068, 0.018), M.face, thumb, [0, -0.032, 0], [0, 0, 0.35 * side]);
      return { sh, el, hand, fingers, thumb };
    }
    const L = arm(1), Rr = arm(-1);

    // Articulated Muscular Legs + Feet + Golden Anklets
    function leg(side) {
      const hp = grp(body, [0.175 * side, -0.03, 0]);
      mk(cap(0.5, 0.125), M.fur, hp, [0, -0.25, 0]);
      const kn = grp(hp, [0, -0.5, 0]);
      mk(sph(0.102, 16, 12), M.furWarm, kn);
      mk(cap(0.48, 0.1), M.fur, kn, [0, -0.24, 0]);
      const an = grp(kn, [0, -0.48, 0]);
      mk(ring(0.102, 0.022), M.gold, an, [0, 0.02, 0], [Math.PI / 2, 0, 0]);
      mk(sph(0.102, 16, 12), M.furD, an, [0, -0.025, 0.076], [0, 0, 0], [0.95, 0.7, 1.72]);
      return { hp, kn, an };
    }
    const hL = leg(1), hR = leg(-1);

    // Seamless 7-Segment Articulated Whip-Curve Tail with Overlapping Spherical Joints
    const tailBase = grp(body, [0, -0.06, -0.22]);
    mk(ring(0.072, 0.018), M.gold, tailBase, [0, 0, -0.02], [Math.PI * 0.45, 0, 0]);
    const tailSegs = [];
    let parentSeg = tailBase;
    const segLen = 0.34;
    for (let i = 0; i < 7; i++) {
      const g = grp(parentSeg, i === 0 ? [0, 0, -0.02] : [0, 0, -segLen]);
      const r = lerp(0.058, 0.046, i / 6);
      mk(sph(r * 1.02, 14, 10), M.fur, g, [0, 0, 0]); // Spherical joint cap eliminates segmentation seams!
      mk(cap(segLen + r * 2.1, r), M.fur, g, [0, 0, -segLen * 0.5], [Math.PI / 2, 0, 0]);
      tailSegs.push(g);
      parentSeg = g;
    }
    const tailTip = grp(parentSeg, [0, 0, -segLen]);
    mk(sph(0.115, 18, 12), M.furWarm, tailTip, [0, 0, -0.05], [0, 0, 0], [1, 1.45, 1.15]);
    for (let k = 0; k < 4; k++) {
      mk(sph(0.066, 12, 10), M.furD, tailTip, [(k - 1.5) * 0.042, 0.12, -0.08], [0, 0, 0], [0.8, 1.5, 0.9]);
    }

    // Ornate Gada (Mace): grip point sits cleanly at local origin (0, 0, 0)!
    // Head + spikes sit above at +y (0.86), pommel at -y (-0.72), so wrist grip NEVER detaches!
    const mace = grp(scene);
    mk(new THREE.CylinderGeometry(0.036, 0.042, 1.42, 14), M.wood, mace, [0, 0.05, 0]);
    mk(ring(0.048, 0.015), M.gold, mace, [0, 0.08, 0], [Math.PI / 2, 0, 0]);
    mk(ring(0.048, 0.015), M.gold, mace, [0, -0.08, 0], [Math.PI / 2, 0, 0]);
    mk(sph(0.215, 24, 18), M.gold, mace, [0, 0.92, 0]);
    mk(sph(0.065, 14, 10), M.gold, mace, [0, -0.68, 0]);
    mk(ring(0.074, 0.022), M.gold, mace, [0, 0.62, 0], [Math.PI / 2, 0, 0]);
    const up = new THREE.Vector3(0, 1, 0);
    for (const lat of [-0.55, 0, 0.55]) {
      for (let k = 0; k < 9; k++) {
        const a = (k / 9) * Math.PI * 2 + lat;
        const d = new THREE.Vector3(Math.cos(a) * Math.cos(lat), Math.sin(lat), Math.sin(a) * Math.cos(lat));
        const sp = mk(new THREE.ConeGeometry(0.046, 0.115, 8), M.gold, mace, [d.x * 0.225, 0.92 + d.y * 0.225, d.z * 0.225]);
        sp.quaternion.setFromUnitVectors(up, d);
      }
    }

    return {
      root, body, spine, chest, head, jaw, mouthCavity, teeth, tongue, smile,
      eyes, brows, dhotiSash, scarfL, scarfR, tailBase, tailSegs, mace,
      L, Rr, hL, hR,
    };
  }

  const POSES = {
    stand_bless: { y: 1.06, sp: [0, 0, 0], hd: [0.02, -0.16, 0], shL: [-0.14, 0, 0.22], elL: [-0.72, 0, 0], shR: [-0.22, 0, -0.88], elR: [-2.05, 0, 0], hpL: [0, 0, 0.06], hpR: [0, 0, -0.06], knL: 0.04, knR: 0.04, mace: 'L', openR: true, tailArch: true },
    anjali:      { y: 1.06, sp: [0.06, 0, 0], hd: [0.16, 0, 0], shL: [-0.52, 0, -0.45], elL: [-1.85, 0, -0.95], shR: [-0.52, 0, 0.45], elR: [-1.85, 0, 0.95], hpL: [0, 0, 0.05], hpR: [0, 0, -0.05], knL: 0.05, knR: 0.05, mace: null, openBoth: true, tailArch: true },
    portrait:    { y: 1.06, sp: [0, 0, 0], hd: [0.02, -0.1, 0], shL: [-0.14, 0, 0.22], elL: [-0.72, 0, 0], shR: [-0.22, 0, -0.88], elR: [-2.05, 0, 0], hpL: [0, 0, 0.06], hpR: [0, 0, -0.06], knL: 0.04, knR: 0.04, mace: null, openR: true, tailArch: true },
    mace:        { y: 1.01, sp: [0.04, 0.14, 0], hd: [0.02, -0.22, 0], shL: [-0.22, 0, 0.34], elL: [-0.68, 0, 0], shR: [0.12, 0, -0.58], elR: [-1.7, 0.6, 0], hpL: [-0.14, 0, 0.22], hpR: [0.12, 0, -0.2], knL: 0.24, knR: 0.14, mace: 'L', tailWhip: true },
    leap:        { fly: 0.14, sp: [0.14, 0, 0], hd: [-0.16, 0, 0], shL: [0.55, 0, 0.36], elL: [-1.05, 0, 0], shR: [-3.02, 0, -0.06], elR: [-0.08, 0, 0], hpL: [0.52, 0, 0.12], hpR: [-0.24, 0, -0.12], knL: 0.72, knR: 0.32, mace: null, fistBoth: true },
    leap_up:     { fly: 0.85, sp: [0.14, 0, 0], hd: [-0.16, 0, 0], shL: [0.55, 0, 0.36], elL: [-1.05, 0, 0], shR: [-3.02, 0, -0.06], elR: [-0.08, 0, 0], hpL: [0.52, 0, 0.12], hpR: [-0.24, 0, -0.12], knL: 0.72, knR: 0.32, mace: null, fistBoth: true },
    carry:       { fly: 0.12, sp: [0.12, 0, 0], hd: [-0.12, 0, 0], shL: [0.52, 0, 0.32], elL: [-0.98, 0, 0], shR: [0, 0, -2.95], elR: [-0.05, 0, 0], hpL: [0.56, 0, 0.1], hpR: [-0.14, 0, -0.1], knL: 0.8, knR: 0.3, mace: null, mountain: true, openR: true },
  };

  function applyPose(m, name, t, flyPos, u, elev, speechAmt = 0, cueBoost = 0) {
    const P = POSES[name] || POSES.stand_bless;
    const br = Math.sin(t * 2.2) * 0.018;
    const sw = Math.sin(t * 1.65);
    // Quick anticipation & settle at the start of the shot (0..0.42s)
    const settle = outCubic(clamp(t / 0.42));
    const introDip = Math.sin(clamp(t / 0.42) * Math.PI) * 0.06;
    const eul = (o, a) => o.rotation.set(a[0], a[1], a[2]);

    // Natural blinking, heroic brows, and speech-driven mouth/jaw articulation
    const blink = blinkFactor(t, 0.25);
    for (const e of m.eyes) e.scale.y = blink;
    const heroicFrown = (name === 'mace' || P.fly !== undefined) ? -0.14 : 0.04;
    m.brows[0].rotation.z = Math.PI / 2 - 0.1 + heroicFrown - cueBoost * 0.08;
    m.brows[1].rotation.z = Math.PI / 2 + 0.1 - heroicFrown + cueBoost * 0.08;
    const browLift = Math.sin(t * 1.8) * 0.006 + (speechAmt * 0.01) + cueBoost * 0.015;
    for (const b of m.brows) b.position.y = 0.118 + browLift;

    const mouthOpen = clamp(Math.max(speechAmt, P.fly !== undefined ? 0.16 : 0, cueBoost * 0.45), 0, 1);
    m.jaw.position.y = -0.082 - mouthOpen * 0.024;
    m.jaw.rotation.x = mouthOpen * 0.22;
    m.mouthCavity.visible = mouthOpen > 0.08;
    m.mouthCavity.scale.set(1.0 + mouthOpen * 0.15, 0.25 + mouthOpen * 0.85, 0.65);
    m.teeth.visible = mouthOpen > 0.22;
    m.tongue.visible = mouthOpen > 0.3;
    m.smile.visible = mouthOpen < 0.35;
    m.smile.scale.y = 0.82 + 0.16 * Math.abs(Math.sin(t * 2.4));

    m.root.rotation.set(0, 0, 0); m.root.rotation.order = 'ZYX';
    if (P.fly !== undefined) {
      m.root.rotation.y = Math.PI / 2;
      m.root.rotation.z = -(Math.PI / 2 - (elev !== undefined ? elev : P.fly)) + Math.cos(t * 2.2) * 0.035;
      m.root.rotation.x = Math.sin(t * 1.7) * 0.08; // graceful banking in flight
      const bob = Math.sin(t * 2.6) * 0.065;
      m.root.position.set(flyPos[0], flyPos[1] + bob, flyPos[2]);
    } else {
      const bounce = -introDip * 0.45 + Math.sin(t * 2.2) * 0.012 + cueBoost * 0.035;
      m.root.position.set(sw * 0.028, P.y + bounce, 0);
      m.root.rotation.y = Math.sin(t * 0.85) * 0.09;
      m.root.rotation.z = sw * 0.025; // subtle contrapposto weight shift
    }

    // Chest breath expand + overlapping spine & secondary head follow-through
    const chestScale = 1 + Math.sin(t * 2.2) * 0.025 + cueBoost * 0.04;
    m.chest.scale.set(chestScale, 1 + Math.sin(t * 2.2) * 0.01, chestScale);
    eul(m.spine, [P.sp[0] + br + (1 - settle) * 0.06, P.sp[1] + sw * 0.035, P.sp[2] - sw * 0.02]);
    const tLag = t - 0.12;
    eul(m.head, [
      P.hd[0] + Math.sin(tLag * 1.4) * 0.028 - mouthOpen * 0.04,
      P.hd[1] + Math.sin(tLag * 0.95) * 0.065,
      P.hd[2] + Math.cos(tLag * 1.2) * 0.025,
    ]);

    // Fluttering continuous vertex-waving Uttariya silk & dhoti sash
    const windSpd = P.fly !== undefined ? 7.8 : 2.9;
    const windAmp = P.fly !== undefined ? 0.24 : 0.095;
    m.scarfL.top.rotation.set(P.fly !== undefined ? 0.32 : 0.06, 0, 0.06);
    m.scarfR.top.rotation.set(P.fly !== undefined ? 0.32 : 0.06, 0, -0.06);
    m.scarfL.update(t, windSpd, windAmp, 0);
    m.scarfR.update(t, windSpd, windAmp, 0.8);
    m.dhotiSash.rotation.set(0.08 + Math.sin(t * windSpd * 0.9) * windAmp * 0.55, 0, Math.cos(t * windSpd * 0.7) * windAmp * 0.4);

    // Fluid multi-joint arm & wrist/finger kinematics
    eul(m.L.sh, P.shL); eul(m.L.el, P.elL);
    eul(m.Rr.sh, P.shR); eul(m.Rr.el, P.elR);
    m.L.hand.rotation.set(0, 0, 0);
    m.Rr.hand.rotation.set(0, 0, 0);

    if (name === 'stand_bless' || name === 'portrait') {
      m.Rr.sh.rotation.z += Math.sin(t * 2.0) * 0.045;
      m.Rr.el.rotation.x += Math.cos(t * 2.0) * 0.06;
      m.Rr.hand.rotation.x = -0.35 + Math.sin(t * 2.1) * 0.06; // palm faces outward in Abhaya blessing!
    } else if (name === 'mace') {
      m.L.sh.rotation.x += Math.sin(t * 2.6) * 0.08 + cueBoost * 0.18;
      m.Rr.sh.rotation.z += Math.sin(t * 2.2) * 0.07;
      m.Rr.el.rotation.x += Math.cos(t * 2.2) * 0.08;
    } else if (P.fly !== undefined) {
      m.L.sh.rotation.x += Math.sin(t * 2.8) * 0.08;
      m.Rr.hand.rotation.x = P.mountain ? -1.45 : -0.2;
    }

    // Articulated 5-finger curl per pose (open bless palm vs fist grip around gada vs flat mountain palm)
    const setHandFingers = (arm, curlAmt, splay = 0.04) => {
      arm.fingers.forEach((f, idx) => {
        const micro = Math.sin(t * 2.8 + idx * 0.5) * 0.04;
        f.rotation.x = -curlAmt + micro;
        f.rotation.z = (idx - 1.5) * splay;
      });
      arm.thumb.rotation.x = -curlAmt * 0.55;
    };
    setHandFingers(m.L, P.mace ? 1.28 : (P.openBoth ? 0.12 : P.fistBoth ? 1.35 : 0.45), P.openBoth ? 0.02 : 0.06);
    setHandFingers(m.Rr, (P.openR || P.openBoth) ? 0.08 : P.fistBoth ? 1.35 : 0.85, (P.openR || P.openBoth) ? 0.09 : 0.03);

    // Legs & knees (contrapposto micro-flex standing, athletic trail cycle when flying)
    eul(m.hL.hp, P.hpL); eul(m.hR.hp, P.hpR);
    m.hL.kn.rotation.set(P.knL + Math.max(0, sw) * 0.04, 0, 0);
    m.hR.kn.rotation.set(P.knR + Math.max(0, -sw) * 0.04, 0, 0);
    if (P.fly !== undefined) {
      m.hL.hp.rotation.x += sw * 0.14;
      m.hR.hp.rotation.x -= sw * 0.14;
      m.hL.kn.rotation.x += Math.cos(t * 2.6) * 0.12;
      m.hR.kn.rotation.x -= Math.cos(t * 2.6) * 0.12;
    }

    // 7-Segment Traveling-Wave Tail (graceful arch standing, streaming S-whip in flight!)
    const isFly = P.fly !== undefined;
    m.tailBase.rotation.set(isFly ? -0.35 : 0.25, Math.sin(t * 1.4) * 0.12, Math.sin(t * 1.9) * 0.06);
    m.tailSegs.forEach((seg, i) => {
      const uSeg = i / 6;
      const archPitch = isFly ? Math.sin(t * 6.5 - i * 0.65) * (0.14 + uSeg * 0.16) : (0.34 - uSeg * 0.08) + Math.sin(t * 2.2 - i * 0.55) * 0.08;
      const yawWave = Math.sin(t * (isFly ? 4.8 : 1.7) - i * 0.6) * (0.08 + uSeg * 0.14);
      const rollWave = Math.cos(t * (isFly ? 5.2 : 1.9) - i * 0.5) * 0.05;
      seg.rotation.set(archPitch, yawWave, rollWave);
    });

    m.root.updateMatrixWorld(true);

    // Gada cleanly locked to the closed left fist (`m.L.hand`) at grip origin (0,0,0)!
    m.mace.visible = !!P.mace;
    if (P.mace) {
      const hp = new THREE.Vector3(); m.L.hand.getWorldPosition(hp);
      m.mace.position.copy(hp);
      if (name === 'mace') {
        m.mace.rotation.set(-0.22 + Math.sin(t * 2.6) * 0.08, 0, -0.18 + Math.cos(t * 2.2) * 0.05);
      } else {
        // Upright heroic staff beside Hanuman, softly floating/resting inside wrist
        m.mace.rotation.set(0.06, 0, -0.05 + sw * 0.025);
      }
    }
    return P;
  }

  // ---------------------------------------------------------------- Environment
  function buildEnv(scene, env) {
    const upd = [];
    const sky = env.sky || ['#14103a', '#ff9a3c'];
    scene.background = skyTex(sky[0], sky[1]);
    scene.fog = new THREE.FogExp2(sky[1], 0.011);

    scene.add(new THREE.HemisphereLight('#FFF0D4', '#241428', 1.18));
    const key = new THREE.DirectionalLight('#FFF1DC', 2.25);
    key.position.set(4.5, 8.5, 6.5);
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    key.shadow.camera.near = 1; key.shadow.camera.far = 30;
    key.shadow.camera.left = -7; key.shadow.camera.right = 7;
    key.shadow.camera.top = 7; key.shadow.camera.bottom = -7;
    scene.add(key);

    const rim = new THREE.DirectionalLight('#FF9E44', 1.55);
    rim.position.set(-5, 4, -6); scene.add(rim);
    const fill = new THREE.PointLight('#FFB703', 1.0, 14);
    fill.position.set(0, 2.2, 3.2); scene.add(fill);

    const additive = (tex, size, color = '#ffffff', op = 1) => {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({
        map: tex, color, blending: THREE.AdditiveBlending, transparent: true, opacity: op, depthWrite: false,
      }));
      s.scale.set(size, size, 1); return s;
    };
    const GL = glowTex('rgba(255,255,255,1)', 'rgba(255,255,255,0)');
    const rand = rng(7);

    if (env.stars) {
      const n = 520, pos = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) {
        const a = rand() * Math.PI * 2, e = 0.05 + rand() * 1.2, r = 70;
        pos[i * 3] = Math.cos(a) * Math.cos(e) * r;
        pos[i * 3 + 1] = Math.sin(e) * r;
        pos[i * 3 + 2] = -Math.abs(Math.sin(a) * Math.cos(e) * r) - 8;
      }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      scene.add(new THREE.Points(g, new THREE.PointsMaterial({
        size: 0.55, map: GL, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: '#fff4d6',
      })));
    }
    if (env.sun) {
      const [x, y, z, r] = env.sun;
      const s = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 24), new THREE.MeshBasicMaterial({ color: '#ffd06a' }));
      s.position.set(x, y, z); scene.add(s);
      const gl = additive(GL, r * 6, '#ff9a3c', 0.85); gl.position.set(x, y, z - 0.5); scene.add(gl);
      const sl = new THREE.DirectionalLight('#ffb866', 1.2); sl.position.set(x, y + 2, z); scene.add(sl);
    }
    if (env.moon) {
      const [x, y, z, r] = env.moon;
      const s = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 24), new THREE.MeshBasicMaterial({ color: '#fff3cf' }));
      s.position.set(x, y, z); scene.add(s);
      const gl = additive(GL, r * 5, '#cfe0ff', 0.55); gl.position.set(x, y, z - 0.5); scene.add(gl);
    }
    if (env.clouds) {
      for (let i = 0; i < 9; i++) {
        const g = new THREE.Group();
        const x0 = (rand() - 0.5) * 26, y0 = 0.5 + rand() * 7, z0 = -7 - rand() * 10, sp = 0.15 + rand() * 0.25;
        for (let k = 0; k < 4; k++) {
          const m = new THREE.Mesh(new THREE.SphereGeometry(0.8 + rand() * 0.6, 14, 10),
            new THREE.MeshBasicMaterial({ color: '#ffe6d0', transparent: true, opacity: 0.55 }));
          m.position.set(k * 0.9 - 1.3, rand() * 0.3, rand() * 0.5); m.scale.y = 0.55; g.add(m);
        }
        g.position.set(x0, y0, z0); scene.add(g);
        upd.push((t) => { g.position.x = x0 + sp * t; });
      }
    }
    if (env.ocean) {
      const geo = new THREE.PlaneGeometry(110, 110, 64, 64); geo.rotateX(-Math.PI / 2);
      const o = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({
        color: '#143f78', emissive: '#08204a', roughness: 0.32, metalness: 0.24, flatShading: true,
      }));
      o.position.y = 0.2; o.receiveShadow = true; scene.add(o);
      const pa = geo.attributes.position;
      upd.push((t) => {
        for (let i = 0; i < pa.count; i++) {
          const x = pa.getX(i), z = pa.getZ(i);
          pa.setY(i, 0.2 * Math.sin(x * 0.35 + t * 1.3) + 0.13 * Math.sin(z * 0.5 - t * 1.1) + 0.07 * Math.sin((x + z) * 0.9 + t * 2.0));
        }
        pa.needsUpdate = true; geo.computeVertexNormals();
      });
    }
    if (env.lanka) {
      const g = new THREE.Group(); g.position.set(...env.lanka); scene.add(g);
      const isl = new THREE.Mesh(new THREE.ConeGeometry(11, 3.2, 10), new THREE.MeshStandardMaterial({ color: '#1a1226', flatShading: true }));
      isl.position.y = 1.4; g.add(isl);
      for (let k = 0; k < 11; k++) {
        const h = 2 + rand() * 4.5, x = (rand() - 0.5) * 12, z = (rand() - 0.5) * 3;
        const sp = new THREE.Mesh(new THREE.ConeGeometry(0.5 + rand() * 0.4, h, 6),
          new THREE.MeshStandardMaterial({ color: '#2b1a38', emissive: '#3a1a10', flatShading: true }));
        sp.position.set(x, 3 + h / 2, z); g.add(sp);
        for (let w = 0; w < 3; w++) {
          const wl = additive(GL, 0.6, '#ffb040', 0.9);
          wl.position.set(x + (rand() - 0.5) * 0.4, 3.3 + rand() * h * 0.8, z + 0.55); g.add(wl);
        }
      }
    }
    if (env.ground) {
      const gd = new THREE.Mesh(new THREE.CircleGeometry(60, 64), new THREE.MeshStandardMaterial({ color: '#1a0c12', roughness: 0.9 }));
      gd.rotation.x = -Math.PI / 2; gd.receiveShadow = true; scene.add(gd);
      for (const [a, b, op] of [[1.7, 1.78, 0.9], [2.7, 2.75, 0.6], [3.7, 3.73, 0.4]]) {
        const r = new THREE.Mesh(new THREE.RingGeometry(a, b, 72),
          new THREE.MeshBasicMaterial({ color: '#ffb040', transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false }));
        r.rotation.x = -Math.PI / 2; r.position.y = 0.012; scene.add(r);
      }
      const gl = additive(GL, 7, '#ff9a3c', 0.5); gl.position.set(0, 0.05, 0); scene.add(gl);
    }
    if (env.diyas) {
      const n = 16;
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2, rr = i % 2 ? 2.7 : 3.4, x = Math.cos(a) * rr, z = Math.sin(a) * rr - 0.4;
        const cup = new THREE.Mesh(new THREE.SphereGeometry(0.13, 14, 8, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2),
          new THREE.MeshStandardMaterial({ color: '#8a3f1c', side: THREE.DoubleSide }));
        cup.position.set(x, 0.13, z); scene.add(cup);
        const fl = additive(GL, 0.5, '#ffcf5a', 1); fl.position.set(x, 0.3, z); scene.add(fl);
        const ph = rand() * 6;
        upd.push((t) => {
          const f = 0.45 + 0.12 * Math.sin(t * 9 + ph) + 0.06 * Math.sin(t * 15 + ph * 2);
          fl.scale.set(f, f * 1.25, 1); fl.position.y = 0.3 + 0.03 * Math.sin(t * 7 + ph);
        });
      }
    }
    if (env.embers || env.petals) {
      const mkPts = (n, col, size, speed, up, seed) => {
        const r2 = rng(seed), pos = new Float32Array(n * 3), cols = new Float32Array(n * 3), base = [];
        const palette = col.map((c) => new THREE.Color(c));
        for (let i = 0; i < n; i++) {
          base.push({ x: (r2() - 0.5) * 9, z: (r2() - 0.5) * 7 - 0.5, y: r2() * 8, v: speed * (0.6 + r2() * 0.8), ph: r2() * 6.28, sw: 0.2 + r2() * 0.5 });
          const c = palette[i % palette.length]; cols.set([c.r, c.g, c.b], i * 3);
        }
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(cols, 3));
        const pts = new THREE.Points(g, new THREE.PointsMaterial({
          size, map: GL, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
        }));
        pts.frustumCulled = false; scene.add(pts);
        const pa = g.attributes.position;
        upd.push((t) => {
          for (let i = 0; i < n; i++) {
            const b = base[i];
            const y = up ? (b.y + b.v * t) % 8 : 8 - ((b.y + b.v * t) % 8);
            pa.setXYZ(i, b.x + Math.sin(t * b.sw + b.ph) * 0.5, y, b.z + Math.cos(t * b.sw + b.ph) * 0.3);
          }
          pa.needsUpdate = true;
        });
      };
      if (env.embers) mkPts(200, ['#ff8a2a', '#ffcf5a', '#ff5a1a'], 0.28, 0.9, true, 21);
      if (env.petals) mkPts(130, ['#ff9ab8', '#ffb000', '#ffd6e0'], 0.3, 0.6, false, 33);
    }
    if (env.wind) {
      const n = 180, r2 = rng(5), pos = new Float32Array(n * 3), base = [];
      for (let i = 0; i < n; i++) base.push({ r: 1.1 + r2() * 1.1, a: r2() * 6.28, y: r2() * 4, w: 0.8 + r2() * 0.8, v: 0.5 + r2() * 0.7 });
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      const pts = new THREE.Points(g, new THREE.PointsMaterial({
        size: 0.13, map: GL, color: '#dff3ff', transparent: true, opacity: 0.8, depthWrite: false, blending: THREE.AdditiveBlending,
      }));
      pts.frustumCulled = false; scene.add(pts);
      const pa = g.attributes.position;
      upd.push((t) => {
        for (let i = 0; i < n; i++) {
          const b = base[i], a = b.a + t * b.w;
          pa.setXYZ(i, Math.cos(a) * b.r, (b.y + b.v * t) % 4, Math.sin(a) * b.r);
        }
        pa.needsUpdate = true;
      });
    }
    let halo = null;
    if (env.halo) {
      halo = new THREE.Group();
      const gm = () => new THREE.MeshBasicMaterial({
        color: '#ffcf5a', transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
      });
      for (const [r, tb] of [[1.15, 0.022], [1.4, 0.012], [1.62, 0.02]]) halo.add(new THREE.Mesh(new THREE.TorusGeometry(r, tb, 8, 96), gm()));
      for (let k = 0; k < 16; k++) {
        const a = (k / 16) * Math.PI * 2;
        const p = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.38, 6), gm());
        p.position.set(Math.cos(a) * 1.82, Math.sin(a) * 1.82, 0); p.rotation.z = a - Math.PI / 2; halo.add(p);
      }
      const gl = additive(GL, 6.2, '#ff9a3c', 0.55); gl.position.z = -0.1; halo.add(gl);
      halo.scale.setScalar(0.8); scene.add(halo);
    }
    return { upd, halo };
  }

  // Sanjeevani (Dronagiri) mountain held on the raised palm
  function buildMountain(scene) {
    const g = new THREE.Group(); const r2 = rng(11);
    const geo = new THREE.ConeGeometry(1.15, 1.7, 14, 5); const pa = geo.attributes.position;
    for (let i = 0; i < pa.count; i++) {
      const x = pa.getX(i), y = pa.getY(i), z = pa.getZ(i);
      if (y > -0.82 && y < 0.82) {
        // Spatial-coordinate noise ensures UV-seam vertices move identically -> zero cracks!
        pa.setX(i, x + Math.sin(x * 3.7 + y * 5.3 + z * 2.9) * 0.11);
        pa.setZ(i, z + Math.cos(z * 4.1 - y * 4.7 + x * 3.1) * 0.11);
        pa.setY(i, y + Math.sin(x * 4.3 + z * 3.9) * 0.08);
      }
    }
    geo.computeVertexNormals(); geo.translate(0, 0.85, 0);
    const rock = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: '#6b5a4a', flatShading: true, roughness: 0.9 }));
    rock.castShadow = true; rock.receiveShadow = true; g.add(rock);
    const GL = glowTex('rgba(150,255,190,1)', 'rgba(150,255,190,0)');
    for (let k = 0; k < 9; k++) {
      const a = r2() * 6.28, rr = 0.15 + r2() * 0.55, y = 0.35 + r2() * 0.9 * (1 - rr / 1.2);
      const cr = new THREE.Mesh(new THREE.OctahedronGeometry(0.07 + r2() * 0.05), new THREE.MeshBasicMaterial({ color: '#7dffb0' }));
      cr.position.set(Math.cos(a) * rr, y, Math.sin(a) * rr); g.add(cr);
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GL, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }));
      s.scale.set(0.9, 0.9, 1); s.position.copy(cr.position); g.add(s);
    }
    for (let k = 0; k < 12; k++) {
      const a = r2() * 6.28, rr = 0.2 + r2() * 0.7;
      const tr = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.3, 6), new THREE.MeshStandardMaterial({ color: '#2f7a46', flatShading: true }));
      tr.position.set(Math.cos(a) * rr, 0.25 + r2() * 0.5 * (1 - rr), Math.sin(a) * rr); g.add(tr);
    }
    scene.add(g); return g;
  }

  MX.template('three_hanuman', {
    fluid: true,
    async preload() {
      if (!THREE) THREE = await import('/explainer/html/vendor/three.module.min.js');
    },
    init(g, p) {
      if (!THREE) throw new Error('three_hanuman: three.js not loaded (MX.preload must run first)');
      const W = g.ctx.canvas.width, H = g.ctx.canvas.height;
      if (!R) {
        const cv = document.createElement('canvas');
        R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true });
        R.setPixelRatio(1);
        R.outputColorSpace = THREE.SRGBColorSpace;
        R.shadowMap.enabled = true;
        R.shadowMap.type = THREE.PCFSoftShadowMap;
        R.toneMapping = THREE.ACESFilmicToneMapping;
        R.toneMappingExposure = 1.08;
      }
      R.setSize(W, H, false);
      const scene = new THREE.Scene();
      const M = makeMats();
      const E = buildEnv(scene, p.env || {});
      const model = buildHanuman(scene, M);
      const mountain = (POSES[p.pose] || {}).mountain ? buildMountain(scene) : null;
      const camera = new THREE.PerspectiveCamera(36, W / H, 0.1, 300);
      return { scene, model, mountain, camera, E };
    },
    render(g, t, dur, p, st) {
      const c = g.ctx, W = c.canvas.width, H = c.canvas.height;
      const u = clamp(t / Math.max(dur, 0.01)), k = smooth(u);
      const fl = p.fly || [[0, 0, 0], [0, 0, 0]];
      const flyPos = [lerp(fl[0][0], fl[1][0], k), lerp(fl[0][1], fl[1][1], k), lerp(fl[0][2], fl[1][2], k)];
      const speechAmt = g.speech ? g.speech(t) : 0;
      const cueBoost = (g.cues || []).reduce((mx, q) => Math.max(mx, g.cueFlash(q.id, t, 0.35)), 0);

      applyPose(st.model, p.pose || 'stand_bless', t, flyPos, u, p.elev, speechAmt, cueBoost);
      st.E.upd.forEach((f) => f(t));
      if (st.E.halo) {
        st.E.halo.position.set(0, p.haloY || 2.0, -0.9);
        st.E.halo.rotation.z = t * 0.25;
        st.E.halo.scale.setScalar(0.8 + cueBoost * 0.14);
      }
      if (st.mountain) {
        const hp = new THREE.Vector3(); st.model.Rr.hand.getWorldPosition(hp);
        st.mountain.scale.setScalar(p.mountainScale || 0.6);
        st.mountain.position.set(hp.x, hp.y + 0.12, hp.z);
        st.mountain.rotation.y = t * 0.35;
      }

      const cm = p.cam || { from: [0, 6, 6, 1.4], to: [0, 6, 6, 1.4] };
      const az = lerp(cm.from[0], cm.to[0], k) * Math.PI / 180;
      const el = lerp(cm.from[1], cm.to[1], k) * Math.PI / 180;
      const d = lerp(cm.from[2], cm.to[2], k) * (p.zoom || 1.35) * (1 - cueBoost * 0.03);
      const ly = lerp(cm.from[3], cm.to[3], k);
      const tgt = p.follow ? new THREE.Vector3(flyPos[0], flyPos[1] + (ly - 1.2) * 0.4, flyPos[2]) : new THREE.Vector3(0, ly, 0);
      st.camera.position.set(
        tgt.x + d * Math.sin(az) * Math.cos(el),
        tgt.y + d * Math.sin(el),
        tgt.z + d * Math.cos(az) * Math.cos(el)
      );
      st.camera.lookAt(tgt);
      R.render(st.scene, st.camera);
      c.drawImage(R.domElement, 0, 0, W, H);
      const { stage: S } = g;
      if (p.big) g.text(p.big, S.cx, 330, { size: 120, weight: 800, alpha: g.prog(t, 0.2, 0.8), glow: 24, maxWidth: W - 120 });
      if (p.sub) g.text(p.sub, S.cx, 440, { size: 46, weight: 700, alpha: g.prog(t, 0.45, 0.95), color: '#FFE9A8', maxWidth: W - 140 });
      if (p.credit) g.text(p.credit, S.x + S.w, S.y + S.h - 20, { size: 22, weight: 600, align: 'right', color: 'rgba(255,244,224,0.8)' });
    },
  });
})();
