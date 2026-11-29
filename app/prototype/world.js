/* Cropwise World: the 3D "salt-land survey" version of the dashboard.
 * worldParams() turns one district's real figures + the engine result into a scene description (pure, tested in Node).
 * mountWorld() draws it with Three.js, which the page passes in. The scene is an illustration: tile shares follow
 * CSSRI 2017 areas and NASA POWER rain, the layout is generated, and nothing in it is a map.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.CropwiseWorld = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const N = 20;                                                    // tiles per side of the survey block
  const PLOT = 4;                                                  // plot size in tiles
  const PLOTS = [[5, 4], [11, 4], [5, 10], [8, 0]];               // top-left tile of crop plots 1-4
  const FALLOW = [11, 10];                                         // the fallow plot (crops not scored)
  const SITES = { lab: [1, 1], mandi: [17, 1], weather: [1, 14], office: [17, 14], drainage: [1, 8], research: [17, 8], hall: [9, 15] };  // 2x2 pads kept free for landmarks
  const KIND = { cotton: "cotton", wheat: "wheat", mustard: "mustard", forage_grass: "grass", salvadora: "tree", halophyte: "halophyte" };
  const MONSOON = ["JUN", "JUL", "AUG", "SEP"];
  const fmt = (n) => Math.round(n).toLocaleString("en-IN");

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function hash(s) {
    let h = 2166136261;
    for (const ch of s) { h ^= ch.codePointAt(0); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  // Smooth value noise on the tile grid, so crust and sodic ground form patches instead of salt-and-pepper.
  function noiseField(rand) {
    const G = 6, g = Array.from({ length: G * G }, rand);
    return (i, j) => {
      const x = i / (N - 1) * (G - 1), z = j / (N - 1) * (G - 1);
      const x0 = Math.min(G - 2, Math.floor(x)), z0 = Math.min(G - 2, Math.floor(z)), fx = x - x0, fz = z - z0;
      const v = (a, b) => g[b * G + a];
      return (v(x0, z0) * (1 - fx) + v(x0 + 1, z0) * fx) * (1 - fz) + (v(x0, z0 + 1) * (1 - fx) + v(x0 + 1, z0 + 1) * fx) * fz;
    };
  }

  // shortcut: copied from dashboard.template.html (tests/test_world.py checks they agree); move to a shared file if a third page needs them.
  // Starting soil type from the district's CSSRI split: one type >= 60% of the area, else "not sure" (mixed).
  const defaultSoil = (d) => (d.sodic_ha >= 0.6 * d.total_ha ? "sodic" : d.saline_ha >= 0.6 * d.total_ha ? "saline" : "unknown");
  // FAO season water need vs rain that can fall in the crop's season at the district HQ (NASA POWER).
  function waterCheck(c, d) {
    if (c.water_low_mm == null || !d.climate) return null;
    const year = d.climate.annual.rain_mm, mon = MONSOON.reduce((a, m) => a + d.climate.months[m].rain_mm, 0);
    const rabi = (c.season || "").includes("rabi") && !(c.season || "").includes("kharif");
    const avail = rabi ? year - mon : year;
    return { short: avail < c.water_low_mm, avail, need: `${fmt(c.water_low_mm)}–${fmt(c.water_high_mm)} mm`,
      text: `Needs ${fmt(c.water_low_mm)}–${fmt(c.water_high_mm)} mm of water per season (FAO). ${rabi
        ? `As a rabi crop it gets only the ${fmt(avail)} mm of rain falling outside Jun–Sep at ${d.hq_town}`
        : `All of ${d.hq_town}'s yearly rain is ${fmt(year)} mm (${Math.round(mon / year * 100)}% in Jun–Sep)`}${avail < c.water_low_mm ? ", so rain alone cannot meet it: plan irrigation." : "; enough only if it falls when the crop needs it."}` };
  }

  // d: a district from the bundle; rec: CropwiseEngine.recommend() for it; maxTotal: largest district total_ha.
  function worldParams(d, rec, maxTotal) {
    const seed = hash(d.district_old_unit), rand = mulberry32(seed);
    const crust = noiseField(rand), sodicNoise = noiseField(rand);
    const at = (i, j) => j * N + i, tiles = new Array(N * N).fill("soil");
    const fill = (i0, j0, w, h, type) => { for (let j = j0; j < j0 + h; j++) for (let i = i0; i < i0 + w; i++) tiles[at(i, j)] = type; };

    const coastal = d.coastal === "yes";
    if (coastal) for (let i = 0; i < N; i++) { const depth = rand() < 0.5 ? 3 : 2; for (let j = N - depth; j < N; j++) tiles[at(i, j)] = "sea"; }

    const ranked = rec.ranked.slice(0, PLOTS.length), best = Math.max(1, ...ranked.map((r) => r.sim.p50_rs_ha));
    const plots = ranked.map((r, k) => ({
      id: r.crop_id, rank: k + 1, crop: r.crop, variety: r.variety, kind: KIND[r.commodity] || "generic",
      x: PLOTS[k][0], z: PLOTS[k][1], size: PLOT, height: (r.rel_yield_low + r.rel_yield_high) / 2,
      tint: Math.max(0, r.sim.p50_rs_ha) / best, loss: r.sim.prob_loss >= 0.1, estimate: r.evidence_grade === "E",
    }));
    const fallow = rec.dropped.length ? { id: "fallow", x: FALLOW[0], z: FALLOW[1], size: PLOT, count: rec.dropped.length } : null;
    plots.forEach((p) => fill(p.x, p.z, PLOT, PLOT, "plot"));
    if (fallow) fill(fallow.x, fallow.z, PLOT, PLOT, "fallow");
    Object.values(SITES).forEach(([i, j]) => fill(i, j, 2, 2, "site"));

    // Crust covers more of the block in districts with more salt-affected land (Kachchh, the largest, ~90%).
    const coverage = 0.3 + 0.6 * Math.sqrt(d.total_ha / maxTotal);
    const salineShare = d.total_ha ? d.saline_ha / d.total_ha : 0, sodicShare = 1 - salineShare;
    const land = [];
    tiles.forEach((t, k) => { if (t === "soil") land.push(k); });
    const score = (f) => (k) => f(k % N, Math.floor(k / N)) + rand() * 0.12;
    const byCrust = land.map((k) => [k, score(crust)(k)]).sort((a, b) => b[1] - a[1]).map((x) => x[0]);
    const affected = byCrust.slice(0, Math.round(coverage * land.length));
    const bySodic = affected.map((k) => [k, score(sodicNoise)(k)]).sort((a, b) => a[1] - b[1]).map((x) => x[0]);
    const nSodic = Math.round(sodicShare * affected.length);
    bySodic.forEach((k, idx) => { tiles[k] = idx < nSodic ? "sodic" : "salt"; });

    const rain = d.climate ? d.climate.annual.rain_mm : 0;
    const ponds = rain >= 1500 ? 3 : rain >= 1000 ? 2 : rain >= 700 ? 1 : 0;
    const low = land.filter((k) => tiles[k] === "soil").concat(byCrust.slice().reverse().filter((k) => tiles[k] !== "soil"));
    low.slice(0, ponds).forEach((k) => { tiles[k] = "pond"; });

    const counts = {};
    tiles.forEach((t) => { counts[t] = (counts[t] || 0) + 1; });
    return {
      n: N, seed, tiles, counts, coastal, coverage, salineShare, sodicShare, ponds,
      green: Math.min(1, Math.max(0, (rain - 400) / 1600)), rain,
      plots, fallow, sites: SITES, saltBand: 0.12 + 0.55 * salineShare * coverage,
    };
  }

  /* ---------- Three.js scene (browser only) ---------- */
  function mountWorld(canvas, labelLayer, THREE, OrbitControls, opts) {
    const P = opts.palette, reduce = !!opts.reducedMotion;
    const small = Math.min(innerWidth, innerHeight) < 600;
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.AgXToneMapping ?? THREE.ACESFilmicToneMapping;   // AgX = Blender's default view transform
    renderer.toneMappingExposure = 1.0;
    const A = opts.addons || {};

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(P.haze);
    scene.fog = new THREE.Fog(P.haze, 45, 110);
    const camera = new THREE.PerspectiveCamera(30, 1, 0.5, 220);
    const HOME = new THREE.Vector3(21, 19, 25);
    camera.position.copy(HOME);

    // Post chain (desktop only): ambient occlusion in creases, then a slight tilt-shift so the block reads as a miniature.
    let composer = null, tiltH = null, tiltV = null;
    if (!small && A.EffectComposer && A.RenderPass && A.SSAOPass && A.OutputPass) {
      composer = new A.EffectComposer(renderer);
      composer.addPass(new A.RenderPass(scene, camera));
      const ssao = new A.SSAOPass(scene, camera, 1, 1);
      Object.assign(ssao, { kernelRadius: 0.55, minDistance: 0.0004, maxDistance: 0.012 });
      const seen = new Map();   // overlays (crust, clouds, water, hit boxes) stay out of the AO depth pass
      ssao.overrideVisibility = () => scene.traverse((o) => { seen.set(o, o.visible); if (o.isPoints || o.isLine || o.userData.noAO) o.visible = false; });
      ssao.restoreVisibility = () => { seen.forEach((v, o) => (o.visible = v)); seen.clear(); };
      const ssaoSize = ssao.setSize.bind(ssao); ssao.setSize = (w, h) => ssaoSize(Math.ceil(w / 2), Math.ceil(h / 2));   // AO at half resolution: soft anyway, 4x cheaper
      composer.addPass(ssao);
      if (A.ShaderPass && A.HTilt && A.VTilt) { tiltH = new A.ShaderPass(A.HTilt); tiltV = new A.ShaderPass(A.VTilt); tiltH.uniforms.r.value = tiltV.uniforms.r.value = 0.5; composer.addPass(tiltH); composer.addPass(tiltV); }
      composer.addPass(new A.OutputPass());
      canvas.dataset.post = "on";
    }

    const controls = new OrbitControls(camera, canvas);
    controls.enableDamping = !reduce;
    controls.dampingFactor = 0.09;
    controls.mouseButtons = { LEFT: THREE.MOUSE.PAN, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.ROTATE };
    controls.touches = { ONE: THREE.TOUCH.PAN, TWO: THREE.TOUCH.DOLLY_ROTATE };
    controls.screenSpacePanning = false;
    controls.minDistance = 9; controls.maxDistance = 62;
    controls.minPolarAngle = 0.3; controls.maxPolarAngle = 1.22;

    // Low winter-morning sun: long soft shadows across the crust.
    scene.add(new THREE.HemisphereLight(P.sky, P.ground, 1.25));
    const sun = new THREE.DirectionalLight(P.sun, 2.7);
    sun.position.set(-17, 10, 8);
    sun.castShadow = true;
    Object.assign(sun.shadow.camera, { left: -17, right: 17, top: 17, bottom: -17, near: 1, far: 70 });
    sun.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048);
    sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
    scene.add(sun);

    const ring = new THREE.Mesh(new THREE.RingGeometry(3.02, 3.2, 4, 1, Math.PI / 4), new THREE.MeshBasicMaterial({ color: P.accent, transparent: true, opacity: 0.95, depthWrite: false }));
    ring.rotation.x = -Math.PI / 2; ring.visible = false; ring.renderOrder = 2;
    scene.add(ring);

    let curSeason = "any", group = null, owned = [], labels = [], pickables = [], centers = {}, raf = 0, anims = [];
    const keep = (x) => (owned.push(x), x);
    const mat = (color, extra) => keep(new THREE.MeshStandardMaterial(Object.assign({ color, roughness: 0.93, metalness: 0, flatShading: true }, extra)));
    const v3 = new THREE.Vector3(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), s3 = new THREE.Vector3(), col = new THREE.Color(), eu = new THREE.Euler();
    // Wind: each plant leans with its height above ground, phase from its position, so a field ripples instead of moving as one.
    const wind = { value: 0 };
    const swayMat = (color, extra) => {
      const m = mat(color, extra);
      m.onBeforeCompile = (sh) => {
        sh.uniforms.uWind = wind;
        sh.vertexShader = "uniform float uWind;\n" + sh.vertexShader.replace("#include <project_vertex>", `
          vec4 mvPosition = vec4(transformed, 1.0);
          #ifdef USE_INSTANCING
            mvPosition = instanceMatrix * mvPosition;
            float ph = instanceMatrix[3].x * 1.7 + instanceMatrix[3].z * 1.3;
          #else
            float ph = 0.0;
          #endif
          float hgt = max(mvPosition.y, 0.0);
          mvPosition.x += sin(uWind * 1.7 + ph) * 0.06 * hgt;
          mvPosition.z += cos(uWind * 1.2 + ph * 0.8) * 0.04 * hgt;
          mvPosition = modelViewMatrix * mvPosition;
          gl_Position = projectionMatrix * mvPosition;`);
      };
      m.customProgramCacheKey = () => "sway";
      return m;
    };

    function clear() {
      if (group) scene.remove(group);
      owned.forEach((x) => x.dispose());
      owned = []; pickables = []; centers = {};
      labels.forEach((l) => l.el.remove()); labels = [];
    }

    // Tags show one line; the second line opens on hover (tag or object) and stays open on the focused one.
    let hoverId = null, focusId = null;
    function openTags() { labels.forEach((l) => l.el.classList.toggle("open", l.id != null && (l.id === hoverId || l.id === focusId))); }
    function setHover(id) { if (id !== hoverId) { hoverId = id; openTags(); } }
    function label(text, sub, pos, cls, id) {
      const el = document.createElement("div");
      el.className = "stake " + (cls || "");
      const tag = () => el.querySelector(".tag");
      el.innerHTML = `<span class="tag"><b></b>${sub ? "<i></i>" : ""}</span>`;
      el.querySelector("b").textContent = text;
      if (sub) el.querySelector("i").textContent = sub;
      tag().onmouseenter = () => (id == null ? el.classList.add("open") : setHover(id));
      tag().onmouseleave = () => (id == null ? el.classList.remove("open") : setHover(null));
      if (id != null) tag().onclick = () => opts.onPick(id);
      labelLayer.appendChild(el);
      labels.push({ el, pos: pos.clone(), id });
    }

    // One instanced mesh per shape; place(i) returns [x, y, z, sx, sy, sz, rotY, colorOrNull].
    function instanced(geo, material, count, place, castShadow) {
      const mesh = new THREE.InstancedMesh(keep(geo), material, count);
      for (let i = 0; i < count; i++) {
        const [x, y, z, sx, sy, sz, ry, c, rx, rz] = place(i);
        q.setFromEuler(eu.set(rx || 0, ry || 0, rz || 0));
        mesh.setMatrixAt(i, m4.compose(v3.set(x, y, z), q, s3.set(sx, sy, sz)));
        if (c) mesh.setColorAt(i, c);
      }
      mesh.castShadow = !!castShadow; mesh.receiveShadow = true;
      group.add(mesh);
      return mesh;
    }

    function cropGroup(pl, cx, cz, rand) {
      const g = new THREE.Group(), s = Math.max(0.14, pl.height), add = (mesh) => { group.remove(mesh); g.add(mesh); };
      const leaf = col.set(P.cropLow).lerp(new THREE.Color(P.crop), 0.35 + 0.65 * pl.tint).clone();
      const grid = (n, margin) => { const step = (pl.size - 2 * margin) / (n - 1); return (i) => [cx - pl.size / 2 + margin + (i % n) * step, cz - pl.size / 2 + margin + Math.floor(i / n) * step]; };
      // Hand-sown look: each plant gets its own offset, size (mean 1, so height still encodes yield) and lean.
      const sow = (n, margin, j) => { const at = grid(n, margin); return Array.from({ length: n * n }, (_, i) => { const [x, z] = at(i);
        return { x: x + (rand() - 0.5) * j, z: z + (rand() - 0.5) * j, v: 0.85 + rand() * 0.3, rx: (rand() - 0.5) * 0.22, rz: (rand() - 0.5) * 0.22, ry: rand() * 6 }; }); };
      if (pl.kind === "cotton") {
        const pt = sow(6, 0.45, 0.22);
        add(instanced(new THREE.IcosahedronGeometry(0.24, 0), swayMat(leaf), 36, (i) => { const p = pt[i]; return [p.x, 0.26 * s * p.v, p.z, p.v, 1.25 * s * p.v, p.v, p.ry, null, p.rx, p.rz]; }, true));
        add(instanced(new THREE.IcosahedronGeometry(0.065, 0), swayMat(P.boll, { roughness: 0.8 }), 36 * 3, (i) => { const p = pt[Math.floor(i / 3)]; const a = (i % 3) * 2.1 + rand(); return [p.x + Math.cos(a) * 0.14 * p.v, (0.5 * s + rand() * 0.08) * p.v, p.z + Math.sin(a) * 0.14 * p.v, 1, 1, 1, 0]; }, true));
      } else if (pl.kind === "wheat") {
        const pt = sow(13, 0.3, 0.1), ear = col.set(P.wheat).lerp(leaf, { rabi: 0.12, kharif: 0.75 }[curSeason] ?? 0.35).clone();  // gold in rabi
        add(instanced(new THREE.ConeGeometry(0.05, 0.62, 4), swayMat(ear), 169, (i) => { const p = pt[i]; return [p.x, 0.31 * s * p.v, p.z, 1, s * p.v, 1, p.ry, null, p.rx, p.rz]; }, true));
      } else if (pl.kind === "mustard") {                      // upright stems topped with yellow flower heads
        const pt = sow(9, 0.35, 0.16);
        add(instanced(new THREE.ConeGeometry(0.07, 0.55, 5), swayMat(leaf), 81, (i) => { const p = pt[i]; return [p.x, 0.275 * s * p.v, p.z, 1, s * p.v, 1, p.ry]; }, true));
        add(instanced(new THREE.IcosahedronGeometry(0.085, 0), swayMat(P.flower), 81, (i) => { const p = pt[i]; return [p.x, 0.56 * s * p.v, p.z, p.v, p.v, p.v, 0]; }, true));
      } else if (pl.kind === "grass") {
        const pt = sow(8, 0.35, 0.2);
        add(instanced(new THREE.ConeGeometry(0.14, 0.42, 5), swayMat(leaf), 64, (i) => { const p = pt[i]; return [p.x, 0.21 * s * p.v, p.z, p.v, s * p.v, p.v, p.ry, null, p.rx, p.rz]; }, true));
      } else if (pl.kind === "tree") {
        const at = grid(2, 1);
        add(instanced(new THREE.CylinderGeometry(0.07, 0.1, 0.7, 5), mat(P.bark), 4, (i) => { const [x, z] = at(i); return [x, 0.35 * s, z, 1, s, 1, 0]; }, true));
        add(instanced(new THREE.IcosahedronGeometry(0.62, 0), swayMat(leaf), 4, (i) => { const [x, z] = at(i); return [x, 0.95 * s, z, 1, 0.7 * s, 1, rand() * 6]; }, true));
      } else if (pl.kind === "halophyte") {
        const pt = sow(6, 0.45, 0.2);
        add(instanced(new THREE.CylinderGeometry(0.24, 0.3, 0.1, 6), mat(P.suaeda), 36, (i) => { const p = pt[i]; return [p.x, 0.05 * s * p.v, p.z, p.v, s * p.v, p.v, p.ry]; }, true));
      } else {
        const at = grid(5, 0.5);
        add(instanced(new THREE.BoxGeometry(0.3, 0.4, 0.3), mat(leaf), 25, (i) => { const [x, z] = at(i); return [x, 0.2 * s, z, 1, s, 1, 0]; }, true));
      }
      return g;
    }

    // Landmarks: small models built in code, each standing on its 2x2 pad.
    function part(g, geo, color, x, y, z, ry) {
      const m = new THREE.Mesh(keep(geo), typeof color === "object" && color.isMaterial ? color : mat(color));
      m.position.set(x, y, z); if (ry) m.rotation.y = ry; m.castShadow = m.receiveShadow = true; g.add(m); return m;
    }
    const p_sites = new Set(Object.keys(SITES));
    // Bevelled boxes: a small rounded edge catches a highlight the way a modelled edge does.
    const BOX = (w, h, d) => (A.RoundedBoxGeometry ? new A.RoundedBoxGeometry(w, h, d, 2, Math.min(0.05, Math.min(w, h, d) * 0.3)) : new THREE.BoxGeometry(w, h, d)), CYL = (r, h, n) => new THREE.CylinderGeometry(r, r, h, n || 8);
    const LANDMARKS = {
      lab: ["Soil lab", "salinity test · inputs", (g) => {          // soil-testing lab with an EC probe outside
        part(g, BOX(1.3, 0.8, 1.1), P.wall, 0, 0.4, 0); part(g, BOX(1.46, 0.08, 1.26), P.vertisol, 0, 0.84, 0);
        part(g, BOX(0.3, 0.5, 0.03), P.accent, -0.25, 0.25, 0.56); part(g, BOX(0.36, 0.22, 0.03), P.glass, 0.3, 0.5, 0.56);
        part(g, CYL(0.025, 1.15, 5), P.metal, 0.82, 0.58, 0.45); part(g, CYL(0.16, 0.05, 16), P.wall, 0.82, 1.18, 0.45).rotation.x = Math.PI / 2;
      }],
      mandi: ["Mandi", "market prices · costs", (g) => {             // open market shed with cotton bales and wheat sacks
        [[-0.7, -0.5], [0.7, -0.5], [-0.7, 0.5], [0.7, 0.5]].forEach(([x, z]) => part(g, CYL(0.05, 0.9, 6), P.metal, x, 0.45, z));
        const roof = part(g, new THREE.CylinderGeometry(0.78, 0.78, 1.7, 3), P.roof, 0, 1.12, 0); roof.rotation.z = Math.PI / 2; roof.scale.set(1, 1, 1.45);
        [[-0.4, 0], [0, 0], [-0.2, 0.0]].forEach(([x], k) => part(g, BOX(0.36, 0.26, 0.5), P.boll, x, 0.13 + (k === 2 ? 0.26 : 0), -0.1));
        [0.35, 0.6].forEach((x) => part(g, CYL(0.13, 0.36, 7), P.sack, x, 0.18, 0.15));
      }],
      weather: ["Weather station", "NASA POWER climate", (g) => {    // Stevenson screen, rain gauge and wind mast
        [[-0.2, -0.15], [0.2, -0.15], [-0.2, 0.15], [0.2, 0.15]].forEach(([x, z]) => part(g, CYL(0.025, 0.6, 5), P.metal, x - 0.2, 0.3, z));
        part(g, BOX(0.56, 0.46, 0.44), P.wall, -0.2, 0.83, 0); part(g, BOX(0.62, 0.05, 0.5), P.wall, -0.2, 1.08, 0);
        part(g, CYL(0.1, 0.36, 12), P.metal, 0.5, 0.18, 0.35);
        part(g, CYL(0.025, 1.7, 5), P.metal, 0.55, 0.85, -0.4);
        [0, 2.1, 4.2].forEach((a) => part(g, new THREE.SphereGeometry(0.06, 6, 4), P.wall, 0.55 + Math.cos(a) * 0.16, 1.72, -0.4 + Math.sin(a) * 0.16));
      }],
      office: ["District office", "area · share · split", (g) => {   // two-storey block with a porch
        part(g, BOX(1.6, 1.05, 1.1), P.office, 0, 0.525, -0.1); part(g, BOX(1.72, 0.08, 1.22), P.vertisol, 0, 1.09, -0.1);
        [0.32, 0.75].forEach((y) => [-0.55, -0.2, 0.2, 0.55].forEach((x) => part(g, BOX(0.18, 0.2, 0.02), P.glass, x, y, 0.46)));
        [-0.5, -0.17, 0.17, 0.5].forEach((x) => part(g, CYL(0.04, 0.5, 6), P.wall, x, 0.25, 0.72));
        part(g, BOX(1.3, 0.06, 0.42), P.wall, 0, 0.52, 0.62);
      }],
      drainage: ["Drainage works", "subsurface drains · cost", (g) => {   // sump, outlet pipe and a pump on the field edge
        part(g, BOX(0.9, 0.35, 0.9), P.concrete, 0, 0.175, 0);
        part(g, BOX(0.7, 0.04, 0.7), P.water, 0, 0.33, 0);
        const pipe = part(g, CYL(0.09, 1.3, 10), P.metal, 0.55, 0.2, 0.55); pipe.rotation.z = Math.PI / 2; pipe.rotation.y = Math.PI / 4;
        part(g, BOX(0.32, 0.3, 0.26), P.accent, -0.55, 0.15, 0.5); part(g, CYL(0.03, 0.6, 5), P.metal, -0.55, 0.55, 0.5);
      }],
      research: ["Research station", "trials · back-test", (g) => {     // small station with a glasshouse and trial strips
        part(g, BOX(0.9, 0.7, 0.8), P.wall, -0.35, 0.35, -0.3); part(g, BOX(1.0, 0.07, 0.9), P.vertisol, -0.35, 0.73, -0.3);
        const gh = part(g, BOX(0.8, 0.5, 0.6), keep(new THREE.MeshStandardMaterial({ color: P.glass, transparent: true, opacity: 0.45, roughness: 0.2 })), 0.45, 0.25, -0.3);
        gh.castShadow = false;
        [-0.6, -0.3, 0, 0.3, 0.6].forEach((x, k) => part(g, BOX(0.22, 0.06 + k * 0.05, 0.6), k % 2 ? P.crop : P.cropLow, x, 0.04 + k * 0.025, 0.55));
      }],
      hall: ["Community hall", "nutrition board · awareness", (g) => {   // village hall with a gabled roof and a notice board out front
        part(g, BOX(1.4, 0.62, 0.85), P.wall, 0, 0.31, -0.25);
        // Gable: a 3-sided prism turned so one edge is the ridge (thetaStart puts a corner on +x, which the z-turn points up).
        const roof = part(g, new THREE.CylinderGeometry(0.55, 0.55, 1.56, 3, 1, false, Math.PI / 2), P.vertisol, 0, 0.785, -0.25); roof.rotation.z = Math.PI / 2; roof.scale.set(0.6, 1, 1);
        part(g, BOX(0.28, 0.42, 0.03), P.accent, 0, 0.21, 0.19);                                       // door
        [-0.45, 0.45].forEach((x) => part(g, BOX(0.22, 0.18, 0.03), P.glass, x, 0.36, 0.19));          // windows
        [-0.42, 0.42].forEach((x) => part(g, CYL(0.03, 0.75, 5), P.bark, x, 0.37, 0.72));             // board posts
        part(g, BOX(0.92, 0.5, 0.05), P.accent, 0, 0.55, 0.72);                                         // notice board
        [[-0.27, 0.6, P.boll], [0, 0.62, P.wheat], [0.27, 0.58, P.boll], [-0.13, 0.45, P.flower], [0.17, 0.45, P.boll]]
          .forEach(([x, y, c]) => part(g, BOX(0.18, 0.16, 0.015), c, x, y, 0.75));                    // pinned notices
      }],
    };

    // Seasons change light and ground only; the numbers come from the engine's season filter.
    // Cool sky over warm land: the crust reads as white against the sky, and shadows pick up the sky's blue.
    const SEASON = {
      any: { top: "#AEC2CF", horizon: "#E6DDCB", sun: P.sun, sunI: 2.7, hemi: 1.25, pos: [-17, 10, 8] },
      rabi: { top: "#A4BDD0", horizon: "#E9DDC5", sun: "#FFD7A2", sunI: 2.9, hemi: 1.15, pos: [-18, 8, 8] },     // clear, low winter sun
      kharif: { top: "#8E9BA5", horizon: "#CDD3CC", sun: "#EEF0EA", sunI: 1.7, hemi: 1.55, pos: [-10, 15, 9] },  // monsoon overcast
      zaid: { top: "#C7D7E0", horizon: "#F0E7D3", sun: "#FFF3DC", sunI: 3.3, hemi: 1.3, pos: [-6, 17, 6] },      // summer glare
    };
    const hemiLight = scene.children.find((c) => c.isHemisphereLight);
    function canvasTex(w, h, draw) {
      const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
      const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; return tex;
    }
    // Tileable ripple normal map (sum of whole-period sines) and soft cloud blotches; both scroll over time.
    const ripples = (() => {
      const S = 128, c = document.createElement("canvas"); c.width = c.height = S;
      const g = c.getContext("2d"), img = g.createImageData(S, S), T = (2 * Math.PI) / S;
      const hgt = (x, y) => Math.sin(x * T * 3 + y * T * 2) + 0.6 * Math.sin(x * T * -5 + y * T * 7) + 0.35 * Math.sin(x * T * 11 + y * T * -9);
      for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
        const dx = hgt(x + 1, y) - hgt(x - 1, y), dy = hgt(x, y + 1) - hgt(x, y - 1), n = Math.hypot(dx, dy, 1), k = (y * S + x) * 4;
        img.data[k] = (-dx / n * 0.5 + 0.5) * 255; img.data[k + 1] = (-dy / n * 0.5 + 0.5) * 255; img.data[k + 2] = (1 / n * 0.5 + 0.5) * 255; img.data[k + 3] = 255;
      }
      g.putImageData(img, 0, 0);
      const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 6); return t;
    })();
    const clouds = (() => {
      const S = 256, c = document.createElement("canvas"), r = mulberry32(7); c.width = c.height = S;
      const g = c.getContext("2d");
      for (let i = 0; i < 9; i++) {
        const x = r() * S, y = r() * S, rad = 30 + r() * 50;
        for (const [ox, oy] of [[0, 0], [S, 0], [-S, 0], [0, S], [0, -S]]) {   // wrap so the texture tiles
          const gr = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, rad);
          gr.addColorStop(0, "rgba(28,36,44,.22)"); gr.addColorStop(1, "rgba(28,36,44,0)");
          g.fillStyle = gr; g.fillRect(x + ox - rad, y + oy - rad, rad * 2, rad * 2);
        }
      }
      const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
    })();
    // Living scene: wind, ripples and clouds advance every frame unless the visitor asked for reduced motion.
    const ambient = reduce ? null : ((now) => { const s = now / 1000; wind.value = s; ripples.offset.set(s * 0.012, s * 0.007); clouds.offset.set(s * 0.006, s * 0.0025); });
    let skyTex = null, skyKey = "";
    function applySeason(s) {
      const v = SEASON[s] || SEASON.any;
      if (skyKey !== s) {
        if (skyTex) skyTex.dispose();
        skyTex = canvasTex(4, 512, (g, w, h) => {
          const gr = g.createLinearGradient(0, 0, 0, h);
          gr.addColorStop(0, v.top); gr.addColorStop(0.55, v.horizon); gr.addColorStop(1, v.horizon);
          g.fillStyle = gr; g.fillRect(0, 0, w, h);
        });
        scene.background = skyTex; skyKey = s;
      }
      scene.fog.color.set(v.horizon); hemiLight.color.set(v.top);
      sun.color.set(v.sun); sun.intensity = v.sunI; sun.position.set(...v.pos); hemiLight.intensity = v.hemi;
      return v;
    }

    // Salt polygons: Rann crust dries into cracked cells. Drawn only over salt tiles, as a see-through overlay.
    function crackTexture(p, rand) {
      const S = small ? 768 : 1024, cells = Math.round(p.n * 1.15), cs = S / cells, tile = S / p.n, pts = [];
      for (let cy = 0; cy < cells; cy++) for (let cx = 0; cx < cells; cx++) pts.push([(cx + 0.15 + 0.7 * rand()) * cs, (cy + 0.15 + 0.7 * rand()) * cs]);
      return canvasTex(S, S, (g) => {
        const img = g.createImageData(S, S), d = img.data;
        for (let y = 0; y < S; y++) {
          const ty = Math.floor(y / tile), cy = Math.floor(y / cs);
          for (let x = 0; x < S; x++) {
            if (p.tiles[ty * p.n + Math.floor(x / tile)] !== "salt") continue;
            const cx = Math.floor(x / cs);
            let d1 = 1e9, d2 = 1e9;
            for (let oy = -1; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) {
              const gx = cx + ox, gy = cy + oy;
              if (gx < 0 || gy < 0 || gx >= cells || gy >= cells) continue;
              const q = pts[gy * cells + gx], dd = (q[0] - x) ** 2 + (q[1] - y) ** 2;
              if (dd < d1) { d2 = d1; d1 = dd; } else if (dd < d2) d2 = dd;
            }
            const edge = Math.sqrt(d2) - Math.sqrt(d1), k = (y * S + x) * 4;
            const a = edge < 1 ? 52 : edge < 3.5 ? 12 * (1 - (edge - 1) / 2.5) : 0;   // hairline crack, faint rim
            if (a > 0) { d[k] = 92; d[k + 1] = 84; d[k + 2] = 96; d[k + 3] = a; }   // cool grey-violet crack shadow
          }
        }
        g.putImageData(img, 0, 0);
      });
    }

    // The land around the block: faded parcels in the district's own mix (salt pan, sodic, fields), lighter than the block.
    function groundTexture(p, rand, haze) {
      const C = (h) => new THREE.Color(h), hz = C(haze);
      const salt = p.coverage * p.salineShare, sodic = p.coverage * p.sodicShare;
      const field = C(P.soil).lerp(C(P.green), 0.25 + 0.6 * p.green);
      return canvasTex(512, 512, (g, w) => {
        // Irregular parcels: rows of random height, each cut into fields of random width (full-width rows keep the repeat seamless).
        const cuts = (n) => { const r = Array.from({ length: n }, () => 0.5 + rand()), s = r.reduce((a, b) => a + b, 0); let acc = 0; return r.map((v) => { const a = acc; acc += v / s * w; return [a, v / s * w]; }); };
        g.strokeStyle = "rgba(90,80,70,.10)"; g.lineWidth = 1.5;
        for (const [y0, h] of cuts(7)) for (const [x0, ww] of cuts(4 + Math.floor(rand() * 5))) {
          const r = rand(), c = r < salt ? C(P.salt) : r < salt + sodic ? C(P.sodic) : field.clone().offsetHSL(0, 0, (rand() - 0.5) * 0.1);
          c.lerp(hz, 0.45);
          g.fillStyle = "#" + c.getHexString(); g.fillRect(x0, y0, ww, h); g.strokeRect(x0, y0, ww, h);
        }
      });
    }

    function show(p, o) {
      o = Object.assign({ keepCamera: false, animate: true, season: "any" }, o);
      const sky = applySeason(o.season); curSeason = o.season;
      clear();
      group = new THREE.Group();
      scene.add(group);
      const half = p.n / 2, rand = mulberry32(p.seed ^ 0x9e3779b9), C = (h) => new THREE.Color(h);
      const pos = (i, j) => [i - half + 0.5, j - half + 0.5];
      const farm = C(P.soil).lerp(C(P.green), Math.min(1, 0.25 + 0.6 * p.green + (o.season === "kharif" ? 0.2 : o.season === "zaid" ? -0.15 : 0)));

      // Surface tiles: one instanced mesh, height steps encode the ground type.
      instanced(BOX(1, 0.4, 1), mat(0xffffff), p.n * p.n, (k) => {
        const t = p.tiles[k], [x, z] = pos(k % p.n, Math.floor(k / p.n)), j = rand() - 0.5;
        const spec = {
          sea: [-0.2, C(P.sea).offsetHSL(0, 0, j * 0.03)], pond: [-0.12, C(P.sea).offsetHSL(0, 0.04, 0.05)],
          salt: [0.02 + j * 0.03, C(P.salt).offsetHSL(0, 0, j * 0.05)],
          sodic: o.season === "kharif" && j < -0.25 ? [-0.08, C(P.sea).lerp(C(P.sodic), 0.45)] : [-0.04, C(P.sodic).offsetHSL(0, 0, j * 0.07)],
          plot: [0, C(P.tilled)], fallow: [0, C(P.tilled).offsetHSL(0, -0.05, 0.06)], site: [0.01, C(P.pad)],
        }[t] || [j * 0.03, farm.clone().offsetHSL(0, 0, j * 0.06)];
        return [x, spec[0] - 0.2, z, 1, 1, 1, 0, spec[1]];
      });

      // Cut sides: the soil profile under the land (illustrative thicknesses).
      let y = -0.4;
      [[p.saltBand, P.salt], [1.25, P.vertisol], [0.06, P.water], [0.85, P.ochre]].forEach(([h, c]) => {
        const layer = new THREE.Mesh(keep(BOX(p.n, h, p.n)), mat(C(c).offsetHSL(0, -0.05, -0.04)));
        layer.position.y = y - h / 2; layer.receiveShadow = layer.castShadow = true; group.add(layer); y -= h;
      });

      // Landscape: the block is a core sample standing on the land it was cut from.
      const gtex = keep(groundTexture(p, mulberry32(p.seed ^ 0x51ed), sky.horizon));
      gtex.wrapS = gtex.wrapT = THREE.RepeatWrapping; gtex.repeat.set(5, 5); gtex.anisotropy = 4;
      const ground = new THREE.Mesh(keep(new THREE.PlaneGeometry(240, 240)), keep(new THREE.MeshStandardMaterial({ map: gtex, roughness: 1 })));
      ground.rotation.x = -Math.PI / 2; ground.position.y = y; ground.receiveShadow = true; group.add(ground);
      if (p.coastal) {   // the sea lies on the same side as the block's own shore
        const sea = new THREE.Mesh(keep(new THREE.PlaneGeometry(240, 110)), mat(C(P.sea).lerp(C(sky.horizon), 0.3), { flatShading: false, roughness: 0.6 }));
        sea.material.normalMap = ripples; sea.material.normalScale.set(0.25, 0.25);
        sea.rotation.x = -Math.PI / 2; sea.position.set(0, y + 0.02, half + 3 + 55); sea.receiveShadow = true; group.add(sea);
      }
      const ao = keep(canvasTex(128, 128, (g, w) => {
        const gr = g.createRadialGradient(w / 2, w / 2, w * 0.3, w / 2, w / 2, w / 2);
        gr.addColorStop(0, "rgba(40,34,28,.38)"); gr.addColorStop(1, "rgba(40,34,28,0)");
        g.fillStyle = gr; g.fillRect(0, 0, w, w);
      }));
      const contact = new THREE.Mesh(keep(new THREE.PlaneGeometry(p.n + 8, p.n + 8)), keep(new THREE.MeshBasicMaterial({ map: ao, transparent: true, depthWrite: false })));
      contact.rotation.x = -Math.PI / 2; contact.position.y = y + 0.03; contact.userData.noAO = true; group.add(contact);

      // Water table surface: one rippled sheet just above the sea and pond tiles (everything else stands higher).
      const water = new THREE.Mesh(keep(new THREE.PlaneGeometry(p.n, p.n)),
        keep(new THREE.MeshStandardMaterial({ color: C(P.sea).offsetHSL(0, 0.05, 0.08), transparent: true, opacity: 0.5, roughness: 0.18, normalMap: ripples, normalScale: new THREE.Vector2(0.35, 0.35), depthWrite: false })));
      water.rotation.x = -Math.PI / 2; water.position.y = -0.1; water.userData.noAO = true; group.add(water);
      // Cloud shadows drifting over the block; heavier under the monsoon.
      const cloud = new THREE.Mesh(keep(new THREE.PlaneGeometry(p.n, p.n)), keep(new THREE.MeshBasicMaterial({ map: clouds, transparent: true, depthWrite: false, opacity: o.season === "kharif" ? 1 : 0.6 })));
      cloud.rotation.x = -Math.PI / 2; cloud.position.y = 0.07; cloud.renderOrder = 1; cloud.userData.noAO = true; group.add(cloud);

      const cracks = keep(crackTexture(p, mulberry32(p.seed ^ 0xc0ffee)));
      cracks.anisotropy = 4;
      const crust = new THREE.Mesh(keep(new THREE.PlaneGeometry(p.n, p.n)),
        keep(new THREE.MeshStandardMaterial({ map: cracks, transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2 })));
      crust.rotation.x = -Math.PI / 2; crust.position.y = 0.04; crust.receiveShadow = true; crust.userData.noAO = true; group.add(crust);
      label("Soil profile", "salt · black soil · water table", new THREE.Vector3(half, -1.1, half), "side");

      // Plots: furrows, crops grown to their simulated relative yield, a red flag when the chance of loss is 10% or more.
      const furrowMat = mat(C(P.tilled).offsetHSL(0, 0, -0.07));
      const plotArea = (pl) => { const [x0, z0] = pos(pl.x, pl.z); return [x0 - 0.5 + pl.size / 2, z0 - 0.5 + pl.size / 2]; };
      [...p.plots, ...(p.fallow ? [p.fallow] : [])].forEach((pl) => {
        const [cx, cz] = plotArea(pl);
        centers[pl.id] = new THREE.Vector3(cx, 0, cz);
        instanced(new THREE.BoxGeometry(pl.size - 0.3, 0.05, 0.1), furrowMat, 7, (i) => [cx, 0.025, cz - pl.size / 2 + 0.3 + i * (pl.size - 0.6) / 6, 1, 1, 1, 0]);
        const hit = new THREE.Mesh(keep(new THREE.BoxGeometry(pl.size, 1.2, pl.size)), keep(new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })));
        hit.position.set(cx, 0.6, cz); hit.userData.id = pl.id; hit.userData.noAO = true; group.add(hit); pickables.push(hit);
        if (pl.id === "fallow") { label(`${pl.count} crops not scored`, "open for reasons", new THREE.Vector3(cx, 0.1, cz), "fallow", pl.id); return; }
        const crop = cropGroup(pl, cx, cz, rand);
        group.add(crop);
        if (reduce || !o.animate) crop.scale.y = 1; else { crop.scale.y = 0.001; grow(crop, 380 + pl.rank * 160); }
        if (pl.loss) {
          const pole = new THREE.Mesh(keep(new THREE.CylinderGeometry(0.025, 0.025, 1.3, 5)), mat(P.bark));
          const flag = new THREE.Mesh(keep(new THREE.BoxGeometry(0.42, 0.26, 0.02)), mat(P.bad));
          pole.position.set(cx + pl.size / 2 - 0.3, 0.65, cz - pl.size / 2 + 0.3); flag.position.set(pole.position.x + 0.22, 1.15, pole.position.z);
          pole.castShadow = flag.castShadow = true; group.add(pole, flag);
        }
        label(`${pl.rank} · ${pl.crop}`, pl.estimate ? `${pl.variety} · estimate` : pl.variety, new THREE.Vector3(cx - pl.size / 2 + 0.2, 0.15, cz - pl.size / 2 + 0.2), pl.estimate ? "plot est" : "plot", pl.id);
      });
      Object.entries(p.sites).forEach(([id, [i, j]]) => {
        const [x0, z0] = pos(i, j), [name, sub, make] = LANDMARKS[id], g = new THREE.Group();
        g.position.set(x0 + 0.5, 0, z0 + 0.5); make(g); group.add(g);
        centers[id] = g.position.clone();
        const hit = new THREE.Mesh(keep(BOX(2, 1.8, 2)), keep(new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })));
        hit.position.set(g.position.x, 0.9, g.position.z); hit.userData.id = id; hit.userData.noAO = true; group.add(hit); pickables.push(hit);
        label(name, sub, new THREE.Vector3(g.position.x, 1.3, g.position.z), "site", id);
      });
      if (!o.keepCamera) home();
      request();
    }

    const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
    function grow(obj, delay) {
      const start = performance.now() + delay;
      anims.push((now) => { const t = Math.min(1, Math.max(0, (now - start) / 900)); obj.scale.y = Math.max(0.001, ease(t)); return t < 1; });
      request();
    }
    function glide(toTarget, toCam) {
      if (reduce) { controls.target.copy(toTarget); camera.position.copy(toCam); request(); return; }
      const t0 = controls.target.clone(), c0 = camera.position.clone(), start = performance.now();
      anims = anims.filter((a) => !a.glide);
      const a = (now) => { const t = Math.min(1, (now - start) / 850), e = ease(t); controls.target.lerpVectors(t0, toTarget, e); camera.position.lerpVectors(c0, toCam, e); return t < 1; };
      a.glide = true; anims.push(a); request();
    }
    function home() { focusId = null; openTags(); ring.visible = false; glide(new THREE.Vector3(0, 0, 0), HOME.clone().multiplyScalar(camera.aspect < 0.8 ? 1.45 : 1)); }
    function focus(id) {
      const c = centers[id];
      if (!c) { home(); return; }
      focusId = id; openTags();
      ring.position.set(c.x, 0.07, c.z); ring.scale.setScalar(p_sites.has(id) ? 0.55 : 1); ring.visible = true;
      const dir = camera.position.clone().sub(controls.target).normalize();
      glide(c.clone(), c.clone().add(dir.multiplyScalar(camera.aspect < 0.8 ? 22 : 17)));
    }

    function placeLabels() {
      const w = canvas.clientWidth, h = canvas.clientHeight;
      for (const l of labels) {
        v3.copy(l.pos).project(camera);
        const off = v3.z > 1 || Math.abs(v3.x) > 1.1 || Math.abs(v3.y) > 1.1;
        l.el.style.visibility = off ? "hidden" : "visible";
        if (!off) l.el.style.transform = `translate(${((v3.x + 1) / 2 * w).toFixed(1)}px,${((1 - v3.y) / 2 * h).toFixed(1)}px)`;
      }
    }
    function frame(now) {
      raf = 0;
      anims = anims.filter((a) => a(now));
      const moving = controls.update();
      const lim = N / 2 + 2;                                    // keep the block in view while panning
      controls.target.x = Math.max(-lim, Math.min(lim, controls.target.x)); controls.target.z = Math.max(-lim, Math.min(lim, controls.target.z));
      // Ambient motion alone redraws at ~30 fps; camera moves and transitions redraw every frame.
      if (ambient && !anims.length && !moving && now - lastDraw < 33) { request(); return; }
      if (ambient) ambient(now);
      // Weak GPU: if the first ~2 s of ambient frames average under ~18 fps, drop AO and tilt-shift for good.
      if (composer && ambient && ++drawn <= 60) { if (drawn > 10) slowSum += now - lastDraw; if (drawn === 60) canvas.dataset.fps = Math.round(50000 / slowSum); if (drawn === 60 && slowSum / 50 > 55) { composer = null; canvas.dataset.post = "off (slow GPU)"; } }
      lastDraw = now;
      if (composer) composer.render(); else renderer.render(scene, camera);
      placeLabels();
      if (anims.length || moving || ambient) request();
    }
    let lastDraw = 0, drawn = 0, slowSum = 0;
    function request() { if (!raf) raf = requestAnimationFrame(frame); }
    controls.addEventListener("change", request);

    function resize() {
      const w = canvas.clientWidth, h = canvas.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h, false);
      if (composer) { composer.setSize(w, h); if (tiltH) { tiltH.uniforms.h.value = 1.1 / w; tiltV.uniforms.v.value = 1.1 / h; } }
      camera.aspect = w / h; camera.fov = camera.aspect < 0.8 ? 42 : 30;
      // On tall phone screens the panels fill the lower half, so draw the scene higher up.
      if (camera.aspect < 0.8) camera.setViewOffset(w, h, 0, h * 0.14, w, h); else camera.clearViewOffset();
      camera.updateProjectionMatrix();
      request();
    }
    new ResizeObserver(resize).observe(canvas);
    resize();

    // Click (not drag) picks a plot; hover shows a pointer over plots.
    const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
    const hitId = (e) => {
      const r = canvas.getBoundingClientRect();
      ndc.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1);
      ray.setFromCamera(ndc, camera);
      const hit = ray.intersectObjects(pickables, false)[0];
      return hit ? hit.object.userData.id : null;
    };
    let down = null;
    canvas.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; });
    canvas.addEventListener("pointerup", (e) => {
      if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 6) opts.onPick(hitId(e));
      down = null;
    });
    canvas.addEventListener("pointermove", (e) => { if (e.pointerType === "mouse" && !e.buttons) { const id = hitId(e); canvas.style.cursor = id ? "pointer" : "grab"; setHover(id); } });
    canvas.addEventListener("pointerleave", () => setHover(null));

    return { show, focus, home, resize };
  }

  return { N, worldParams, mountWorld, defaultSoil, waterCheck, mulberry32, hash };
});
