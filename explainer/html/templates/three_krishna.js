/* three_krishna — Pixar/stylized cartoon-realistic Three.js (WebGL) 3D storytelling scene.
 * Original procedural characters (Lord Krishna, Mother Yashoda, Vrindavan Villagers, Sacred Cows)
 * with smooth PBR cartoon-realistic materials, soft shadows, expressive blinking/smiling faces,
 * fluid multi-joint kinematics, secondary cloth/feather/tail motion, and rich Vrindavan worlds.
 * Pure function of t: no Date.now, seeded RNG only, nothing carried between frames.
 *
 * params: {
 *   pose: "flute"|"govardhan"|"makhan"|"bless"|"teach"|"dance",
 *   cam:  { from:[azDeg, elDeg, dist, lookY], to:[...] },
 *   env:  { sky:[top,bottom], fog?, stars?, sun?, moon?, clouds?, vrindavan?, yamuna?,
 *           rain?, lightning?, fireflies?, notes?, cosmos?, diyas?, petals?, halo?,
 *           cast?: ["villagers"|"cows"|"yashoda"] },
 *   big?: "text", sub?: "text", credit?: "text", zoom?: number, haloY?: number, hillScale?: number
 * }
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
    const cyc = (t + offset) % 3.4;
    if (cyc > 3.18 && cyc < 3.34) {
      const u = (cyc - 3.18) / 0.16;
      return 1 - 0.92 * Math.sin(u * Math.PI);
    }
    return 1;
  }

  // Stylized cartoon-realistic PBR material helpers
  function makeMats() {
    const pbr = (color, roughness = 0.55, metalness = 0.05, extra = {}) =>
      new THREE.MeshStandardMaterial(Object.assign({ color, roughness, metalness }, extra));
    return {
      // Krishna skin — luminous soft-shaded peacock/sky blue with gentle subsurface-like emissive warmth
      skin: pbr('#3F8FE2', 0.42, 0.04, { emissive: '#0B2447', emissiveIntensity: 0.25 }),
      skinWarm: pbr('#54A2F0', 0.38, 0.04, { emissive: '#0F2E5A', emissiveIntensity: 0.22 }),
      hair: pbr('#14172B', 0.35, 0.15),
      dhoti: pbr('#FFB703', 0.44, 0.08, { emissive: '#593300', emissiveIntensity: 0.18, side: THREE.DoubleSide }),
      trim: pbr('#E85D04', 0.42, 0.12, { emissive: '#4A1800', emissiveIntensity: 0.15 }),
      sash: pbr('#FF9F1C', 0.4, 0.1, { emissive: '#4F2800', emissiveIntensity: 0.16 }),
      gold: pbr('#FFD166', 0.22, 0.78, { emissive: '#6B4800', emissiveIntensity: 0.25 }),
      white: pbr('#FFFFFF', 0.18, 0.05),
      iris: pbr('#18244A', 0.12, 0.2),
      pupil: pbr('#070A16', 0.08, 0.3),
      blush: pbr('#7EB4F5', 0.5, 0.0, { transparent: true, opacity: 0.55 }),
      lip: pbr('#C8506B', 0.35, 0.05),
      cavity: pbr('#2A0D2E', 0.55, 0.05, { emissive: '#1C0E48', emissiveIntensity: 0.4 }),
      tongue: pbr('#F06B82', 0.4, 0.04),
      teeth: pbr('#FFFDF8', 0.18, 0.05),
      emerald: pbr('#00B884', 0.28, 0.25, { emissive: '#00422E', emissiveIntensity: 0.35 }),
      teal: pbr('#00DCE8', 0.24, 0.28, { emissive: '#005560', emissiveIntensity: 0.38 }),
      royal: pbr('#1E3EA8', 0.22, 0.32, { emissive: '#0A1A5C', emissiveIntensity: 0.35 }),
      bamboo: pbr('#E8BC52', 0.36, 0.15, { emissive: '#4D3300', emissiveIntensity: 0.18 }),
      clay: pbr('#B85D32', 0.68, 0.05),
      cream: pbr('#FFFDF2', 0.35, 0.02, { emissive: '#4D4428', emissiveIntensity: 0.18 }),
      flower1: pbr('#FFA200', 0.48, 0.05, { emissive: '#4A2600', emissiveIntensity: 0.2 }),
      flower2: pbr('#FFF6DC', 0.45, 0.02, { emissive: '#3D3520', emissiveIntensity: 0.15 }),
      // Supporting cast warm Indian skin tones & fabrics
      humanSkin1: pbr('#C98A5B', 0.48, 0.03, { emissive: '#2B160A', emissiveIntensity: 0.12 }),
      humanSkin2: pbr('#B6764A', 0.5, 0.03, { emissive: '#261308', emissiveIntensity: 0.12 }),
      yashodaSaree: pbr('#D9385A', 0.46, 0.08, { emissive: '#400A18', emissiveIntensity: 0.16 }),
      sareeGold: pbr('#FFD166', 0.28, 0.65),
      villager1: pbr('#F4A261', 0.55, 0.05),
      villager2: pbr('#2A9D8F', 0.55, 0.05),
      villager3: pbr('#E76F51', 0.55, 0.05),
      villagerWhite: pbr('#F4EFE6', 0.62, 0.02),
      cowWhite: pbr('#F7F1E5', 0.62, 0.02),
      cowSpot: pbr('#9E6B47', 0.68, 0.02),
      cowHorn: pbr('#E5D5B7', 0.45, 0.1),
      cowBell: pbr('#FFC83D', 0.25, 0.72),
    };
  }

  function helpers(parent, castShadow = true) {
    const grp = (p, pos = [0, 0, 0]) => { const g = new THREE.Group(); g.position.set(...pos); p.add(g); return g; };
    const mk = (geo, mat, p, pos = [0, 0, 0], rot = [0, 0, 0], scl = [1, 1, 1]) => {
      const m = new THREE.Mesh(geo, mat);
      m.position.set(...pos); m.rotation.set(...rot); m.scale.set(...scl);
      m.castShadow = castShadow; m.receiveShadow = true;
      p.add(m); return m;
    };
    const sph = (r, w = 24, h = 18) => new THREE.SphereGeometry(r, w, h);
    const cap = (len, r) => new THREE.CapsuleGeometry(r, Math.max(0.001, len - 2 * r), 8, 16);
    const ring = (r, tb) => new THREE.TorusGeometry(r, tb, 10, 32);
    return { grp, mk, sph, cap, ring };
  }

  // ---------------------------------------------------------------- Sculpted 3D Lord Krishna
  function buildKrishna(scene, M) {
    const { grp, mk, sph, cap, ring } = helpers(scene, true);
    const root = grp(scene), hips = grp(root);

    // Sculpted Pitambara (saffron-gold silk dhoti — bottom-to-top Lathe so normals face outward!)
    const dhotiPts = [
      new THREE.Vector2(0.41, -0.58),
      new THREE.Vector2(0.39, -0.52),
      new THREE.Vector2(0.33, -0.24),
      new THREE.Vector2(0.28, -0.02),
      new THREE.Vector2(0.24, 0.12),
    ];
    mk(new THREE.LatheGeometry(dhotiPts, 32), M.dhoti, hips, [0, 0, 0], [0, 0, 0], [1, 1, 0.94]);
    mk(ring(0.4, 0.026), M.trim, hips, [0, -0.55, 0], [Math.PI / 2, 0, 0], [1, 0.94, 1]);
    mk(ring(0.255, 0.032), M.gold, hips, [0, 0.08, 0], [Math.PI / 2, 0, 0], [1, 0.94, 1]);
    // Front pleated sash drape
    const pleat = mk(new THREE.CylinderGeometry(0.055, 0.095, 0.58, 12), M.trim, hips, [0, -0.26, 0.31], [0.16, 0, 0], [1, 1, 0.35]);

    // Spine + sculpted torso + chest + neck
    const spine = grp(hips, [0, 0.04, 0]);
    mk(cap(0.72, 0.2), M.skin, spine, [0, 0.36, 0], [0, 0, 0], [1.15, 1.0, 0.84]);
    mk(sph(0.19, 20, 14), M.skinWarm, spine, [0, 0.52, 0.04], [0, 0, 0], [1.22, 0.92, 0.82]);
    mk(new THREE.CylinderGeometry(0.082, 0.1, 0.18, 16), M.skin, spine, [0, 0.8, 0]);
    // Layered gold necklaces + Kaustubha gem
    mk(ring(0.145, 0.02), M.gold, spine, [0, 0.72, 0.03], [1.18, 0, 0]);
    mk(ring(0.2, 0.017), M.gold, spine, [0, 0.62, 0.045], [1.22, 0, 0]);
    mk(new THREE.OctahedronGeometry(0.035), M.teal, spine, [0, 0.53, 0.215]);
    // Vaijayanti garland (marigold + jasmine)
    const garland = grp(spine, [0, 0, 0]);
    for (let k = 0; k < 17; k++) {
      const a = -Math.PI * 0.48 + (k / 16) * Math.PI * 0.96;
      mk(sph(0.028, 10, 8), k % 2 ? M.flower1 : M.flower2, garland,
        [Math.sin(a) * 0.21, 0.69 - Math.cos(a) * 0.44, 0.195 - Math.abs(Math.sin(a)) * 0.045]);
    }
    // Flowing Angavastram (continuous vertex-waving golden silk shawl, zero joint break!)
    function makeKrishnaScarf(side) {
      const rootSc = grp(spine, [0.27 * side, 0.61, -0.04]);
      const W = 0.14, L = 0.84;
      const geo = new THREE.PlaneGeometry(W, L, 3, 14);
      geo.translate(0, -L / 2, 0);
      const pa = geo.attributes.position;
      const base = new Float32Array(pa.array.length);
      for (let i = 0; i < pa.count; i++) {
        const y = pa.getY(i), u = -y / L;
        pa.setX(i, pa.getX(i) + side * (0.28 * Math.sin(u * Math.PI * 0.65) + 0.12 * u));
        pa.setZ(i, pa.getZ(i) - 0.16 * u);
        base[i * 3] = pa.getX(i); base[i * 3 + 1] = pa.getY(i); base[i * 3 + 2] = pa.getZ(i);
      }
      geo.computeVertexNormals();
      mk(geo, M.sash, rootSc);
      return {
        root: rootSc,
        update(t, ph) {
          for (let i = 0; i < pa.count; i++) {
            const v = clamp(-base[i * 3 + 1] / L);
            const wz = Math.sin(v * 4.2 - t * 3.1 + ph) * 0.11 * v;
            const wx = Math.cos(v * 3.2 - t * 2.4 + ph) * 0.06 * v * side;
            pa.setXYZ(i, base[i * 3] + wx, base[i * 3 + 1], base[i * 3 + 2] + wz);
          }
          pa.needsUpdate = true; geo.computeVertexNormals();
        },
      };
    }
    const scarfL = makeKrishnaScarf(-1), scarfR = makeKrishnaScarf(1);

    // Expressive Head (sculpted cheeks, chin, nose, animated eyes & eyebrows)
    const head = grp(spine, [0, 0.98, 0]);
    mk(sph(0.23, 32, 24), M.skin, head, [0, 0, 0], [0, 0, 0], [1.0, 1.04, 0.96]);
    // Soft sculpted nose & warm cheeks
    mk(sph(0.028, 12, 10), M.skinWarm, head, [0, -0.018, 0.228], [0, 0, 0], [0.85, 1.1, 0.9]);
    // Lush dark wavy hair + curls + topknot
    mk(sph(0.238, 28, 20), M.hair, head, [0, 0.05, -0.045], [0, 0, 0], [1.03, 0.96, 1.0]);
    for (let k = 0; k < 11; k++) {
      const a = -Math.PI * 0.65 + (k / 10) * Math.PI * 1.3;
      mk(sph(0.056, 12, 10), M.hair, head, [Math.sin(a) * 0.215, 0.135 - Math.abs(Math.sin(a)) * 0.045, Math.cos(a) * 0.19 - 0.035]);
    }
    mk(sph(0.115, 18, 14), M.hair, head, [0, 0.285, -0.025]);
    // Golden mukut headband + pearl trim
    mk(ring(0.222, 0.02), M.gold, head, [0, 0.145, -0.01], [Math.PI / 2 - 0.12, 0, 0]);
    mk(ring(0.118, 0.017), M.gold, head, [0, 0.24, -0.025], [Math.PI / 2, 0, 0]);
    // Iconic Morpankh (layered peacock feather with gentle sway)
    const feather = grp(head, [0.045, 0.31, 0.01]);
    feather.rotation.set(-0.08, 0, -0.25);
    mk(new THREE.CylinderGeometry(0.007, 0.012, 0.36, 8), M.gold, feather, [0, 0.16, 0]);
    mk(sph(0.125, 20, 14), M.emerald, feather, [0, 0.37, 0], [0, 0, 0], [0.86, 1.3, 0.2]);
    mk(sph(0.086, 18, 12), M.teal, feather, [0, 0.38, 0.018], [0, 0, 0], [0.82, 1.18, 0.2]);
    mk(sph(0.054, 16, 10), M.gold, feather, [0, 0.38, 0.032], [0, 0, 0], [0.8, 1.05, 0.18]);
    mk(sph(0.032, 14, 10), M.royal, feather, [0, 0.375, 0.042], [0, 0, 0], [0.78, 1.0, 0.18]);

    // Expressive eyes (with blink scale), eyebrows, kundal earrings, tilak, smile
    const eyes = [], brows = [];
    for (const s of [-1, 1]) {
      const eg = grp(head, [0.082 * s, 0.028, 0.196]);
      mk(sph(0.052, 18, 14), M.white, eg, [0, 0, 0], [0, 0, 0], [1.06, 1.14, 0.55]);
      mk(sph(0.034, 16, 12), M.iris, eg, [0.003 * s, -0.002, 0.02], [0, 0, 0], [1, 1.08, 0.55]);
      mk(sph(0.02, 14, 10), M.pupil, eg, [0.004 * s, -0.003, 0.028], [0, 0, 0], [1, 1.06, 0.55]);
      mk(sph(0.012, 10, 8), M.white, eg, [0.014 * s, 0.014, 0.036], [0, 0, 0], [1, 1, 0.6]);
      eyes.push(eg);

      const bg = grp(head, [0.085 * s, 0.1, 0.198]);
      mk(cap(0.115, 0.012), M.hair, bg, [0, 0, 0], [0, 0, Math.PI / 2 + 0.15 * s], [1, 1, 0.7]);
      brows.push(bg);

      mk(sph(0.034, 12, 10), M.blush, head, [0.132 * s, -0.042, 0.172], [0, 0, 0], [1.15, 0.7, 0.4]);
      mk(sph(0.052, 14, 12), M.skin, head, [0.222 * s, 0.0, -0.01], [0, 0, 0], [0.48, 1.05, 0.82]);
      mk(ring(0.038, 0.011), M.gold, head, [0.232 * s, -0.062, 0.0], [0, Math.PI / 2, 0]);
    }
    // Tilak + warm animated smile
    mk(new THREE.BoxGeometry(0.013, 0.072, 0.01), M.gold, head, [-0.015, 0.098, 0.224]);
    mk(new THREE.BoxGeometry(0.013, 0.072, 0.01), M.gold, head, [0.015, 0.098, 0.224]);
    mk(new THREE.BoxGeometry(0.042, 0.013, 0.01), M.gold, head, [0, 0.064, 0.226]);
    mk(sph(0.011, 8, 8), M.trim, head, [0, 0.094, 0.229], [0, 0, 0], [1, 1, 0.5]);
    const smile = mk(new THREE.TorusGeometry(0.046, 0.009, 8, 18, Math.PI), M.lip, head, [0, -0.072, 0.215], [0, 0, Math.PI], [1.25, 0.78, 1]);
    // Animated lip-sync & cosmic wonder mouth rig (smooth inset arch + cosmic sparkles)
    const mouthCavity = mk(sph(0.042, 16, 12), M.cavity, head, [0, -0.078, 0.196], [0, 0, 0], [1.1, 0.25, 0.55]);
    const teeth = mk(sph(0.026, 12, 8), M.teeth, head, [0, -0.065, 0.205], [0, 0, 0], [1.25, 0.28, 0.55]);
    const tongue = mk(sph(0.022, 12, 10), M.tongue, head, [0, -0.095, 0.208], [0, 0, 0], [1.05, 0.42, 0.75]);
    const mouthStars = [];
    for (const [sx, sy, col] of [[0, -0.078, M.gold], [-0.015, -0.072, M.teal], [0.014, -0.085, M.white]]) {
      const st = mk(sph(0.006, 8, 6), col, head, [sx, sy, 0.218]); st.visible = false; mouthStars.push(st);
    }
    mouthCavity.visible = false; teeth.visible = false; tongue.visible = false;

    // Articulated Arms + Wrists + Individual Pivoting Fingers
    function arm(side) {
      const sh = grp(spine, [0.32 * side, 0.63, 0]);
      mk(sph(0.088, 16, 12), M.skin, sh);
      mk(cap(0.35, 0.066), M.skin, sh, [0, -0.175, 0]);
      mk(ring(0.074, 0.015), M.gold, sh, [0, -0.14, 0], [Math.PI / 2, 0, 0]);
      const el = grp(sh, [0, -0.35, 0]);
      mk(sph(0.062, 14, 12), M.skin, el);
      mk(cap(0.33, 0.056), M.skin, el, [0, -0.165, 0]);
      mk(ring(0.062, 0.015), M.gold, el, [0, -0.27, 0], [Math.PI / 2, 0, 0]);
      const hand = grp(el, [0, -0.34, 0]);
      mk(sph(0.064, 14, 12), M.skinWarm, hand, [0, 0, 0], [0, 0, 0], [0.95, 1.15, 0.7]);
      const fingers = [];
      for (let f = 0; f < 4; f++) {
        const fg = grp(hand, [(f - 1.5) * 0.025 * side, -0.045, 0.01]);
        mk(cap(0.068, 0.013), M.skinWarm, fg, [0, -0.032, 0]);
        fingers.push(fg);
      }
      const pinkyTip = grp(fingers[3], [0, -0.072, 0]);
      const thumb = grp(hand, [-0.05 * side, -0.022, 0.025]);
      mk(cap(0.055, 0.014), M.skinWarm, thumb, [0, -0.024, 0], [0, 0, 0.55 * side]);
      return { sh, el, hand, fingers, pinkyTip, thumb };
    }
    const L = arm(1), Rr = arm(-1);

    // Articulated Legs + Feet + Anklets
    function leg(side) {
      const hp = grp(hips, [0.135 * side, -0.05, 0]);
      mk(cap(0.45, 0.088), M.skin, hp, [0, -0.225, 0]);
      const kn = grp(hp, [0, -0.45, 0]);
      mk(sph(0.072, 14, 12), M.skin, kn);
      mk(cap(0.43, 0.072), M.skin, kn, [0, -0.215, 0]);
      const an = grp(kn, [0, -0.43, 0]);
      mk(ring(0.076, 0.015), M.gold, an, [0, 0.02, 0], [Math.PI / 2, 0, 0]);
      mk(sph(0.076, 14, 12), M.skinWarm, an, [0, -0.025, 0.058], [0, 0, 0], [0.88, 0.62, 1.68]);
      return { hp, kn, an };
    }
    const hL = leg(1), hR = leg(-1);

    // Bansuri (golden bamboo flute)
    const flute = grp(scene);
    mk(new THREE.CylinderGeometry(0.019, 0.021, 0.94, 14), M.bamboo, flute, [0, 0, 0], [0, 0, Math.PI / 2]);
    for (let k = -2; k <= 3; k++) mk(sph(0.01, 8, 6), M.pupil, flute, [k * 0.095, 0.018, 0], [0, 0, 0], [1, 0.45, 1]);
    mk(ring(0.023, 0.008), M.trim, flute, [-0.43, 0, 0], [0, Math.PI / 2, 0]);
    mk(ring(0.023, 0.008), M.trim, flute, [0.43, 0, 0], [0, Math.PI / 2, 0]);

    // Makhan Matki (ornate butter pot with overflowing creamy makhan)
    const matki = grp(scene);
    mk(sph(0.23, 22, 16), M.clay, matki, [0, 0, 0], [0, 0, 0], [1.1, 0.88, 1.1]);
    mk(ring(0.155, 0.028), M.clay, matki, [0, 0.185, 0], [Math.PI / 2, 0, 0]);
    mk(ring(0.248, 0.016), M.gold, matki, [0, 0.03, 0], [Math.PI / 2, 0, 0]);
    mk(sph(0.14, 16, 12), M.cream, matki, [0, 0.215, 0], [0, 0, 0], [1.05, 0.72, 1.05]);
    mk(sph(0.058, 12, 10), M.cream, matki, [0.11, 0.175, 0.1], [0, 0, 0], [0.8, 1.2, 0.8]);
    mk(sph(0.05, 12, 10), M.cream, matki, [-0.1, 0.165, 0.11], [0, 0, 0], [0.9, 1.1, 0.9]);

    return { root, hips, spine, head, feather, eyes, brows, smile, mouthCavity, teeth, tongue, mouthStars, scarfL, scarfR, garland, pleat, L, Rr, hL, hR, flute, matki };
  }

  // ---------------------------------------------------------------- Supporting Cast: Sacred Cow (Gau Mata)
  function buildCow(scene, M, pos, rotY, phase) {
    const { grp, mk, sph, cap } = helpers(scene, true);
    const root = grp(scene, pos); root.rotation.y = rotY;
    const body = grp(root, [0, 0.72, 0]);
    mk(cap(0.92, 0.29), M.cowWhite, body, [0, 0, 0], [Math.PI / 2, 0, 0], [0.92, 1, 1.04]);
    mk(sph(0.21, 14, 10), M.cowSpot, body, [0.16, 0.06, -0.08], [0, 0, 0], [0.65, 0.9, 1.1]);
    mk(sph(0.15, 12, 10), M.cowWhite, body, [0, 0.24, 0.22], [0, 0, 0], [0.7, 0.8, 0.9]); // Indian hump
    // Neck + head + blinking eyes + chewing jaw + twitching ears + golden bell
    const neck = grp(body, [0, 0.12, 0.44]);
    mk(cap(0.38, 0.14), M.cowWhite, neck, [0, 0.08, 0.08], [0.45, 0, 0]);
    const bell = grp(neck, [0, -0.11, 0.12]);
    mk(sph(0.055, 12, 10), M.cowBell, bell, [0, -0.04, 0]);
    const hd = grp(neck, [0, 0.24, 0.2]);
    mk(sph(0.18, 18, 14), M.cowWhite, hd, [0, 0, 0], [0, 0, 0], [0.92, 0.95, 1.25]);
    const jaw = grp(hd, [0, -0.06, 0.12]);
    mk(sph(0.115, 14, 10), M.humanSkin1, jaw, [0, 0, 0.07], [0, 0, 0], [1.02, 0.65, 0.72]);
    const eyes = [], ears = [];
    for (const s of [-1, 1]) {
      const eg = grp(hd, [0.11 * s, 0.04, 0.11]);
      mk(sph(0.036, 12, 10), M.white, eg);
      mk(sph(0.022, 10, 8), M.pupil, eg, [0.01 * s, 0, 0.02]);
      eyes.push(eg);
      mk(new THREE.ConeGeometry(0.032, 0.2, 8), M.cowHorn, hd, [0.11 * s, 0.19, -0.02], [0.15, 0, -0.45 * s]);
      const ear = grp(hd, [0.15 * s, 0.07, -0.02]);
      mk(sph(0.08, 10, 8), M.cowWhite, ear, [0.05 * s, 0, 0], [0, 0, -0.3 * s], [1.1, 0.45, 0.55]);
      ears.push(ear);
    }
    // 4 articulated knees & hooves
    const legs = [];
    for (const [lx, lz] of [[-0.17, 0.26], [0.17, 0.26], [-0.17, -0.26], [0.17, -0.26]]) {
      const lg = grp(body, [lx, -0.18, lz]);
      mk(cap(0.3, 0.065), M.cowWhite, lg, [0, -0.14, 0]);
      const kn = grp(lg, [0, -0.28, 0]);
      mk(cap(0.28, 0.054), M.cowWhite, kn, [0, -0.13, 0]);
      mk(new THREE.CylinderGeometry(0.055, 0.06, 0.06, 10), M.hair, kn, [0, -0.26, 0]);
      legs.push({ lg, kn });
    }
    // 2-segment swishing tail
    const tail = grp(body, [0, 0.08, -0.46]);
    mk(cap(0.26, 0.026), M.cowWhite, tail, [0, -0.12, -0.02], [-0.18, 0, 0]);
    const tailMid = grp(tail, [0, -0.23, -0.04]);
    mk(cap(0.24, 0.022), M.cowWhite, tailMid, [0, -0.12, -0.02], [-0.18, 0, 0]);
    mk(sph(0.055, 10, 8), M.cowSpot, tailMid, [0, -0.25, -0.04], [0, 0, 0], [0.8, 1.3, 0.8]);

    return (t) => {
      const br = Math.sin(t * 2.1 + phase);
      for (const e of eyes) e.scale.y = blinkFactor(t, phase + 0.6);
      body.position.y = 0.72 + br * 0.016;
      body.rotation.z = Math.sin(t * 1.1 + phase) * 0.018;
      neck.rotation.x = Math.sin(t * 1.25 + phase) * 0.1;
      hd.rotation.y = Math.sin(t * 0.9 + phase) * 0.17;
      hd.rotation.z = Math.cos(t * 0.8 + phase) * 0.05;
      bell.rotation.z = Math.sin(t * 3.4 + phase) * 0.18;
      jaw.rotation.x = Math.max(0, Math.sin(t * 3.8 + phase)) * 0.14;
      ears[0].rotation.z = Math.sin(t * 5.2 + phase) * 0.14;
      ears[1].rotation.z = -Math.sin(t * 5.2 + phase + 0.3) * 0.14;
      // Subtle front-right hoof paw / shift + weight transfer
      const paw = Math.max(0, Math.sin(t * 1.4 + phase));
      legs[1].lg.rotation.x = -paw * 0.14;
      legs[1].kn.rotation.x = paw * 0.28;
      tail.rotation.z = Math.sin(t * 4.5 + phase) * 0.32;
      tailMid.rotation.z = Math.sin(t * 4.5 + phase - 0.65) * 0.36;
    };
  }

  // ---------------------------------------------------------------- Supporting Cast: Villagers & Mother Yashoda
  function buildVillager(scene, M, opts) {
    const { grp, mk, sph, cap, ring } = helpers(scene, true);
    const { pos, rotY, clothMat, skinMat, scale = 0.88, isYashoda = false, phase = 0, lookUp = false } = opts;
    const root = grp(scene, pos); root.rotation.y = rotY; root.scale.setScalar(scale);
    const body = grp(root, [0, 0.92, 0]);
    mk(new THREE.CylinderGeometry(0.22, 0.36, 0.68, 22), isYashoda ? M.yashodaSaree : M.villagerWhite, body, [0, -0.32, 0]);
    if (isYashoda) mk(ring(0.35, 0.02), M.sareeGold, body, [0, -0.64, 0], [Math.PI / 2, 0, 0]);
    const spine = grp(body, [0, 0.04, 0]);
    mk(cap(0.68, 0.19), isYashoda ? M.yashodaSaree : clothMat, spine, [0, 0.34, 0], [0, 0, 0], [1.08, 1, 0.82]);
    if (isYashoda) mk(new THREE.TorusGeometry(0.28, 0.032, 8, 24, Math.PI), M.sareeGold, spine, [0, 0.42, 0.02], [0.25, 0.2, -0.75]);
    const hd = grp(spine, [0, 0.88, 0]);
    mk(sph(0.21, 22, 16), skinMat, hd);
    mk(sph(0.216, 18, 14), M.hair, hd, [0, 0.045, -0.045], [0, 0, 0], [1.02, 0.94, 1]);
    if (isYashoda) {
      mk(sph(0.11, 14, 10), M.hair, hd, [0, 0.06, -0.22]);
      mk(ring(0.11, 0.018), M.flower2, hd, [0, 0.06, -0.2], [0.2, 0, 0]);
      mk(sph(0.016, 8, 8), M.trim, hd, [0, 0.06, 0.212]);
    } else {
      mk(new THREE.TorusGeometry(0.2, 0.052, 10, 24), clothMat, hd, [0, 0.13, -0.01], [Math.PI / 2 - 0.12, 0, 0]);
    }
    const eyes = [];
    for (const s of [-1, 1]) {
      const eg = grp(hd, [0.075 * s, 0.025, 0.18]);
      mk(sph(0.042, 14, 10), M.white, eg, [0, 0, 0], [0, 0, 0], [1, 1.1, 0.55]);
      mk(sph(0.024, 12, 8), M.pupil, eg, [0, 0, 0.022], [0, 0, 0], [1, 1.05, 0.55]);
      eyes.push(eg);
    }
    mk(new THREE.TorusGeometry(0.038, 0.008, 6, 14, Math.PI), M.lip, hd, [0, -0.065, 0.195], [0, 0, Math.PI], [1.2, 0.75, 1]);
    const gaspMouth = mk(sph(0.028, 12, 10), M.cavity, hd, [0, -0.072, 0.194], [0, 0, 0], [1.1, 0.65, 0.5]);

    // 2-segment arms with elbows & hands
    function vArm(side) {
      const sh = grp(spine, [0.28 * side, 0.56, 0]);
      mk(cap(0.3, 0.056), isYashoda ? M.yashodaSaree : skinMat, sh, [0, -0.14, 0]);
      const el = grp(sh, [0, -0.28, 0]);
      mk(cap(0.28, 0.048), skinMat, el, [0, -0.13, 0]);
      mk(sph(0.054, 12, 10), skinMat, el, [0, -0.27, 0]);
      return { sh, el };
    }
    const armL = vArm(1), armR = vArm(-1);

    // Articulated knees & feet
    function vLeg(side) {
      const hp = grp(body, [0.12 * side, -0.45, 0]);
      mk(cap(0.26, 0.072), skinMat, hp, [0, -0.12, 0]);
      const kn = grp(hp, [0, -0.24, 0]);
      mk(cap(0.24, 0.062), skinMat, kn, [0, -0.12, 0]);
      mk(sph(0.068, 12, 10), skinMat, kn, [0, -0.23, 0.04], [0, 0, 0], [0.9, 0.65, 1.45]);
      return { hp, kn };
    }
    const legL = vLeg(1), legR = vLeg(-1);

    return (t) => {
      const b = blinkFactor(t, phase);
      for (const e of eyes) e.scale.y = b;
      const groove = Math.sin(t * 2.8 + phase);
      const step = Math.sin(t * 3.4 + phase);
      body.position.y = 0.92 + Math.abs(groove) * 0.025;
      spine.rotation.z = groove * 0.055;
      hd.rotation.x = (lookUp ? -0.34 : 0.02) + Math.sin(t * 1.5 + phase) * 0.045;
      hd.rotation.y = Math.sin(t * 1.1 + phase) * 0.12;
      gaspMouth.visible = lookUp || Math.sin(t * 3.6 + phase) > 0.35;
      gaspMouth.scale.y = lookUp ? 0.95 : 0.35 + 0.4 * Math.max(0, Math.sin(t * 5 + phase));

      legL.hp.rotation.x = Math.max(0, step) * 0.16;
      legL.kn.rotation.x = Math.max(0, step) * 0.24;
      legR.hp.rotation.x = Math.max(0, -step) * 0.16;
      legR.kn.rotation.x = Math.max(0, -step) * 0.24;

      if (lookUp) {
        // Cheering / clapping in awe looking up at Govardhan
        armL.sh.rotation.set(-0.95, 0, 0.52 + Math.sin(t * 4.5 + phase) * 0.14);
        armL.el.rotation.set(-1.1 + Math.sin(t * 6.0 + phase) * 0.25, 0, -0.35);
        armR.sh.rotation.set(-0.95, 0, -0.52 - Math.sin(t * 4.5 + phase) * 0.14);
        armR.el.rotation.set(-1.1 + Math.sin(t * 6.0 + phase) * 0.25, 0, 0.35);
      } else if (isYashoda) {
        // Warm amazed / caring gesture toward Krishna with elbow follow-through
        armL.sh.rotation.set(-0.72 + Math.sin(t * 2.2) * 0.1, 0, -0.2);
        armL.el.rotation.set(-0.95 + Math.cos(t * 2.2) * 0.18, 0, -0.25);
        armR.sh.rotation.set(-0.82 + Math.cos(t * 2.2) * 0.1, 0, 0.2);
        armR.el.rotation.set(-1.05 + Math.sin(t * 2.2) * 0.18, 0, 0.25);
      } else {
        // Joyful clapping rhythm to Krishna's flute!
        const clap = Math.sin(t * 5.2 + phase);
        armL.sh.rotation.set(-0.62, 0, -0.28 + clap * 0.12);
        armL.el.rotation.set(-1.05, 0, -0.45 - clap * 0.28);
        armR.sh.rotation.set(-0.62, 0, 0.28 - clap * 0.12);
        armR.el.rotation.set(-1.05, 0, 0.45 + clap * 0.28);
      }
    };
  }

  // Sculpted Govardhan Hill with trees, waterfalls, & golden protective dome
  function buildGovardhan(scene) {
    const g = new THREE.Group(); const r2 = rng(19);
    const geo = new THREE.ConeGeometry(1.9, 1.7, 18, 5); const pa = geo.attributes.position;
    for (let i = 0; i < pa.count; i++) {
      const x = pa.getX(i), y = pa.getY(i), z = pa.getZ(i);
      if (y > -0.82 && y < 0.82) {
        // Spatial-coordinate noise ensures UV-seam vertices deform identically -> zero cracks!
        pa.setX(i, x + Math.sin(x * 3.1 + y * 4.7 + z * 2.3) * 0.14);
        pa.setZ(i, z + Math.cos(z * 3.5 - y * 4.1 + x * 2.9) * 0.14);
        pa.setY(i, y + Math.sin(x * 3.9 + z * 3.3) * 0.08);
      }
    }
    geo.computeVertexNormals(); geo.translate(0, 0.85, 0);
    const rock = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: '#6E5643', roughness: 0.86, flatShading: true }));
    rock.castShadow = true; rock.receiveShadow = true; g.add(rock);
    for (let k = 0; k < 22; k++) {
      const a = r2() * 6.28, rr = 0.22 + r2() * 1.25;
      const y = 0.25 + (1 - rr / 1.9) * 1.15;
      const tr = new THREE.Mesh(new THREE.DodecahedronGeometry(0.18, 0),
        new THREE.MeshStandardMaterial({ color: k % 3 ? '#2B8A4E' : '#3FA85D', roughness: 0.75, flatShading: true }));
      tr.position.set(Math.cos(a) * rr, y, Math.sin(a) * rr); g.add(tr);
    }
    const aura = new THREE.Mesh(
      new THREE.RingGeometry(0.25, 2.0, 56),
      new THREE.MeshBasicMaterial({ color: '#FFD166', transparent: true, opacity: 0.42, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false })
    );
    aura.rotation.x = Math.PI / 2; aura.position.y = 0.04; g.add(aura);
    scene.add(g); return g;
  }

  const POSES = {
    flute: {
      y: 0.98, sp: [0.02, 0.08, -0.07], hd: [0.04, 0.15, -0.1],
      shL: [-1.1, 0.3, -0.55], elL: [-1.35, 0, -0.4],
      shR: [-0.95, -0.25, 0.25], elR: [-1.45, 0, 0.55],
      hpL: [0.08, 0, 0.08], hpR: [-0.15, 0.24, -0.22], knL: 0.08, knR: 0.3, flute: true
    },
    govardhan: {
      y: 0.98, sp: [0, 0, 0.04], hd: [-0.05, -0.08, 0.04],
      shL: [0, 0, 2.95], elL: [-0.08, 0, 0],
      shR: [0.1, 0, -0.48], elR: [-0.85, 0, 0.55],
      hpL: [0, 0, 0.1], hpR: [0, 0, -0.1], knL: 0.04, knR: 0.04, govardhan: true
    },
    makhan: {
      y: 0.96, sp: [0.06, -0.06, 0], hd: [0.08, 0.06, 0.08],
      shL: [-0.75, 0, -0.25], elL: [-1.15, 0, -0.35],
      shR: [-0.95, 0, 0.35], elR: [-1.3, 0, 0.5],
      hpL: [0.12, 0, 0.1], hpR: [0.04, 0, -0.1], knL: 0.2, knR: 0.1, matki: true
    },
    teach: {
      y: 0.98, sp: [0, 0, 0], hd: [0.02, -0.06, 0],
      shL: [-0.35, 0, 0.2], elL: [-0.9, 0, 0],
      shR: [-0.55, 0, -0.65], elR: [-1.65, 0, 0.25],
      hpL: [0, 0, 0.06], hpR: [0, 0, -0.06], knL: 0.02, knR: 0.02
    },
    bless: {
      y: 0.98, sp: [0, 0, 0], hd: [0.02, 0, 0],
      shL: [-0.2, 0, 0.18], elL: [-0.65, 0, 0],
      shR: [-0.35, 0, -0.8], elR: [-1.9, 0, 0],
      hpL: [0, 0, 0.06], hpR: [0, 0, -0.06], knL: 0.02, knR: 0.02
    },
    dance: {
      y: 1.02, sp: [0.04, 0.16, 0.08], hd: [-0.04, -0.14, -0.08],
      shL: [-0.35, 0, 1.95], elL: [-0.85, 0, 0],
      shR: [-0.45, 0, -1.65], elR: [-0.95, 0, 0],
      hpL: [-0.38, 0, 0.18], hpR: [0.14, 0, -0.12], knL: 0.78, knR: 0.14
    },
  };

  function applyPose(m, name, t, speechAmt = 0, cueBoost = 0, p = {}, openProg = 0) {
    const P = POSES[name] || POSES.flute;
    const br = Math.sin(t * 2.4) * 0.016;
    const sway = Math.sin(t * 1.7);
    const settle = outCubic(clamp(t / 0.42));
    const introDip = Math.sin(clamp(t / 0.42) * Math.PI) * 0.045;
    const eul = (o, a) => o.rotation.set(a[0], a[1], a[2]);

    // Natural eye blink, expressive eyebrows, and lip-synced + cosmic wonder mouth!
    const blink = blinkFactor(t, 0.4);
    for (const e of m.eyes) e.scale.y = blink;
    const browLift = Math.sin(t * 1.9) * 0.008 + speechAmt * 0.009 + cueBoost * 0.014;
    for (const b of m.brows) b.position.y = 0.1 + browLift;

    const cosmicMouth = p.mouthOpen ? 0.92 : openProg;
    const isFluting = !!P.flute && cosmicMouth < 0.2;
    const mouthOpen = isFluting ? 0 : clamp(Math.max(speechAmt * 0.85, cosmicMouth, cueBoost * 0.35), 0, 1);
    m.mouthCavity.visible = mouthOpen > 0.08;
    m.mouthCavity.scale.set(1.0 + cosmicMouth * 0.35, 0.22 + mouthOpen * (cosmicMouth > 0.3 ? 1.25 : 0.78), 0.58);
    m.teeth.visible = mouthOpen > 0.25 && cosmicMouth < 0.65;
    m.tongue.visible = mouthOpen > 0.3 && cosmicMouth < 0.65;
    for (const ms of m.mouthStars) ms.visible = cosmicMouth > 0.45 && mouthOpen > 0.35;
    m.smile.visible = mouthOpen < 0.32;
    m.smile.scale.y = 0.78 + 0.14 * Math.abs(Math.sin(t * 2.8));

    // Dynamic body weight shift + realistic step/bounce + anticipation
    if (name === 'dance') {
      const hop = Math.abs(Math.sin(t * 4.4));
      m.root.position.set(Math.sin(t * 2.2) * 0.12, P.y + hop * 0.16 - introDip * 0.3, 0);
      m.root.rotation.set(0, Math.sin(t * 2.2) * 0.34, sway * 0.04);
    } else {
      m.root.position.set(sway * 0.032, P.y - introDip * 0.4 + Math.sin(t * 2.4) * 0.015 + cueBoost * 0.028, 0);
      m.root.rotation.set(0, sway * 0.09, sway * 0.025);
    }

    eul(m.spine, [P.sp[0] + br + (1 - settle) * 0.05, P.sp[1] + sway * 0.04, P.sp[2] + sway * 0.035]);
    const tLag = t - 0.11;
    eul(m.head, [
      P.hd[0] + Math.sin(tLag * 1.6) * 0.035 - mouthOpen * 0.035,
      P.hd[1] + sway * 0.08,
      P.hd[2] + Math.cos(tLag * 1.3) * 0.03,
    ]);

    // Secondary cloth, dhoti pleat, Vaijayanti garland & peacock feather overlapping wave physics
    m.feather.rotation.z = -0.25 + Math.sin(t * 2.8 - 0.55) * 0.09;
    m.feather.rotation.x = -0.08 + Math.cos(t * 2.3 - 0.4) * 0.04;
    m.scarfL.update(t, 0);
    m.scarfR.update(t, 0.7);
    m.garland.rotation.set(Math.abs(sway) * 0.04, 0, sway * 0.055);
    m.pleat.rotation.z = sway * 0.065;

    // Fluid multi-joint arm, wrist & articulated individual finger animations per pose!
    eul(m.L.sh, P.shL); eul(m.L.el, P.elL);
    eul(m.Rr.sh, P.shR); eul(m.Rr.el, P.elR);
    m.L.hand.rotation.set(0, 0, 0); m.Rr.hand.rotation.set(0, 0, 0);

    if (name === 'teach' || name === 'bless') {
      m.Rr.sh.rotation.z += Math.sin(t * 2.6) * 0.08 + cueBoost * 0.12;
      m.Rr.el.rotation.x += Math.cos(t * 2.6) * 0.12;
      m.Rr.hand.rotation.set(-0.25 + Math.sin(t * 3.2) * 0.1, 0, Math.cos(t * 2.8) * 0.08);
      m.L.sh.rotation.x += Math.sin(t * 2.1) * 0.06;
    } else if (name === 'flute') {
      m.L.el.rotation.x += Math.sin(t * 5.2) * 0.04;
      m.Rr.el.rotation.x += Math.cos(t * 5.2) * 0.04;
      m.L.hand.rotation.set(-0.35, 0.2, -0.15);
      m.Rr.hand.rotation.set(-0.35, -0.2, 0.15);
    } else if (name === 'makhan') {
      m.Rr.el.rotation.x += Math.sin(t * 3.6) * 0.18;
      m.Rr.hand.rotation.x = Math.cos(t * 3.6) * 0.25;
    } else if (name === 'govardhan') {
      // Arm is raised (+2.95 rad Z); a small +0.18 Z trim aims local -Y fingers & pinky straight up!
      m.L.hand.rotation.set(-0.08, 0, 0.18 + Math.sin(t * 2.1) * 0.03);
      m.Rr.sh.rotation.z += Math.sin(t * 2.1) * 0.06;
    } else if (name === 'dance') {
      m.L.sh.rotation.z += Math.sin(t * 4.4) * 0.25;
      m.Rr.sh.rotation.z -= Math.sin(t * 4.4) * 0.25;
      m.L.el.rotation.x += Math.cos(t * 4.4) * 0.18;
      m.Rr.el.rotation.x -= Math.cos(t * 4.4) * 0.18;
      m.L.hand.rotation.z = Math.sin(t * 4.4) * 0.35;
      m.Rr.hand.rotation.z = -Math.sin(t * 4.4) * 0.35;
    }

    // Individual finger animations (flute playing taps, Govardhan extended pinky, expressive mudras!)
    if (name === 'flute') {
      m.L.fingers.forEach((f, i) => { f.rotation.x = -0.35 - 0.38 * Math.max(0, Math.sin(t * 7.8 + i * 1.15)); });
      m.Rr.fingers.forEach((f, i) => { f.rotation.x = -0.35 - 0.38 * Math.max(0, Math.cos(t * 7.8 + i * 1.05)); });
    } else if (name === 'govardhan') {
      m.L.fingers.forEach((f, i) => { f.rotation.x = i === 3 ? 0.05 : -1.25; }); // Little pinky extended vertically!
      m.L.thumb.rotation.x = -0.85;
      m.Rr.fingers.forEach((f, i) => { f.rotation.x = -0.25 - i * 0.08; });
    } else if (name === 'makhan') {
      const scoop = 0.75 + Math.sin(t * 3.6) * 0.45;
      m.Rr.fingers.forEach((f, i) => { f.rotation.x = -scoop; });
      m.L.fingers.forEach((f) => { f.rotation.x = -0.9; }); // cradling the clay pot
    } else {
      m.L.fingers.forEach((f, i) => { f.rotation.x = -0.2 - i * 0.08 + Math.sin(t * 2.8 + i) * 0.07; });
      m.Rr.fingers.forEach((f, i) => { f.rotation.x = (name === 'teach' && i === 0) ? -0.9 : -0.14 - Math.sin(t * 3.0 + i * 0.4) * 0.1; });
    }

    eul(m.hL.hp, P.hpL); eul(m.hR.hp, P.hpR);
    m.hL.kn.rotation.set(P.knL + Math.max(0, sway) * 0.04, 0, 0);
    m.hR.kn.rotation.set(P.knR + Math.max(0, -sway) * 0.04, 0, 0);
    if (name === 'dance') {
      m.hL.hp.rotation.x = -0.38 + Math.sin(t * 4.4) * 0.22;
      m.hR.hp.rotation.x = 0.14 - Math.sin(t * 4.4) * 0.22;
    }

    m.root.updateMatrixWorld(true);

    m.flute.visible = !!P.flute && cosmicMouth < 0.2;
    if (m.flute.visible) {
      const hp = new THREE.Vector3(); m.head.getWorldPosition(hp);
      m.flute.position.set(hp.x + 0.18, hp.y - 0.075, hp.z + 0.24);
      m.flute.rotation.set(0.05, -0.18, -0.14 + sway * 0.04);
    }
    m.matki.visible = !!P.matki;
    if (P.matki) {
      const lp = new THREE.Vector3(); m.L.hand.getWorldPosition(lp);
      m.matki.position.set(lp.x - 0.1, lp.y - 0.04, lp.z + 0.12);
      m.matki.rotation.set(0.12, t * 0.35, -0.1);
    }
    return P;
  }

  // ---------------------------------------------------------------- Environment + Cast
  function buildEnv(scene, env, M, poseName) {
    const upd = [];
    const sky = env.sky || ['#0B102B', '#2A4D8F'];
    scene.background = skyTex(sky[0], sky[1]);
    scene.fog = new THREE.FogExp2(sky[1], env.rain ? 0.022 : 0.014);

    // Cinematic 3-point + hemisphere lighting with soft shadows
    scene.add(new THREE.HemisphereLight('#FFF4DC', '#1E3A2F', 1.15));
    const key = new THREE.DirectionalLight('#FFF1D6', 2.2);
    key.position.set(4.5, 8.5, 6.5);
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    key.shadow.camera.near = 1; key.shadow.camera.far = 30;
    key.shadow.camera.left = -7; key.shadow.camera.right = 7;
    key.shadow.camera.top = 7; key.shadow.camera.bottom = -7;
    scene.add(key);

    const rim = new THREE.DirectionalLight('#66E0FF', 1.35);
    rim.position.set(-5, 4, -6); scene.add(rim);
    const fill = new THREE.PointLight('#FFB703', 1.2, 14);
    fill.position.set(0, 2.2, 3.2); scene.add(fill);

    // Optional lightning flash light in storm scenes
    let flashLight = null;
    if (env.rain || env.lightning) {
      flashLight = new THREE.DirectionalLight('#D8ECFF', 0);
      flashLight.position.set(-3, 12, -2); scene.add(flashLight);
      upd.push((t) => {
        const pulse = Math.pow(Math.max(0, Math.sin(t * 2.9) * Math.sin(t * 7.3)), 10);
        flashLight.intensity = pulse * 4.5;
      });
    }

    const additive = (tex, size, color = '#ffffff', op = 1) => {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({
        map: tex, color, blending: THREE.AdditiveBlending, transparent: true, opacity: op, depthWrite: false
      }));
      s.scale.set(size, size, 1); return s;
    };
    const GL = glowTex('rgba(255,255,255,1)', 'rgba(255,255,255,0)');
    const rand = rng(108);

    if (env.stars) {
      const n = 560, pos = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) {
        const a = rand() * Math.PI * 2, e = 0.05 + rand() * 1.25, r = 72;
        pos[i * 3] = Math.cos(a) * Math.cos(e) * r;
        pos[i * 3 + 1] = Math.sin(e) * r;
        pos[i * 3 + 2] = -Math.abs(Math.sin(a) * Math.cos(e) * r) - 8;
      }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      scene.add(new THREE.Points(g, new THREE.PointsMaterial({
        size: 0.55, map: GL, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: '#FFF6DC'
      })));
    }
    if (env.sun) {
      const [x, y, z, r] = env.sun;
      const s = new THREE.Mesh(new THREE.SphereGeometry(r, 28, 20), new THREE.MeshBasicMaterial({ color: '#FFD670' }));
      s.position.set(x, y, z); scene.add(s);
      const gl = additive(GL, r * 6, '#FF9E3D', 0.85); gl.position.set(x, y, z - 0.5); scene.add(gl);
    }
    if (env.moon) {
      const [x, y, z, r] = env.moon;
      const s = new THREE.Mesh(new THREE.SphereGeometry(r, 28, 20), new THREE.MeshBasicMaterial({ color: '#FFF8E0' }));
      s.position.set(x, y, z); scene.add(s);
      const gl = additive(GL, r * 5.2, '#CFE4FF', 0.65); gl.position.set(x, y, z - 0.5); scene.add(gl);
    }
    if (env.clouds) {
      for (let i = 0; i < 8; i++) {
        const g = new THREE.Group();
        const x0 = (rand() - 0.5) * 24, y0 = 2.6 + rand() * 5.2, z0 = -8 - rand() * 10, sp = 0.16 + rand() * 0.24;
        const col = env.rain ? '#26304F' : '#FFEAD4';
        for (let k = 0; k < 4; k++) {
          const m = new THREE.Mesh(new THREE.SphereGeometry(0.85 + rand() * 0.65, 14, 10),
            new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: env.rain ? 0.82 : 0.52 }));
          m.position.set(k * 0.9 - 1.3, rand() * 0.3, rand() * 0.5); m.scale.y = 0.55; g.add(m);
        }
        g.position.set(x0, y0, z0); scene.add(g);
        upd.push((t) => { g.position.x = x0 + sp * t; });
      }
    }
    if (env.vrindavan) {
      const gd = new THREE.Mesh(new THREE.CircleGeometry(65, 64),
        new THREE.MeshStandardMaterial({ color: '#225D3F', roughness: 0.92 }));
      gd.rotation.x = -Math.PI / 2; gd.receiveShadow = true; scene.add(gd);
      // Distant rolling hills for storybook depth
      for (let h = 0; h < 6; h++) {
        const hill = new THREE.Mesh(new THREE.SphereGeometry(5 + rand() * 4, 16, 12),
          new THREE.MeshStandardMaterial({ color: '#1A4B35', roughness: 0.95 }));
        hill.position.set((h - 2.5) * 8, -2.5, -18 - rand() * 8);
        hill.scale.set(1.8, 0.75, 1); scene.add(hill);
      }
      // Swaying Kadamba trees with golden blossoms
      const spots = [[-3.8, -3.5], [4.0, -3.8], [-5.4, -7.2], [5.5, -6.8], [-2.0, -9.0], [2.6, -9.5]];
      for (const [tx, tz] of spots) {
        const tg = new THREE.Group(); tg.position.set(tx, 0, tz);
        const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.25, 2.3, 10),
          new THREE.MeshStandardMaterial({ color: '#5E3B22', roughness: 0.88 }));
        trunk.position.y = 1.15; trunk.castShadow = true; tg.add(trunk);
        const canopy = new THREE.Group(); canopy.position.y = 2.6;
        const crown = new THREE.Mesh(new THREE.DodecahedronGeometry(1.2, 1),
          new THREE.MeshStandardMaterial({ color: '#26804F', roughness: 0.78 }));
        crown.scale.set(1.2, 0.85, 1.1); crown.castShadow = true; canopy.add(crown);
        for (let b = 0; b < 6; b++) {
          const fl = new THREE.Mesh(new THREE.SphereGeometry(0.11, 8, 6), M.flower1);
          fl.position.set((rand() - 0.5) * 1.5, (rand() - 0.3) * 0.8, (rand() - 0.5) * 1.3); canopy.add(fl);
        }
        tg.add(canopy); scene.add(tg);
        const ph = rand() * 6.28;
        upd.push((t) => { canopy.rotation.z = Math.sin(t * 1.4 + ph) * 0.04; });
      }
      // Wildflower meadow dots around clearing
      for (let f = 0; f < 24; f++) {
        const a = rand() * 6.28, rr = 2.2 + rand() * 4.5;
        const fl = new THREE.Mesh(new THREE.SphereGeometry(0.055, 8, 6), f % 2 ? M.flower1 : M.flower2);
        fl.position.set(Math.cos(a) * rr, 0.05, Math.sin(a) * rr - 1.0); scene.add(fl);
      }
      // Soft sacred lotus ring under Krishna
      const r = new THREE.Mesh(new THREE.RingGeometry(1.15, 1.23, 64),
        new THREE.MeshBasicMaterial({ color: '#FFD166', transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false }));
      r.rotation.x = -Math.PI / 2; r.position.y = 0.015; scene.add(r);
    }
    if (env.yamuna) {
      const geo = new THREE.PlaneGeometry(90, 90, 56, 56); geo.rotateX(-Math.PI / 2);
      const river = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({
        color: '#10447A', emissive: '#072248', roughness: 0.25, metalness: 0.28, flatShading: true
      }));
      river.position.y = -0.02; river.receiveShadow = true; scene.add(river);
      const pa = geo.attributes.position;
      upd.push((t) => {
        for (let i = 0; i < pa.count; i++) {
          const x = pa.getX(i), z = pa.getZ(i);
          pa.setY(i, 0.09 * Math.sin(x * 0.5 + t * 1.4) + 0.07 * Math.sin(z * 0.6 - t * 1.1));
        }
        pa.needsUpdate = true; geo.computeVertexNormals();
      });
      for (let i = 0; i < 10; i++) {
        const a = (i / 10) * Math.PI * 2, rr = 2.0 + (i % 3) * 0.9;
        const lg = new THREE.Group();
        const pad = new THREE.Mesh(new THREE.CircleGeometry(0.28, 16), new THREE.MeshStandardMaterial({ color: '#1E7A4A' }));
        pad.rotation.x = -Math.PI / 2; lg.add(pad);
        const bud = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.18, 7), new THREE.MeshStandardMaterial({ color: '#FF6B9D', emissive: '#551228' }));
        bud.position.y = 0.1; lg.add(bud);
        lg.position.set(Math.cos(a) * rr, 0.05, Math.sin(a) * rr - 1.2); scene.add(lg);
        const ph = rand() * 6.28;
        upd.push((t) => { lg.position.y = 0.05 + Math.sin(t * 2 + ph) * 0.04; lg.rotation.y = t * 0.25 + ph; });
      }
    }

    // Animated Supporting Cast (Villagers, Sacred Cows, Mother Yashoda)
    const cast = env.cast || [];
    const lookUp = poseName === 'govardhan';
    if (cast.includes('villagers')) {
      upd.push(buildVillager(scene, M, { pos: [-1.45, 0, -0.55], rotY: 0.65, clothMat: M.villager1, skinMat: M.humanSkin1, scale: 0.85, phase: 0.2, lookUp }));
      upd.push(buildVillager(scene, M, { pos: [1.45, 0, -0.5], rotY: -0.65, clothMat: M.villager2, skinMat: M.humanSkin2, scale: 0.84, phase: 1.4, lookUp }));
      upd.push(buildVillager(scene, M, { pos: [-0.85, 0, -1.6], rotY: 0.25, clothMat: M.villager3, skinMat: M.humanSkin1, scale: 0.78, phase: 2.3, lookUp }));
    }
    if (cast.includes('cows')) {
      upd.push(buildCow(scene, M, [1.55, 0, -1.55], -0.85, 0.5));
      upd.push(buildCow(scene, M, [-1.85, 0, -1.9], 0.95, 2.1));
    }
    if (cast.includes('yashoda')) {
      upd.push(buildVillager(scene, M, { pos: [0.92, 0, -0.35], rotY: -0.78, clothMat: M.yashodaSaree, skinMat: M.humanSkin1, scale: 1.0, isYashoda: true, phase: 0.8, lookUp: false }));
    }

    if (env.rain) {
      const n = 280, r2 = rng(77), pos = new Float32Array(n * 3), base = [];
      for (let i = 0; i < n; i++) base.push({ x: (r2() - 0.5) * 12, y: r2() * 9, z: (r2() - 0.5) * 8 - 0.5, v: 6.5 + r2() * 4 });
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.16, map: GL, color: '#BCE6FF', transparent: true, opacity: 0.75, depthWrite: false, blending: THREE.AdditiveBlending }));
      pts.frustumCulled = false; scene.add(pts);
      const pa = g.attributes.position;
      upd.push((t) => {
        for (let i = 0; i < n; i++) {
          const b = base[i], y = 9 - ((b.y + b.v * t) % 9);
          let rx = b.x;
          if (Math.abs(rx) < 1.9 && y < 2.9 && lookUp) rx += (rx >= 0 ? 2.0 : -2.0);
          pa.setXYZ(i, rx - 0.18 * (9 - y) * 0.1, y, b.z);
        }
        pa.needsUpdate = true;
      });
    }
    if (env.fireflies) {
      const n = 140, r2 = rng(42), pos = new Float32Array(n * 3), base = [];
      for (let i = 0; i < n; i++) base.push({ x: (r2() - 0.5) * 9, y: 0.4 + r2() * 4.2, z: (r2() - 0.5) * 7 - 0.5, ph: r2() * 6.28, w: 0.5 + r2() * 0.9 });
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.22, map: GL, color: '#FFE066', transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending }));
      pts.frustumCulled = false; scene.add(pts);
      const pa = g.attributes.position;
      upd.push((t) => {
        for (let i = 0; i < n; i++) {
          const b = base[i];
          pa.setXYZ(i, b.x + Math.sin(t * b.w + b.ph) * 0.45, b.y + Math.cos(t * b.w * 0.8 + b.ph) * 0.35, b.z + Math.sin(t * 0.6 + b.ph) * 0.3);
        }
        pa.needsUpdate = true;
      });
    }
    if (env.notes) {
      const n = 75, r2 = rng(88), pos = new Float32Array(n * 3), cols = new Float32Array(n * 3), base = [];
      const pal = ['#FFD166', '#00E5FF', '#FF99C8'].map((c) => new THREE.Color(c));
      for (let i = 0; i < n; i++) {
        base.push({ a: r2() * 6.28, y: r2() * 3.5, v: 0.55 + r2() * 0.55 });
        const c = pal[i % pal.length]; cols.set([c.r, c.g, c.b], i * 3);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      g.setAttribute('color', new THREE.BufferAttribute(cols, 3));
      const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.24, map: GL, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
      pts.frustumCulled = false; scene.add(pts);
      const pa = g.attributes.position;
      upd.push((t) => {
        for (let i = 0; i < n; i++) {
          const b = base[i], prog = (b.y + b.v * t) % 3.5, ang = b.a + prog * 1.6, rad = 0.25 + prog * 0.55;
          pa.setXYZ(i, Math.cos(ang) * rad, 1.55 + prog * 0.75, Math.sin(ang) * rad);
        }
        pa.needsUpdate = true;
      });
    }
    if (env.cosmos) {
      const cg = new THREE.Group(); cg.position.set(0, 1.75, -1.6);
      const n = 420, r2 = rng(1080), pos = new Float32Array(n * 3), cols = new Float32Array(n * 3);
      const pal = ['#FFD166', '#80ED99', '#00D4FF', '#FF6B9D', '#C77DFF'].map((c) => new THREE.Color(c));
      for (let i = 0; i < n; i++) {
        const arm = i % 3, rad = 0.4 + Math.pow(r2(), 0.7) * 2.8;
        const ang = arm * (Math.PI * 2 / 3) + rad * 1.5 + (r2() - 0.5) * 0.5;
        pos[i * 3] = Math.cos(ang) * rad; pos[i * 3 + 1] = Math.sin(ang) * rad * 0.75; pos[i * 3 + 2] = (r2() - 0.5) * 0.5;
        const c = pal[i % pal.length]; cols.set([c.r, c.g, c.b], i * 3);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      g.setAttribute('color', new THREE.BufferAttribute(cols, 3));
      cg.add(new THREE.Points(g, new THREE.PointsMaterial({ size: 0.22, map: GL, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })));
      const pCols = ['#FFD166', '#00D4FF', '#FF6B9D'];
      const planets = pCols.map((col, idx) => {
        const p = new THREE.Mesh(new THREE.SphereGeometry(0.11 + idx * 0.03, 14, 10), new THREE.MeshBasicMaterial({ color: col }));
        cg.add(p); return { p, r: 1.2 + idx * 0.55, w: 0.65 - idx * 0.14, ph: idx * 2.1 };
      });
      scene.add(cg);
      upd.push((t) => {
        cg.rotation.z = t * 0.22;
        for (const pl of planets) pl.p.position.set(Math.cos(t * pl.w + pl.ph) * pl.r, Math.sin(t * pl.w + pl.ph) * pl.r * 0.75, 0.2);
      });
    }
    if (env.diyas) {
      const n = 14;
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2, rr = i % 2 ? 2.3 : 3.0, x = Math.cos(a) * rr, z = Math.sin(a) * rr - 0.3;
        const cup = new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 8, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2),
          new THREE.MeshStandardMaterial({ color: '#9E4B20', side: THREE.DoubleSide }));
        cup.position.set(x, 0.12, z); scene.add(cup);
        const fl = additive(GL, 0.48, '#FFD166', 1); fl.position.set(x, 0.28, z); scene.add(fl);
        const ph = rand() * 6;
        upd.push((t) => { const f = 0.42 + 0.1 * Math.sin(t * 9 + ph); fl.scale.set(f, f * 1.25, 1); });
      }
    }
    if (env.petals) {
      const n = 110, r2 = rng(33), pos = new Float32Array(n * 3), cols = new Float32Array(n * 3), base = [];
      const pal = ['#FF85A1', '#FFD166', '#FFF0F5'].map((c) => new THREE.Color(c));
      for (let i = 0; i < n; i++) {
        base.push({ x: (r2() - 0.5) * 8, z: (r2() - 0.5) * 6 - 0.5, y: r2() * 7, v: 0.45 + r2() * 0.45, ph: r2() * 6.28 });
        const c = pal[i % pal.length]; cols.set([c.r, c.g, c.b], i * 3);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      g.setAttribute('color', new THREE.BufferAttribute(cols, 3));
      const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.28, map: GL, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
      pts.frustumCulled = false; scene.add(pts);
      const pa = g.attributes.position;
      upd.push((t) => {
        for (let i = 0; i < n; i++) {
          const b = base[i], y = 7 - ((b.y + b.v * t) % 7);
          pa.setXYZ(i, b.x + Math.sin(t * 0.8 + b.ph) * 0.45, y, b.z + Math.cos(t * 0.6 + b.ph) * 0.3);
        }
        pa.needsUpdate = true;
      });
    }
    let halo = null;
    if (env.halo) {
      halo = new THREE.Group();
      const gm = () => new THREE.MeshBasicMaterial({ color: '#FFD166', transparent: true, opacity: 0.48, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
      for (const [r, tb] of [[1.0, 0.02], [1.28, 0.014], [1.5, 0.018]]) halo.add(new THREE.Mesh(new THREE.TorusGeometry(r, tb, 8, 84), gm()));
      for (let k = 0; k < 16; k++) {
        const a = (k / 16) * Math.PI * 2;
        const p = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.34, 6), gm());
        p.position.set(Math.cos(a) * 1.68, Math.sin(a) * 1.68, 0); p.rotation.z = a - Math.PI / 2; halo.add(p);
      }
      const gl = additive(GL, 5.6, '#FFB703', 0.45); gl.position.z = -0.1; halo.add(gl);
      halo.scale.setScalar(0.75); scene.add(halo);
    }
    return { upd, halo };
  }

  MX.template('three_krishna', {
    fluid: true,
    async preload() {
      if (!THREE) THREE = await import('/explainer/html/vendor/three.module.min.js');
    },
    init(g, p) {
      if (!THREE) throw new Error('three_krishna: three.js not loaded (MX.preload must run first)');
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
      const E = buildEnv(scene, p.env || {}, M, p.pose || 'flute');
      const model = buildKrishna(scene, M);
      const govardhan = (POSES[p.pose] || {}).govardhan ? buildGovardhan(scene) : null;
      const camera = new THREE.PerspectiveCamera(36, W / H, 0.1, 300);
      return { scene, model, govardhan, camera, E };
    },
    render(g, t, dur, p, st) {
      const c = g.ctx, W = c.canvas.width, H = c.canvas.height;
      const u = clamp(t / Math.max(dur, 0.01)), k = smooth(u);
      const speechAmt = g.speech ? g.speech(t) : 0;
      const cueBoost = (g.cues || []).reduce((mx, q) => Math.max(mx, g.cueFlash(q.id, t, 0.35)), 0);
      const openProg = g.cueProg ? Math.max(g.cueProg('open', t, 0.55), (p.env && p.env.cosmos) ? 0.65 : 0) : 0;
      applyPose(st.model, p.pose || 'flute', t, speechAmt, cueBoost, p, openProg);
      st.E.upd.forEach((f) => f(t));
      if (st.E.halo) {
        st.E.halo.position.set(0, p.haloY || 1.95, -0.85);
        st.E.halo.rotation.z = t * 0.25;
        st.E.halo.scale.setScalar(0.75 + cueBoost * 0.12);
      }
      if (st.govardhan) {
        const hp = new THREE.Vector3();
        (st.model.L.pinkyTip || st.model.L.hand).getWorldPosition(hp);
        st.govardhan.scale.setScalar(p.hillScale || 0.72);
        st.govardhan.position.set(hp.x, hp.y + 0.04, hp.z);
        st.govardhan.rotation.y = t * 0.18;
      }
      const cm = p.cam || { from: [-16, 8, 5.4, 1.35], to: [16, 10, 4.6, 1.45] };
      const az = lerp(cm.from[0], cm.to[0], k) * Math.PI / 180;
      const el = lerp(cm.from[1], cm.to[1], k) * Math.PI / 180;
      const d = lerp(cm.from[2], cm.to[2], k) * (p.zoom || 1.25) * (1 - cueBoost * 0.03);
      const ly = lerp(cm.from[3], cm.to[3], k);
      const tgt = new THREE.Vector3(0, ly, 0);
      st.camera.position.set(
        tgt.x + d * Math.sin(az) * Math.cos(el),
        tgt.y + d * Math.sin(el),
        tgt.z + d * Math.cos(az) * Math.cos(el)
      );
      st.camera.lookAt(tgt);
      R.render(st.scene, st.camera);
      c.drawImage(R.domElement, 0, 0, W, H);
      const { stage: S } = g;
      if (p.big) g.text(p.big, S.cx, 330, { size: 108, weight: 800, alpha: g.prog(t, 0.18, 0.75), glow: 22, maxWidth: W - 120 });
      if (p.sub) g.text(p.sub, S.cx, 440, { size: 46, weight: 700, alpha: g.prog(t, 0.45, 0.95), color: '#FFE9A8', maxWidth: W - 140 });
      if (p.credit) g.text(p.credit, S.x + S.w, S.y + S.h - 20, { size: 20, weight: 600, align: 'right', color: 'rgba(255,248,231,0.75)' });
    },
  });
})();
