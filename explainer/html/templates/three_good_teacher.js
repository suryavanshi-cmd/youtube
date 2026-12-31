/* three_good_teacher (V2 Cinema Diorama Engine) — 10x Fern x Hoog x Little Bit Better
 * stylized 3D architectural diorama storytelling engine for the "Good Teacher" channel.
 *
 * Visual Craft Upgrades (V2):
 *   - Real procedural Studio Softbox Environment Map (`PMREMGenerator`) so brushed gold,
 *     frosted glass, obsidian slate, and matte ceramic catch authentic cinematic reflections.
 *   - Sculpted, sleek, faceless Fern / Monument-Valley / Little-Bit-Better human figures
 *     (Lathe-sculpted tapered trench/blazer silhouettes, zero uncanny cartoon bug-eyes).
 *   - Architectural Floating Cutaway Dioramas for every stage (tiled cutaway plinths,
 *     architectural monolith skylines, glowing doorways, volumetric light shafts, brass
 *     fulcrum mechanism, cutaway ocean tank, glowing exponential ribbon curves).
 *   - Little Bit Better emotional color storytelling: cold desaturated slate/crimson traps
 *     shifting into warm radiant amber-gold & crystal-cyan clarity.
 *   - Telephoto cinematic framing (FOV 28) + editorial Vox/Little-Bit-Better leader-line
 *     callouts, animated data curves, and vignette/grain polish.
 *   - 100% deterministic pure function of time `t`: zero wall-clock calls, seeded PRNG only.
 */
(function () {
  'use strict';
  let THREE = null;
  let R = null;
  let ENV_DARK = null;
  let ENV_LIGHT = null;

  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const smooth = (u) => u * u * (3 - 2 * u);
  const outCubic = (u) => 1 - Math.pow(1 - clamp(u), 3);
  const outQuart = (u) => 1 - Math.pow(1 - clamp(u), 4);
  const rng = (seed) => () => {
    seed |= 0;
    seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };

  // Procedural studio softbox HDR-like PMREM environment (makes gold, glass & matte clay gleam!)
  function getStudioEnv(isLight) {
    if (isLight && ENV_LIGHT) return ENV_LIGHT;
    if (!isLight && ENV_DARK) return ENV_DARK;
    const pmrem = new THREE.PMREMGenerator(R);
    pmrem.compileEquirectangularShader();
    const envScene = new THREE.Scene();
    envScene.background = new THREE.Color(isLight ? '#EDE7DC' : '#0B1222');

    const panel = (col, inten, pos, rot, size) => {
      const m = new THREE.Mesh(
        new THREE.PlaneGeometry(size[0], size[1]),
        new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(inten), side: THREE.DoubleSide })
      );
      m.position.set(pos[0], pos[1], pos[2]);
      m.rotation.set(rot[0], rot[1], rot[2]);
      envScene.add(m);
    };
    // Overhead softbox, warm golden key panel, cool cyan rim panel, subtle floor bounce
    panel(isLight ? '#FFFDF8' : '#FFE8C2', isLight ? 2.4 : 3.2, [0, 8, 2], [Math.PI / 2, 0, 0], [12, 8]);
    panel('#FFB703', isLight ? 1.4 : 2.8, [-9, 4, 5], [0, Math.PI / 2.6, 0], [7, 7]);
    panel('#38BDF8', isLight ? 1.2 : 2.4, [9, 3, -5], [0, -Math.PI / 2.5, 0], [8, 6]);
    panel(isLight ? '#D6CFC2' : '#1E293B', 0.9, [0, -6, 0], [-Math.PI / 2, 0, 0], [16, 16]);

    const tex = pmrem.fromScene(envScene, 0.035).texture;
    pmrem.dispose();
    if (isLight) ENV_LIGHT = tex; else ENV_DARK = tex;
    return tex;
  }

  function radialGlowTex(inner, outer) {
    const c = document.createElement('canvas');
    c.width = c.height = 128;
    const x = c.getContext('2d');
    const g = x.createRadialGradient(64, 64, 2, 64, 64, 64);
    g.addColorStop(0, inner);
    g.addColorStop(1, outer);
    x.fillStyle = g;
    x.fillRect(0, 0, 128, 128);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  function backdropTex(cTop, cMid, cBot, glowHex, glowAlpha = 0.25) {
    const c = document.createElement('canvas');
    c.width = 256;
    c.height = 512;
    const x = c.getContext('2d');
    const g = x.createLinearGradient(0, 0, 0, 512);
    g.addColorStop(0, cTop);
    g.addColorStop(0.55, cMid);
    g.addColorStop(1, cBot);
    x.fillStyle = g;
    x.fillRect(0, 0, 256, 512);
    if (glowHex) {
      const rg = x.createRadialGradient(128, 220, 10, 128, 220, 185);
      rg.addColorStop(0, glowHex);
      rg.addColorStop(1, 'rgba(0,0,0,0)');
      x.globalAlpha = glowAlpha;
      x.fillStyle = rg;
      x.fillRect(0, 0, 256, 512);
    }
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  // Architectural blueprint / stone-tile floor texture (eliminates plastic flat floors!)
  function floorGridTex(bgHex, lineHex, accentHex) {
    const c = document.createElement('canvas');
    c.width = c.height = 512;
    const x = c.getContext('2d');
    x.fillStyle = bgHex;
    x.fillRect(0, 0, 512, 512);
    // Fine architectural grid
    x.strokeStyle = lineHex;
    x.lineWidth = 1.5;
    for (let i = 0; i <= 512; i += 32) {
      x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 512); x.stroke();
      x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke();
    }
    // Major structural grid lines
    x.strokeStyle = accentHex;
    x.lineWidth = 2.5;
    for (let i = 0; i <= 512; i += 128) {
      x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 512); x.stroke();
      x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke();
    }
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(3, 3);
    return tex;
  }

  function holoChartTex(title, metric, accent) {
    const c = document.createElement('canvas');
    c.width = 640;
    c.height = 400;
    const x = c.getContext('2d');
    const bg = x.createLinearGradient(0, 0, 640, 400);
    bg.addColorStop(0, '#0B1324');
    bg.addColorStop(1, '#12213C');
    x.fillStyle = bg;
    x.fillRect(0, 0, 640, 400);
    x.strokeStyle = 'rgba(148,163,184,0.14)';
    x.lineWidth = 1.5;
    for (let gx = 48; gx < 600; gx += 48) { x.beginPath(); x.moveTo(gx, 36); x.lineTo(gx, 344); x.stroke(); }
    for (let gy = 48; gy < 350; gy += 48) { x.beginPath(); x.moveTo(48, gy); x.lineTo(596, gy); x.stroke(); }
    // Area fill under exponential curve
    const area = x.createLinearGradient(0, 80, 0, 340);
    area.addColorStop(0, 'rgba(255,183,3,0.45)');
    area.addColorStop(1, 'rgba(255,183,3,0.0)');
    x.fillStyle = area;
    x.beginPath();
    x.moveTo(56, 336);
    for (let i = 0; i <= 44; i++) {
      const u = i / 44;
      x.lineTo(56 + u * 524, 336 - Math.pow(u, 2.9) * 244);
    }
    x.lineTo(580, 336);
    x.closePath();
    x.fill();
    // Linear grind dashed line
    x.setLineDash([12, 8]);
    x.strokeStyle = '#FF4D5A';
    x.lineWidth = 4;
    x.beginPath(); x.moveTo(56, 336); x.lineTo(580, 272); x.stroke();
    x.setLineDash([]);
    // Glowing exponential curve
    x.strokeStyle = accent || '#FFB703';
    x.lineWidth = 7;
    x.lineCap = 'round';
    x.beginPath();
    for (let i = 0; i <= 44; i++) {
      const u = i / 44;
      const px = 56 + u * 524, py = 336 - Math.pow(u, 2.9) * 244;
      if (i === 0) x.moveTo(px, py); else x.lineTo(px, py);
    }
    x.stroke();
    // Highlight endpoint dot
    x.fillStyle = '#FFFDF5';
    x.beginPath(); x.arc(580, 92, 10, 0, Math.PI * 2); x.fill();
    x.fillStyle = '#94A3B8';
    x.font = '700 26px Archivo, sans-serif';
    x.fillText(String(title || 'COMPOUNDING CURVE').slice(0, 22), 54, 68);
    x.fillStyle = accent || '#FFD166';
    x.font = '800 72px Archivo, sans-serif';
    x.fillText(String(metric || '37.7x').slice(0, 12), 54, 150);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  function makePalette(world) {
    const isLight = world === 'editorial';
    const std = (color, roughness = 0.45, metalness = 0.08, extra = {}) =>
      new THREE.MeshStandardMaterial(Object.assign({ color, roughness, metalness, envMapIntensity: 1.15 }, extra));

    const slabTex = floorGridTex(
      isLight ? '#EFE9DD' : '#11192B',
      isLight ? 'rgba(30,41,59,0.08)' : 'rgba(148,163,184,0.10)',
      isLight ? 'rgba(180,130,40,0.22)' : 'rgba(56,189,248,0.20)'
    );

    return {
      // Subtle graphic edge line (kept thin & refined — Fern/Arcane editorial look)
      ink: new THREE.MeshBasicMaterial({ color: isLight ? '#232836' : '#050811', side: THREE.BackSide }),
      // Architectural diorama slab & monolith materials
      slabTop: new THREE.MeshStandardMaterial({ map: slabTex, roughness: isLight ? 0.65 : 0.42, metalness: isLight ? 0.04 : 0.18, envMapIntensity: 1.0 }),
      slabSide: std(isLight ? '#D4CBB8' : '#0A101E', 0.72, 0.12),
      slabTrim: std(isLight ? '#B89B5E' : '#1E2D4A', 0.32, 0.68),
      monolith: std(isLight ? '#DDD5C5' : '#162036', 0.58, 0.12),
      monolithDark: std(isLight ? '#B5AC9B' : '#0D1424', 0.62, 0.15),
      // Sleek Sculpted Fern / Little-Bit-Better Architectural Figures (matte porcelain & tailored wool)
      figHead: std(isLight ? '#FFFFFF' : '#F1F5F9', 0.28, 0.05, { emissive: isLight ? '#222222' : '#1E293B', emissiveIntensity: 0.08 }),
      figCoatHero: std('#162646', 0.58, 0.06, { emissive: '#081226', emissiveIntensity: 0.14 }),
      figCoatMuted: std(isLight ? '#334155' : '#26324A', 0.62, 0.05),
      figScarf: std('#FFB703', 0.44, 0.15, { emissive: '#7A4700', emissiveIntensity: 0.28, side: THREE.DoubleSide }),
      figTrouser: std('#0F172A', 0.68, 0.04),
      figTieAccent: std('#38BDF8', 0.36, 0.2, { emissive: '#0284C7', emissiveIntensity: 0.35 }),
      // Signature semantic materials (Brushed Brass, Warning Crimson, Clarity Cyan, Emerald, Glass)
      gold: std('#F5B82E', 0.22, 0.90, { emissive: '#5C3800', emissiveIntensity: 0.18 }),
      goldGlow: std('#FFD166', 0.18, 0.85, { emissive: '#FFB703', emissiveIntensity: 0.95 }),
      cyan: std('#38BDF8', 0.16, 0.28, { emissive: '#0EA5E9', emissiveIntensity: 0.85 }),
      emerald: std('#22C55E', 0.24, 0.25, { emissive: '#15803D', emissiveIntensity: 0.55 }),
      crimson: std('#EF4444', 0.34, 0.14, { emissive: '#7F1D1D', emissiveIntensity: 0.45 }),
      crimsonGlow: std('#FF4D5A', 0.22, 0.18, { emissive: '#DC2626', emissiveIntensity: 1.25 }),
      obsidian: std('#111827', 0.32, 0.28),
      stone: std(isLight ? '#475569' : '#334155', 0.72, 0.06),
      glass: new THREE.MeshPhysicalMaterial({
        color: '#E0F2FE', roughness: 0.08, metalness: 0.05, transmission: 0.72, transparent: true, opacity: 0.48, ior: 1.45,
      }),
      water: new THREE.MeshPhysicalMaterial({
        color: '#0369A1', roughness: 0.12, metalness: 0.1, transparent: true, opacity: 0.54, side: THREE.DoubleSide,
      }),
      ice: std('#BAE6FD', 0.18, 0.12, { emissive: '#0284C7', emissiveIntensity: 0.35, transparent: true, opacity: 0.90 }),
      warmLamp: new THREE.MeshBasicMaterial({ color: '#FFE8A3', transparent: true, opacity: 0.12, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }),
      cyanBeam: new THREE.MeshBasicMaterial({ color: '#38BDF8', transparent: true, opacity: 0.10, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }),
    };
  }

  function mkHelpers(M) {
    const grp = (parent, pos = [0, 0, 0]) => {
      const g = new THREE.Group();
      g.position.set(pos[0], pos[1], pos[2]);
      parent.add(g);
      return g;
    };
    const mesh = (geo, mat, parent, pos = [0, 0, 0], rot = [0, 0, 0], scl = [1, 1, 1], outline = 0) => {
      const m = new THREE.Mesh(geo, mat);
      m.position.set(pos[0], pos[1], pos[2]);
      m.rotation.set(rot[0], rot[1], rot[2]);
      m.scale.set(scl[0], scl[1], scl[2]);
      m.castShadow = true;
      m.receiveShadow = true;
      parent.add(m);
      if (outline > 0) {
        const o = new THREE.Mesh(geo, M.ink);
        o.scale.setScalar(1 + outline);
        m.add(o);
      }
      return m;
    };
    const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
    const sph = (r, w = 24, h = 18) => new THREE.SphereGeometry(r, w, h);
    const cyl = (rt, rb, h, s = 24) => new THREE.CylinderGeometry(rt, rb, h, s);
    const cap = (len, r) => new THREE.CapsuleGeometry(r, Math.max(0.001, len - 2 * r), 10, 18);
    return { grp, mesh, box, sph, cyl, cap };
  }

  // ---------------------------------------------------------------- Floating Cutaway Architectural Diorama Plinth
  function buildDioramaPlinth(scene, M, w = 4.6, d = 3.8, h = 0.42) {
    const { grp, mesh, box } = mkHelpers(M);
    const root = grp(scene, [0, 0, 0]);
    // Multi-tier architectural cutaway island base (Fern / Monument Valley aesthetic)
    mesh(box(w, 0.08, d), M.slabTop, root, [0, -0.04, 0]);
    mesh(box(w + 0.06, 0.04, d + 0.06), M.slabTrim, root, [0, -0.09, 0]);
    mesh(box(w - 0.14, h, d - 0.14), M.slabSide, root, [0, -0.11 - h / 2, 0]);
    // Subtle corner architectural pilasters
    for (const sx of [-1, 1]) {
      for (const sz of [-1, 1]) {
        mesh(box(0.14, h + 0.06, 0.14), M.slabTrim, root, [sx * (w / 2 - 0.1), -0.08 - h / 2, sz * (d / 2 - 0.1)]);
      }
    }
    return root;
  }

  // Subtle defocused distant architectural skyline monoliths (gives rich cinematic depth!)
  function buildBgMonoliths(scene, M, seed = 7, count = 12, radius = 7.2) {
    const { grp, mesh, box } = mkHelpers(M);
    const r = rng(seed);
    const bg = grp(scene);
    for (let i = 0; i < count; i++) {
      const ang = -Math.PI * 0.85 + (i / Math.max(1, count - 1)) * Math.PI * 0.72 - Math.PI * 0.14;
      const dist = radius + r() * 3.5;
      const bw = 0.65 + r() * 1.1;
      const bh = 1.8 + r() * 4.4;
      const bd = 0.65 + r() * 1.1;
      const x = Math.cos(ang) * dist;
      const z = Math.sin(ang) * dist - 1.5;
      const m = mesh(box(bw, bh, bd), i % 3 === 0 ? M.monolithDark : M.monolith, bg, [x, bh / 2 - 1.4, z]);
      m.castShadow = false;
      // Tiny lit architectural window strip on occasional towers
      if (i % 4 === 1) {
        mesh(box(bw * 0.65, 0.06, 0.04), M.goldGlow, bg, [x, bh * 0.55 - 1.4, z + bd / 2 + 0.01]);
      }
    }
    return bg;
  }

  // ---------------------------------------------------------------- Sculpted Fern / Monument-Valley Architectural Human
  // Smooth tapered Lathe silhouette — NO uncanny cartoon eyes/noses/Lego gaps!
  function buildProfessorNova(parent, M, opts = {}) {
    const { grp, mesh, sph, cap, cyl } = mkHelpers(M);
    const hero = opts.hero !== false;
    const coatMat = hero ? M.figCoatHero : M.figCoatMuted;
    const root = grp(parent);
    const hips = grp(root, [0, 0.84, 0]);

    // Sleek sculpted legs
    const legs = {};
    for (const side of [-1, 1]) {
      const k = side < 0 ? 'L' : 'R';
      const hip = grp(hips, [side * 0.11, 0.0, 0]);
      mesh(cap(0.50, 0.068), M.figTrouser, hip, [0, -0.22, 0]);
      const knee = grp(hip, [0, -0.44, 0]);
      mesh(cap(0.44, 0.056), M.figTrouser, knee, [0, -0.20, 0]);
      mesh(sph(0.075, 16, 12), M.obsidian, knee, [0, -0.40, 0.05], [0, 0, 0], [0.85, 0.48, 1.45]);
      legs[k] = { hip, knee };
    }

    // Lathe-sculpted tailored blazer/trench silhouette (continuous smooth flow from waist to shoulders!)
    const spine = grp(hips, [0, 0.0, 0]);
    const coatPts = [
      new THREE.Vector2(0.01, -0.16),
      new THREE.Vector2(0.22, -0.16),
      new THREE.Vector2(0.19, 0.05),
      new THREE.Vector2(0.17, 0.24),
      new THREE.Vector2(0.24, 0.56),
      new THREE.Vector2(0.21, 0.67),
      new THREE.Vector2(0.09, 0.72),
    ];
    mesh(new THREE.LatheGeometry(coatPts, 28), coatMat, spine, [0, 0, 0], [0, 0, 0], [1.06, 1.0, 0.76], 0.014);

    // Subtle neck & sculpted sleek porcelain mannequin head (Fern / Little Bit Better elegance!)
    mesh(cyl(0.058, 0.072, 0.16, 18), M.figHead, spine, [0, 0.76, 0]);
    const head = grp(spine, [0, 0.96, 0.01]);
    mesh(sph(0.175, 32, 24), M.figHead, head, [0, 0, 0], [0, 0, 0], [0.88, 1.08, 0.94], 0.016);
    // Subtle minimalist golden brow/glasses silhouette accent ONLY on hero mentor
    if (hero) {
      mesh(new THREE.TorusGeometry(0.145, 0.036, 12, 32), M.figScarf, spine, [0, 0.69, 0.01], [Math.PI / 2 + 0.12, 0, 0]);
      // Flowing golden mentor scarf ribbon behind shoulder
      const scarfGeo = new THREE.PlaneGeometry(0.11, 0.62, 2, 10);
      scarfGeo.translate(0, -0.31, 0);
      const spa = scarfGeo.attributes.position;
      const scarfBase = new Float32Array(spa.array.length);
      for (let i = 0; i < spa.count; i++) {
        const u = -spa.getY(i) / 0.62;
        spa.setX(i, spa.getX(i) + 0.14 * u);
        spa.setZ(i, spa.getZ(i) - 0.16 * u);
        scarfBase[i * 3] = spa.getX(i); scarfBase[i * 3 + 1] = spa.getY(i); scarfBase[i * 3 + 2] = spa.getZ(i);
      }
      scarfGeo.computeVertexNormals();
      const scRoot = grp(spine, [0.13, 0.66, -0.05]);
      mesh(scarfGeo, M.figScarf, scRoot);
      const updateScarf = (t) => {
        for (let i = 0; i < spa.count; i++) {
          const u = clamp(-scarfBase[i * 3 + 1] / 0.62);
          spa.setXYZ(i, scarfBase[i * 3] + Math.cos(u * 3 - t * 2.4) * 0.035 * u, scarfBase[i * 3 + 1], scarfBase[i * 3 + 2] + Math.sin(u * 4 - t * 3.1) * 0.075 * u);
        }
        spa.needsUpdate = true; scarfGeo.computeVertexNormals();
      };
      // Sleek minimalist gold bridge visor bar on mentor head (iconic silhouette, zero uncanny eyes!)
      mesh(new THREE.BoxGeometry(0.24, 0.024, 0.045), M.goldGlow, head, [0, 0.03, 0.145]);
      root.userData.updateScarf = updateScarf;
    } else {
      // Minimalist cyan tie / lanyard accent on Learner
      mesh(new THREE.BoxGeometry(0.05, 0.24, 0.03), M.figTieAccent, spine, [0, 0.48, 0.16]);
      root.userData.updateScarf = () => {};
    }

    // Articulated sleek tapered arms
    const arms = {};
    for (const side of [-1, 1]) {
      const k = side < 0 ? 'L' : 'R';
      const sh = grp(spine, [side * 0.24, 0.59, 0]);
      mesh(cap(0.38, 0.052), coatMat, sh, [0, -0.17, 0]);
      const el = grp(sh, [0, -0.35, 0]);
      mesh(cap(0.34, 0.044), coatMat, el, [0, -0.15, 0]);
      const hand = grp(el, [0, -0.32, 0]);
      mesh(sph(0.048, 14, 10), M.figHead, hand);
      arms[k] = { sh, el, hand };
    }
    return { root, hips, spine, head, arms, legs, updateScarf: root.userData.updateScarf };
  }

  function buildLearner(parent, M) {
    return buildProfessorNova(parent, M, { hero: false });
  }

  // ---------------------------------------------------------------- Expressive Narrative Poses (Fern / Little Bit Better)
  function poseMentor(fig, mood, t, speechAmt, cueBoost) {
    fig.hips.position.y = 0.84 + Math.sin(t * 2.1) * 0.018;
    fig.spine.rotation.y = Math.sin(t * 0.85) * 0.08;
    fig.head.rotation.y = Math.sin(t * 1.2) * 0.12;
    fig.head.rotation.x = -0.04 + Math.sin(t * 1.8) * 0.04 + speechAmt * 0.06;
    if (mood === 'point') {
      fig.arms.R.sh.rotation.set(-0.92 - cueBoost * 0.18, 0.15, -0.32);
      fig.arms.R.el.rotation.set(-0.35, 0, 0);
      fig.arms.L.sh.rotation.set(-0.18, 0, 0.22);
      fig.arms.L.el.rotation.set(-0.55, 0, 0);
    } else if (mood === 'push') {
      // Straining forward pushing heavy boulder/monolith uphill (classic Little Bit Better metaphor!)
      fig.spine.rotation.x = 0.48 + Math.sin(t * 5.2) * 0.04;
      fig.head.rotation.x = -0.25;
      fig.arms.L.sh.rotation.set(-1.35, 0, 0.12);
      fig.arms.R.sh.rotation.set(-1.35, 0, -0.12);
      fig.arms.L.el.rotation.set(-0.25, 0, 0);
      fig.arms.R.el.rotation.set(-0.25, 0, 0);
      fig.legs.L.hip.rotation.x = -0.45 + Math.sin(t * 4.8) * 0.35;
      fig.legs.R.hip.rotation.x = 0.45 - Math.sin(t * 4.8) * 0.35;
      fig.legs.L.knee.rotation.x = 0.4;
      fig.legs.R.knee.rotation.x = 0.4;
    } else {
      fig.arms.R.sh.rotation.set(-0.48 + Math.sin(t * 2.4) * 0.14 - cueBoost * 0.15, 0.1, -0.22);
      fig.arms.R.el.rotation.set(-0.62, 0, 0);
      fig.arms.L.sh.rotation.set(-0.26 - Math.sin(t * 2.0) * 0.1, 0, 0.22);
      fig.arms.L.el.rotation.set(-0.48, 0, 0);
    }
    fig.updateScarf(t);
  }

  function poseClimb(fig, t) {
    const ph = t * 4.2;
    fig.hips.position.y = 0.84 + Math.abs(Math.sin(ph)) * 0.07;
    fig.spine.rotation.x = 0.16;
    fig.legs.L.hip.rotation.x = Math.sin(ph) * 0.55;
    fig.legs.R.hip.rotation.x = -Math.sin(ph) * 0.55;
    fig.legs.L.knee.rotation.x = Math.max(0, -Math.cos(ph)) * 0.6;
    fig.legs.R.knee.rotation.x = Math.max(0, Math.cos(ph)) * 0.6;
    fig.arms.L.sh.rotation.x = -Math.sin(ph) * 0.48;
    fig.arms.R.sh.rotation.x = Math.sin(ph) * 0.48;
    fig.arms.L.el.rotation.x = -0.65;
    fig.arms.R.el.rotation.x = -0.65;
  }

  // ---------------------------------------------------------------- Stage Builders (8 Fern x LittleBitBetter Dioramas)
  function buildStage(scene, stageName, params, M, glowTex) {
    const { grp, mesh, box, sph, cyl } = mkHelpers(M);
    const upd = [];
    const rand = rng(Number(params.seed || 42));
    const world = params.world || 'obsidian';
    const isLight = world === 'editorial';

    // Atmospheric backdrop + PMREM Studio Softbox reflections + depth fog
    scene.environment = getStudioEnv(isLight);
    scene.background = isLight
      ? backdropTex('#F7F3EA', '#EFE8D8', '#DFD5C2', '#FFFFFF', 0.45)
      : backdropTex('#050914', '#0B1528', '#060A14', '#1E3A5F', 0.38);
    scene.fog = new THREE.FogExp2(isLight ? '#EAE3D3' : '#070D1B', isLight ? 0.022 : 0.036);

    // Moody 3-point cinema lighting (strong warm/cool contrast, low fill for sculptural shadows!)
    scene.add(new THREE.HemisphereLight(isLight ? '#FFFDF8' : '#7DD3FC', isLight ? '#B8AE9B' : '#090F1E', isLight ? 0.85 : 0.35));
    const key = new THREE.DirectionalLight(isLight ? '#FFF7E8' : '#FFE4B5', isLight ? 1.85 : 2.6);
    key.position.set(-5.2, 8.4, 5.4);
    key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048);
    key.shadow.camera.near = 1;
    key.shadow.camera.far = 26;
    key.shadow.camera.left = -6; key.shadow.camera.right = 6;
    key.shadow.camera.top = 6; key.shadow.camera.bottom = -6;
    key.shadow.bias = -0.0004;
    scene.add(key);

    const rim = new THREE.DirectionalLight(isLight ? '#38BDF8' : '#FFB703', isLight ? 0.95 : 2.2);
    rim.position.set(4.5, 5.8, -6.2);
    scene.add(rim);

    const fill = new THREE.DirectionalLight('#38BDF8', isLight ? 0.35 : 0.65);
    fill.position.set(5.0, 2.5, 4.0);
    scene.add(fill);

    // Floating atmospheric dust motes
    const moteN = 110;
    const mPos = new Float32Array(moteN * 3);
    const mBase = [];
    for (let i = 0; i < moteN; i++) {
      mBase.push({ x: (rand() - 0.5) * 8.5, y: 0.2 + rand() * 5.0, z: (rand() - 0.5) * 7.5, ph: rand() * 6.28, spd: 0.18 + rand() * 0.35 });
    }
    const mGeo = new THREE.BufferGeometry();
    mGeo.setAttribute('position', new THREE.BufferAttribute(mPos, 3));
    const mPts = new THREE.Points(mGeo, new THREE.PointsMaterial({
      size: 0.095, map: glowTex, color: isLight ? '#B8860B' : '#FDE68A',
      transparent: true, opacity: isLight ? 0.38 : 0.62, depthWrite: false, blending: THREE.AdditiveBlending,
    }));
    mPts.frustumCulled = false;
    scene.add(mPts);
    const mpa = mGeo.attributes.position;
    upd.push((t) => {
      for (let i = 0; i < moteN; i++) {
        const b = mBase[i];
        mpa.setXYZ(i, b.x + Math.sin(t * b.spd + b.ph) * 0.28, ((b.y + t * b.spd * 0.28) % 5.0) + 0.2, b.z + Math.cos(t * b.spd + b.ph) * 0.22);
      }
      mpa.needsUpdate = true;
    });

    // Distant blurred architectural city monoliths for cinematic depth
    buildBgMonoliths(scene, M, Number(params.seed || 42), 14, 7.6);

    const callouts = [];

    if (stageName === 'hook_paradox') {
      // DIORAMA 1: "THE EFFORT TRAP" — Sisyphean uphill ramp diorama!
      // Sleek faceless worker straining to push a giant glowing crimson "HOURS" monolith uphill
      // while a radiant golden leverage portal glows behind them!
      buildDioramaPlinth(scene, M, 4.8, 3.6, 0.45);
      // Inclined obsidian grind ramp
      const ramp = grp(scene, [0, 0, 0]);
      mesh(box(3.8, 0.16, 1.85), M.obsidian, ramp, [0, 0.62, 0], [0, 0, 0.30]);
      // Side crimson LED rails along the ramp
      for (const sz of [-0.94, 0.94]) {
        mesh(box(3.82, 0.06, 0.05), M.crimsonGlow, ramp, [0, 0.72, sz], [0, 0, 0.30]);
      }
      // Support architectural pillars under the ramp
      mesh(box(0.28, 1.12, 1.65), M.monolithDark, ramp, [1.55, 0.56, 0]);
      mesh(box(0.24, 0.55, 1.65), M.monolithDark, ramp, [0.15, 0.27, 0]);

      // Sculpted Learner straining uphill pushing the giant heavy crimson-veined stone block
      const worker = buildLearner(scene, M);
      worker.root.position.set(-0.62, 0.44, 0);
      worker.root.rotation.y = Math.PI / 2;
      worker.root.scale.setScalar(0.82);

      // Giant heavy effort boulder/monolith + orbiting crimson tension rings
      const burden = grp(scene, [0.35, 1.28, 0]);
      const cube = mesh(box(1.06, 1.06, 1.06), M.stone, burden, [0, 0, 0], [0, 0, 0.30], [1, 1, 1], 0.015);
      mesh(box(1.10, 0.08, 1.10), M.crimsonGlow, burden, [0, 0, 0], [0, 0, 0.30]);
      mesh(box(0.08, 1.10, 1.10), M.crimsonGlow, burden, [0, 0, 0], [0, 0, 0.30]);

      // Distant warm golden leverage monolith/doorway glowing behind at top right (foreshadowing!)
      const gate = grp(scene, [1.65, 1.25, -1.05]);
      mesh(box(0.95, 1.65, 0.14), M.goldGlow, gate, [0, 0.82, 0]);
      mesh(new THREE.ConeGeometry(1.5, 4.2, 28, 1, true), M.warmLamp, scene, [1.65, 2.3, -1.05]);

      // Point light illuminating the trap vs golden hope
      const redPt = new THREE.PointLight('#FF4D5A', 4.5, 6);
      redPt.position.set(0.2, 1.8, 1.2);
      scene.add(redPt);
      const goldPt = new THREE.PointLight('#FFB703', 5.5, 7);
      goldPt.position.set(1.65, 2.2, -0.5);
      scene.add(goldPt);

      callouts.push({ label: 'LINEAR EFFORT', sub: 'CAPPED AT 24 HRS', worldPos: [0.35, 2.05, 0], side: 'left', color: '#FF4D5A' });
      callouts.push({ label: 'LEVERAGE', sub: 'INFINITE SCALE', worldPos: [1.65, 2.55, -0.95], side: 'right', color: '#FFB703' });

      upd.push((t, dur, speech, cueBoost) => {
        poseMentor(worker, 'push', t, speech, cueBoost);
        const strain = Math.sin(t * 5.2) * 0.035;
        burden.position.set(0.35 + strain, 1.28 + strain * 0.3, 0);
        cube.scale.setScalar(1 + cueBoost * 0.06);
        redPt.intensity = 4.2 + cueBoost * 3.5 + Math.sin(t * 7) * 0.5;
      });
    } else if (stageName === 'leverage_scale') {
      // DIORAMA 2: 10x LITTLE BIT BETTER EDITORIAL ARCHITECTURAL LEVERAGE FULCRUM
      // Clean warm alabaster cutaway platform, giant brushed-brass triangular fulcrum,
      // heavy matte-slate boulder stack ("80 HRS/WK") effortlessly lifted by a compact glowing
      // glass-and-gold leverage cube ("CODE · SYSTEMS"), with BOTH sculpted figures telling the story!
      buildDioramaPlinth(scene, M, 5.2, 3.4, 0.44);
      // Recessed dark architectural tray under the fulcrum
      mesh(box(3.8, 0.08, 1.65), M.obsidian, scene, [0, 0.04, 0]);
      // Sculpted brushed-brass architectural fulcrum pyramid
      mesh(new THREE.ConeGeometry(0.42, 1.02, 4), M.gold, scene, [0, 0.59, 0], [0, Math.PI / 4, 0], [1, 1, 1], 0.012);
      mesh(cyl(0.09, 0.09, 0.52, 20), M.goldGlow, scene, [0, 1.12, 0], [Math.PI / 2, 0, 0]);

      const beam = grp(scene, [0, 1.14, 0]);
      mesh(box(2.75, 0.11, 0.30), M.gold, beam, [0, 0, 0], [0, 0, 0], [1, 1, 1], 0.01);
      // Heavy stacked charcoal/crimson "HOURS" monolith blocks on left pan
      mesh(box(0.76, 0.10, 0.76), M.slabTrim, beam, [-1.06, 0.09, 0]);
      mesh(box(0.64, 0.64, 0.64), M.stone, beam, [-1.06, 0.46, 0], [0, 0.08, 0], [1, 1, 1], 0.014);
      mesh(box(0.68, 0.07, 0.68), M.crimsonGlow, beam, [-1.06, 0.46, 0], [0, 0.08, 0]);
      // Compact radiant glass & glowing cyan/gold "LEVERAGE" core on right pan
      mesh(box(0.72, 0.09, 0.72), M.slabTrim, beam, [1.06, 0.09, 0]);
      const levCore = mesh(new THREE.OctahedronGeometry(0.32, 0), M.cyan, beam, [1.06, 0.52, 0]);
      const levShell = mesh(box(0.58, 0.58, 0.58), M.glass, beam, [1.06, 0.52, 0]);
      const levRing = mesh(new THREE.TorusGeometry(0.46, 0.020, 12, 48), M.goldGlow, beam, [1.06, 0.52, 0]);

      // Two sculpted architectural figures flanking the scale (pure Little Bit Better storytelling!)
      const hero = buildProfessorNova(scene, M, { hero: true });
      hero.root.position.set(1.42, 0, -0.78);
      hero.root.rotation.y = -0.52;
      hero.root.scale.setScalar(0.74);

      const worker = buildLearner(scene, M);
      worker.root.position.set(-1.44, 0, -0.75);
      worker.root.rotation.y = 0.48;
      worker.root.scale.setScalar(0.74);

      callouts.push({ label: '80 HRS / WEEK', sub: 'HEAVY · LINEAR', worldPos: [-1.06, 1.92, 0], side: 'left', color: '#DC2626' });
      callouts.push({ label: 'LEVERAGE CORE', sub: 'CODE · MEDIA · CAPITAL', worldPos: [1.06, 1.72, 0], side: 'right', color: '#0284C7' });

      upd.push((t, dur, speech, cueBoost) => {
        poseMentor(hero, 'point', t, speech, cueBoost);
        poseMentor(worker, 'idle', t + 1.1, 0, 0);
        const u = outQuart(clamp(t / Math.max(1.2, dur * 0.62)));
        beam.rotation.z = lerp(0.24, -0.22, u) + Math.sin(t * 2.0) * 0.015;
        levCore.rotation.set(t * 1.1, t * 1.8, 0);
        levShell.rotation.y = -t * 0.6;
        levRing.rotation.set(t * 1.3, t * 0.9, 0);
        levCore.scale.setScalar(1 + cueBoost * 0.16);
      });
    } else if (stageName === 'compound_stairs') {
      // DIORAMA 3: MONUMENT-VALLEY EXPONENTIAL COMPOUNDING SKYLINE
      // Stepped illuminated obsidian-to-emerald-to-gold architectural monoliths rising toward
      // a backlit radiant golden doorway of freedom + glowing 3D exponential curve ribbon overhead!
      buildDioramaPlinth(scene, M, 5.2, 3.4, 0.44);
      const heights = [0.22, 0.36, 0.62, 1.08, 1.82, 2.86];
      const mats = [M.monolithDark, M.monolith, M.cyan, M.emerald, M.gold, M.goldGlow];
      const steps = [];
      for (let i = 0; i < heights.length; i++) {
        const x = -1.68 + i * 0.66;
        const p = mesh(box(0.56, heights[i], 1.25), mats[i], scene, [x, heights[i] / 2, 0], [0, 0, 0], [1, 1, 1], 0.01);
        // Subtle architectural top trim cap
        const capM = mesh(box(0.60, 0.045, 1.29), i >= 4 ? M.goldGlow : M.slabTrim, scene, [x, heights[i] + 0.02, 0]);
        steps.push({ p, capM, x, h: heights[i] });
      }
      // Radiant golden arch/portal at summit (Little Bit Better: stepping from shadow into golden light!)
      const topX = steps[5].x, topH = steps[5].h;
      const portal = grp(scene, [topX + 0.15, topH, -0.35]);
      mesh(box(0.62, 1.15, 0.08), M.goldGlow, portal, [0, 0.58, 0]);
      mesh(new THREE.ConeGeometry(1.15, 3.2, 24, 1, true), M.warmLamp, scene, [topX + 0.15, topH + 1.4, -0.35]);
      const sumPt = new THREE.PointLight('#FFB703', 6.5, 7.5);
      sumPt.position.set(topX, topH + 1.2, 0.6);
      scene.add(sumPt);

      // Sweeping 3D neon golden curve tube arcing over the stairs
      const curvePts = steps.map((s) => new THREE.Vector3(s.x, s.h + 0.45, 0.68));
      const tubeGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(curvePts), 48, 0.032, 10, false);
      mesh(tubeGeo, M.goldGlow, scene);

      // Sleek sculpted Seeker climbing up the compounding steps
      const seeker = buildLearner(scene, M);
      seeker.root.scale.setScalar(0.64);
      seeker.root.rotation.y = Math.PI / 2;

      callouts.push({ label: 'DAY 1–90', sub: 'LOOKS FLAT', worldPos: [-1.02, 0.95, 0.5], side: 'left', color: '#94A3B8' });
      callouts.push({ label: 'DAY 365 · 37.7x', sub: 'VERTICAL BREAKOUT', worldPos: [topX, topH + 1.15, 0.3], side: 'right', color: '#FFD166' });

      upd.push((t, dur, speech, cueBoost) => {
        poseClimb(seeker, t);
        const u = clamp(t / Math.max(1.5, dur * 0.85));
        for (let i = 0; i < steps.length; i++) {
          const g = outCubic(clamp((u * 1.45 - i * 0.10) / 0.32));
          const sc = Math.max(0.05, g);
          steps[i].p.scale.y = sc;
          steps[i].p.position.y = (steps[i].h * sc) / 2;
          steps[i].capM.position.y = steps[i].h * sc + 0.02;
        }
        const fIdx = u * (steps.length - 1);
        const i0 = Math.min(steps.length - 1, Math.floor(fIdx));
        const i1 = Math.min(steps.length - 1, i0 + 1);
        const fr = fIdx - i0;
        const sx = lerp(steps[i0].x, steps[i1].x, fr);
        const sy = lerp(steps[i0].h, steps[i1].h, fr) + Math.sin(fr * Math.PI) * 0.22;
        seeker.root.position.set(sx, sy, 0.18);
        sumPt.intensity = 6.0 + cueBoost * 4.0 + Math.sin(t * 4) * 0.8;
      });
    } else if (stageName === 'mind_vault') {
      // DIORAMA 4: THE DOPAMINE & FOCUS VAULT
      // Architectural circular neural observatory with glass dome, golden gyroscope rings,
      // orbiting crimson notification shards dispersing outward as calm cyan core expands!
      buildDioramaPlinth(scene, M, 4.6, 4.6, 0.44);
      const vault = grp(scene, [0, 1.55, 0]);
      const core = mesh(new THREE.IcosahedronGeometry(0.54, 1), M.cyan, vault);
      const dome = mesh(new THREE.IcosahedronGeometry(0.84, 2), M.glass, vault);
      const r1 = mesh(new THREE.TorusGeometry(1.12, 0.028, 12, 64), M.goldGlow, vault);
      const r2 = mesh(new THREE.TorusGeometry(1.38, 0.022, 12, 64), M.cyan, vault);
      const shards = [];
      for (let i = 0; i < 16; i++) {
        const a = (i / 16) * Math.PI * 2;
        const c = mesh(box(0.24, 0.36, 0.05), M.crimsonGlow, vault, [Math.cos(a) * 1.5, (rand() - 0.5) * 1.1, Math.sin(a) * 1.5]);
        shards.push({ c, a, y: (rand() - 0.5) * 1.1 });
      }
      const thinker = buildProfessorNova(scene, M, { hero: true });
      thinker.root.position.set(-1.55, 0, 0.55);
      thinker.root.rotation.y = 0.65;
      thinker.root.scale.setScalar(0.75);
      const cPt = new THREE.PointLight('#38BDF8', 5.5, 8);
      cPt.position.set(0, 1.55, 0.8);
      scene.add(cPt);

      callouts.push({ label: 'DOPAMINE NOISE', sub: 'CLEARS IN 10 MIN', worldPos: [1.35, 2.25, 0], side: 'right', color: '#FF4D5A' });
      callouts.push({ label: 'DEEP FLOW CORE', sub: 'BASELINE RESET', worldPos: [0, 1.55, 0], side: 'left', color: '#38BDF8' });

      upd.push((t, dur, speech, cueBoost) => {
        poseMentor(thinker, 'point', t, speech, cueBoost);
        const clear = outQuart(clamp((t - dur * 0.28) / (dur * 0.5)));
        core.rotation.set(t * 0.7, t * 1.1, 0);
        core.scale.setScalar(0.92 + clear * 0.25 + cueBoost * 0.14);
        dome.rotation.y = -t * 0.4;
        r1.rotation.set(t * 0.9, t * 0.6, 0);
        r2.rotation.set(-t * 0.5, t * 1.1, 0.7);
        for (const sh of shards) {
          const rad = lerp(1.45, 3.8, clear);
          sh.c.position.set(Math.cos(sh.a + t * 1.2) * rad, sh.y + Math.sin(t * 2 + sh.a) * 0.2, Math.sin(sh.a + t * 1.2) * rad);
          sh.c.scale.setScalar(Math.max(0.01, 1 - clear * 0.9));
        }
      });
    } else if (stageName === 'chalk_holo_board') {
      // DIORAMA 5: GLASS DATA OBSERVATORY WALL (Vox x Fern)
      buildDioramaPlinth(scene, M, 5.0, 3.4, 0.44);
      const boardGrp = grp(scene, [0.42, 1.55, -0.15]);
      const frame = mesh(box(2.75, 1.76, 0.10), M.obsidian, boardGrp, [0, 0, 0], [0, -0.18, 0]);
      mesh(box(2.82, 0.055, 0.13), M.goldGlow, frame, [0, 0.90, 0]);
      mesh(box(2.82, 0.055, 0.13), M.goldGlow, frame, [0, -0.90, 0]);
      const tex = holoChartTex(params.board_title || 'FLOW MULTIPLIER', params.board_metric || '5x OUTPUT', params.board_accent || '#38BDF8');
      const screen = new THREE.Mesh(new THREE.PlaneGeometry(2.62, 1.62), new THREE.MeshBasicMaterial({ map: tex }));
      screen.position.set(0, 0, 0.06);
      frame.add(screen);

      const hero = buildProfessorNova(scene, M, { hero: true });
      hero.root.position.set(-1.45, 0, 0.35);
      hero.root.rotation.y = 0.55;
      hero.root.scale.setScalar(0.84);
      mesh(new THREE.ConeGeometry(1.6, 4.4, 24, 1, true), M.cyanBeam, scene, [0.42, 2.2, -0.15]);

      upd.push((t, dur, speech, cueBoost) => {
        poseMentor(hero, 'point', t, speech, cueBoost);
        boardGrp.position.y = 1.55 + Math.sin(t * 1.5) * 0.04;
        frame.scale.setScalar(1 + cueBoost * 0.04);
      });
    } else if (stageName === 'treadmill_trap') {
      // DIORAMA 6: RECESSED NEON TREADMILL DIORAMA
      buildDioramaPlinth(scene, M, 4.6, 3.8, 0.44);
      const tm = grp(scene, [0.25, 0, 0]);
      mesh(box(1.5, 0.24, 2.6), M.obsidian, tm, [0, 0.12, 0]);
      const slats = [];
      for (let i = 0; i < 10; i++) {
        slats.push(mesh(box(1.26, 0.04, 0.13), i % 2 ? M.crimsonGlow : M.monolithDark, tm, [0, 0.25, -1.05 + i * 0.24]));
      }
      const runner = buildLearner(scene, M);
      runner.root.position.set(0.25, 0.27, -0.1);
      runner.root.scale.setScalar(0.82);
      const mentor = buildProfessorNova(scene, M, { hero: true });
      mentor.root.position.set(-1.48, 0, -0.35);
      mentor.root.rotation.y = 0.55;
      mentor.root.scale.setScalar(0.82);
      upd.push((t, dur, speech, cueBoost) => {
        poseMentor(mentor, 'point', t, speech, cueBoost);
        poseClimb(runner, t * 1.7);
        for (let i = 0; i < slats.length; i++) {
          slats[i].position.z = (((i * 0.24 - t * 2.2) % 2.4) + 2.4) % 2.4 - 1.2;
        }
      });
    } else if (stageName === 'iceberg_truth') {
      // DIORAMA 7: CUTAWAY OCEAN CROSS-SECTION TANK
      buildDioramaPlinth(scene, M, 4.8, 3.8, 0.36);
      const tank = grp(scene, [0, 0, 0]);
      mesh(box(3.6, 1.85, 2.4), M.water, tank, [0, 0.95, 0]);
      mesh(new THREE.ConeGeometry(0.68, 0.95, 6), M.figHead, tank, [0, 2.30, 0]);
      mesh(new THREE.ConeGeometry(1.52, 2.05, 7), M.ice, tank, [0, 0.98, 0], [Math.PI, 0.2, 0]);
      upd.push((t) => { tank.position.y = Math.sin(t * 1.5) * 0.04; });
    } else {
      // DIORAMA 8: MENTOR SPOTLIGHT — dramatic backlit architectural halo & volumetric beam
      buildDioramaPlinth(scene, M, 4.2, 4.2, 0.44);
      const hero = buildProfessorNova(scene, M, { hero: true });
      hero.root.position.set(0, 0, 0.1);
      const halo = mesh(new THREE.TorusGeometry(1.22, 0.028, 14, 72), M.goldGlow, scene, [0, 1.65, -0.75]);
      mesh(new THREE.ConeGeometry(2.0, 5.2, 32, 1, true), M.warmLamp, scene, [0, 2.6, 0.1]);
      upd.push((t, dur, speech, cueBoost) => {
        poseMentor(hero, 'idle', t, speech, cueBoost);
        halo.rotation.z = t * 0.25;
        halo.scale.setScalar(1 + cueBoost * 0.1);
      });
    }

    return { upd, callouts, isLight };
  }

  // Editorial Vox / Little Bit Better 2D Callout Leader-Lines projected from 3D anchors!
  function drawEditorialOverlay(c, W, H, st, t, p) {
    const isLight = st.isLight;
    const ink = isLight ? '#0F172A' : '#F8FAFC';

    // Subtle cinema vignette around edges
    const vig = c.createRadialGradient(W / 2, H / 2, W * 0.34, W / 2, H / 2, H * 0.68);
    vig.addColorStop(0, 'rgba(0,0,0,0)');
    vig.addColorStop(1, isLight ? 'rgba(40,32,20,0.18)' : 'rgba(2,5,14,0.52)');
    c.fillStyle = vig;
    c.fillRect(0, 0, W, H);

    // Subtle technical corner reticles (Fern / Hoog documentary signature)
    c.save();
    c.strokeStyle = isLight ? 'rgba(15,23,42,0.22)' : 'rgba(255,215,102,0.28)';
    c.lineWidth = 2;
    const m = 44, arm = 26;
    for (const [x, y, sx, sy] of [[m, m, 1, 1], [W - m, m, -1, 1], [m, H - m, 1, -1], [W - m, H - m, -1, -1]]) {
      c.beginPath(); c.moveTo(x + sx * arm, y); c.lineTo(x, y); c.lineTo(x, y + sy * arm); c.stroke();
    }
    c.restore();

    // Projected 3D-to-2D editorial callout cards with leader lines
    const reveal = outCubic(clamp((t - 0.32) / 0.55));
    if (reveal > 0.02 && st.stage.callouts && st.stage.callouts.length) {
      c.save();
      c.globalAlpha = reveal;
      for (const co of st.stage.callouts) {
        const v = new THREE.Vector3(co.worldPos[0], co.worldPos[1], co.worldPos[2]).project(st.camera);
        const sx = clamp((v.x * 0.5 + 0.5) * W, 110, W - 110);
        const sy = clamp((-v.y * 0.5 + 0.5) * H, 420, H - 460);
        const isLeft = co.side === 'left';
        const bx = isLeft ? 74 : W - 364;
        const by = clamp(sy - 135, 530, H - 560);
        const anchorX = isLeft ? bx + 286 : bx;
        const anchorY = by + 44;

        // Leader line & glowing target dot
        c.strokeStyle = co.color;
        c.lineWidth = 3;
        c.beginPath();
        c.moveTo(sx, sy);
        c.lineTo(sx, anchorY);
        c.lineTo(anchorX, anchorY);
        c.stroke();

        c.fillStyle = co.color;
        c.beginPath(); c.arc(sx, sy, 7, 0, Math.PI * 2); c.fill();
        c.strokeStyle = '#FFFFFF'; c.lineWidth = 2.5; c.stroke();

        // Frosted glass editorial card
        c.fillStyle = isLight ? 'rgba(255,252,245,0.92)' : 'rgba(10,18,34,0.86)';
        c.strokeStyle = co.color;
        c.lineWidth = 2;
        c.beginPath(); c.roundRect(bx, by, 290, 88, 12); c.fill(); c.stroke();

        c.fillStyle = co.color;
        c.font = '800 24px Archivo, sans-serif';
        c.textAlign = 'left';
        c.textBaseline = 'top';
        c.fillText(co.label, bx + 18, by + 16);

        c.fillStyle = isLight ? '#334155' : '#CBD5E1';
        c.font = '600 18px IBM Plex Mono, monospace';
        c.fillText(co.sub, bx + 18, by + 50);
      }
      c.restore();
    }

    // Optional chapter pill & bold title inside safe upper band (never collides with libass OST)
    if (p.badge) {
      const ba = outCubic(clamp((t - 0.08) / 0.4));
      c.save();
      c.globalAlpha = ba;
      const bw = 310, bh = 48, bx = W / 2 - bw / 2, by = 305;
      c.fillStyle = isLight ? '#0F172A' : 'rgba(255,183,3,0.95)';
      c.beginPath(); c.roundRect(bx, by, bw, bh, 24); c.fill();
      c.fillStyle = isLight ? '#FFD166' : '#080D18';
      c.font = '800 24px Archivo, sans-serif';
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillText(String(p.badge), W / 2, by + bh / 2 + 1);
      c.restore();
    }
    if (p.big) {
      const ta = outCubic(clamp((t - 0.14) / 0.45));
      c.save();
      c.globalAlpha = ta;
      c.fillStyle = ink;
      c.font = '800 76px Archivo, sans-serif';
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      if (!isLight) { c.shadowColor = 'rgba(0,0,0,0.65)'; c.shadowBlur = 18; }
      c.fillText(String(p.big), W / 2, 405, W - 140);
      c.restore();
    }
    if (p.sub) {
      const sa = outCubic(clamp((t - 0.28) / 0.45));
      c.save();
      c.globalAlpha = sa;
      c.fillStyle = isLight ? '#1E3A5F' : '#FFD166';
      c.font = '700 32px IBM Plex Mono, monospace';
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillText(String(p.sub), W / 2, 466, W - 160);
      c.restore();
    }
  }

  MX.template('three_good_teacher', {
    fluid: true,
    async preload() {
      if (!THREE) THREE = await import('/explainer/html/vendor/three.module.min.js');
    },
    init(g, p) {
      if (!THREE) throw new Error('three_good_teacher: three.js not loaded (MX.preload must run first)');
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
      const M = makePalette(p.world || 'obsidian');
      const glowTex = radialGlowTex('rgba(255,228,150,1)', 'rgba(255,183,3,0)');
      const stage = buildStage(scene, p.stage || 'mentor_spotlight', p, M, glowTex);
      // Telephoto miniature compression (FOV 28) — exact Fern / Hoog diorama camera feel!
      const camera = new THREE.PerspectiveCamera(28, W / H, 0.2, 120);
      return { scene, stage, camera, isLight: stage.isLight };
    },
    render(g, t, dur, p, st) {
      const c = g.ctx, W = c.canvas.width, H = c.canvas.height;
      const u = clamp(t / Math.max(0.01, dur));
      const k = smooth(u);
      const speechAmt = g.speech ? g.speech(t) : 0;
      const cueBoost = (g.cues || []).reduce((mx, q) => Math.max(mx, g.cueFlash(q.id, t, 0.34)), 0);

      for (const fn of st.stage.upd) fn(t, dur, speechAmt, cueBoost);

      // Telephoto portrait diorama framing + smooth drifting Fern orbit + opening whip-in
      const cm = p.cam || { from: [-22, 16, 7.6, 1.15], to: [14, 18, 6.8, 1.25] };
      const portraitScale = W < H ? 1.82 : 1.12;
      const whip = p.whip ? (1 - outQuart(clamp(t / 0.65))) * 2.4 : 0;
      const az = lerp(cm.from[0], cm.to[0], k) * Math.PI / 180;
      const el = lerp(cm.from[1], cm.to[1], k) * Math.PI / 180;
      const d = (lerp(cm.from[2], cm.to[2], k) * portraitScale + whip) * (p.zoom || 1.0) * (1 - cueBoost * 0.035);
      const ly = lerp(cm.from[3], cm.to[3], k);
      const tgt = new THREE.Vector3(0, ly, 0);
      st.camera.position.set(
        tgt.x + d * Math.sin(az) * Math.cos(el),
        tgt.y + d * Math.sin(el),
        tgt.z + d * Math.cos(az) * Math.cos(el)
      );
      st.camera.lookAt(tgt);
      if (p.dutch) st.camera.rotation.z += Number(p.dutch) * Math.PI / 180;

      R.render(st.scene, st.camera);
      c.drawImage(R.domElement, 0, 0, W, H);
      drawEditorialOverlay(c, W, H, st, t, p);
    },
  });
})();
