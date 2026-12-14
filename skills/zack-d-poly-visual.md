---
name: zackd-visual-style-helper
version: "1.0.0"
description: >-
  1:1 visual style, shader, 360-degree welded ink outline, planar UV mapping,
  +35% expressive facial animation, grounded deterministic character motion,
  environment lighting, and minimal 2D-only transparent outlined vector guide
  helper for `zack-d-poly` (`ink_Style_3D` & `ink_style_2.5D`).
---

# Zack D. Films Visual Style & Motion Helper (`zack-d-poly-visual.md`)

This helper governs **100 % of rendering, shaders, outlines, UVs, character proportions, facial micro-acting, grounded motion physics, environment atmosphere, and minimal 2D vector guides** inside `scene.html`.

Before writing `scene.html`, read this file alongside the exact reference HTML selected by the user in Step 1B:
* **Option A (`ink_Style_3D`):** `.skill_refs/ink_Style_3D.html`
* **Option B (`ink_style_2.5D`):** `.skill_refs/ink_style_2.5D.html`

---

## 1 SHADER, OUTLINE MATERIAL & BAKED CANVAS RIM-SHINE LOCK

1. **Character Shader Lock:** Every character body, face, hair, hat, and prop **MUST** use `charGlossyMat` (`THREE.MeshPhongMaterial({ color, map, specular: 0xffffff, shininess: 70, flatShading: false })`). **NEVER** use `MeshStandardMaterial`, `MeshPhysicalMaterial`, or `flatShading: true` on characters.
2. **Environment Material & Outline Pairing:** Architectural buildings, terrain, roads, and props use textured `THREE.MeshStandardMaterial` (`envPBRMat`, `roughness: 0.80–0.92`, `bumpScale: 0.015–0.05`) or `THREE.MeshPhysicalMaterial` (clearcoat cars) wrapped in `subtleOutlinedEnvMesh(..., { thickness: 0.014 })` so the 3D world feels tactile while sharing the exact same 360° ink outline language as the characters.
3. **2D Baked Canvas Rim-Shine & Cel-Shadow Lock:** Every character `CanvasTexture` (`512 × 512` torso outfit and face) **MUST** paint:
   * A translucent white specular rim-highlight gradient (`rgba(255, 255, 255, 0.34–0.44)` fading to `rgba(255, 255, 255, 0.0)`) on the lit/upper side.
   * A soft cel-shadow band (`rgba(0, 0, 0, 0.14–0.22)`) on the opposite/jaw side.
   * Hand-inked `#090b10` stroke lines (`inkBezierLine` with `lineWidth: 6–7.5`, `lineCap: 'round'`, `lineJoin: 'round'`) with subtle quadratic midpoint jitter so seams, collars, and pockets look hand-drawn.

---

## 2 EXACT CORE VISUAL, WOBBLE & 360° WELDED OUTLINE HELPERS (COPY VERBATIM)

Copy these exact function signatures and implementations verbatim from `.skill_refs/ink_style_2.5D.html` into `scene.html`:

```js
const charInkOutlineMat = new THREE.MeshBasicMaterial({ color: 0x090b10, side: THREE.BackSide });
const envInkOutlineMat = new THREE.MeshBasicMaterial({ color: 0x10141c, side: THREE.BackSide });
const pureInkMat = new THREE.MeshBasicMaterial({ color: 0x090b10 });

function mulberry32(seed) {
  return function () {
    seed |= 0;
    seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function inkBezierLine(ctx, x1, y1, x2, y2, w = 6.5) {
  ctx.lineWidth = w;
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  const mx = (x1 + x2) * 0.5 + Math.sin(x1 * 0.11 + y2 * 0.08) * 2.4;
  const my = (y1 + y2) * 0.5 + Math.cos(y1 * 0.11 + x2 * 0.08) * 2.4;
  ctx.quadraticCurveTo(mx, my, x2, y2);
  ctx.stroke();
}

function charGlossyMat({ color = 0xffffff, map = null, specular = 0xffffff, shininess = 70 } = {}) {
  return new THREE.MeshPhongMaterial({
    color,
    map,
    specular,
    shininess,
    flatShading: false
  });
}

function envPBRMat({ color = 0xffffff, map = null, roughness = 0.84, metalness = 0.04, bumpMap = null, bumpScale = 0.018 } = {}) {
  return new THREE.MeshStandardMaterial({
    color,
    map,
    roughness,
    metalness,
    bumpMap: bumpMap || map,
    bumpScale: bumpMap || map ? bumpScale : 0
  });
}

function handDrawnWobble(geo, amt = 0.016, seed = 1, asymBias = 0.16) {
  const p = geo.attributes.position;
  if (!p) return geo;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const asymX = (Math.sin(y * 3.2 + seed * 1.9) * 0.55 + Math.cos(y * 1.8 - seed * 0.7) * 0.30) * asymBias;
    const asymY = (Math.cos(x * 3.5 + seed * 2.3) * 0.45) * asymBias;
    const asymZ = Math.sin(x * 3.0 + y * 2.6 + seed * 3.1) * 0.30 * asymBias;

    const nx = Math.sin(x * 10.5 + y * 8.2 + z * 8.8 + seed * 4.2) * 0.42 + Math.cos(y * 14.0 + seed) * 0.16;
    const ny = Math.cos(x * 9.4 - y * 11.2 + z * 8.1 + seed * 2.9) * 0.38 + Math.sin(x * 13.5 - seed) * 0.14;
    const nz = Math.sin(x * 8.2 + y * 9.6 - z * 10.4 + seed * 6.1) * 0.32;

    p.setXYZ(
      i,
      x + (asymX + nx) * amt,
      y + (asymY + ny) * amt * 0.85,
      z + (asymZ + nz) * amt * 0.65
    );
  }
  p.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}

function applyPlanarFrontUVs(geo, widthSpan, minY, heightSpan) {
  const pos = geo.attributes.position;
  const uv = geo.attributes.uv;
  if (!pos || !uv) return geo;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const u = Math.max(0.002, Math.min(0.998, (x / widthSpan) + 0.5));
    const v = Math.max(0.002, Math.min(0.998, (y - minY) / heightSpan));
    uv.setXY(i, u, v);
  }
  uv.needsUpdate = true;
  return geo;
}

// Welds/averages normals across coincident positions so flat-faced boxes,
// extrusions, and bevels expand along continuous corner bisectors without gaps or dashes
function computeContinuousAveragedNormals(geo) {
  const pos = geo.attributes.position;
  const norm = geo.attributes.normal;
  if (!pos || !norm) return;

  const map = new Map();
  for (let i = 0; i < pos.count; i++) {
    const kx = Math.round(pos.getX(i) * 10000);
    const ky = Math.round(pos.getY(i) * 10000);
    const kz = Math.round(pos.getZ(i) * 10000);
    const key = `${kx}_${ky}_${kz}`;
    let acc = map.get(key);
    if (!acc) {
      acc = [0, 0, 0];
      map.set(key, acc);
    }
    acc[0] += norm.getX(i);
    acc[1] += norm.getY(i);
    acc[2] += norm.getZ(i);
  }

  for (let i = 0; i < pos.count; i++) {
    const kx = Math.round(pos.getX(i) * 10000);
    const ky = Math.round(pos.getY(i) * 10000);
    const kz = Math.round(pos.getZ(i) * 10000);
    const acc = map.get(`${kx}_${ky}_${kz}`);
    if (acc) {
      const len = Math.hypot(acc[0], acc[1], acc[2]) || 1;
      norm.setXYZ(i, acc[0] / len, acc[1] / len, acc[2] / len);
    }
  }
  norm.needsUpdate = true;
}

function createFull3DOutlineGroup(geo, outlineMat, thickness, seed = 1, addEdgeLines = false) {
  const outGroup = new THREE.Group();

  const hullGeo = geo.clone();
  hullGeo.computeVertexNormals();
  computeContinuousAveragedNormals(hullGeo);

  const p = hullGeo.attributes.position;
  const n = hullGeo.attributes.normal;
  if (p && n) {
    for (let i = 0; i < p.count; i++) {
      const j = 1.0 + 0.08 * Math.sin(p.getX(i) * 9 + p.getY(i) * 9 + p.getZ(i) * 9 + seed);
      const t = thickness * j;
      p.setXYZ(
        i,
        p.getX(i) + n.getX(i) * t,
        p.getY(i) + n.getY(i) * t,
        p.getZ(i) + n.getZ(i) * t
      );
    }
    p.needsUpdate = true;
  }
  const hullMesh = new THREE.Mesh(hullGeo, outlineMat);
  hullMesh.renderOrder = 1;
  outGroup.add(hullMesh);

  if (addEdgeLines) {
    const edgesGeo = new THREE.EdgesGeometry(geo, 38);
    const edgeMat = new THREE.LineBasicMaterial({ color: 0x090b10 });
    outGroup.add(new THREE.LineSegments(edgesGeo, edgeMat));
  }

  return outGroup;
}

function outlinedCharMesh(geo, mat, thickness = 0.022, seed = 1, wobble = 0.016, asymBias = 0.16) {
  if (seed > 0) handDrawnWobble(geo, wobble, seed, asymBias);
  const g = new THREE.Group();
  const body = new THREE.Mesh(geo, mat);
  body.castShadow = true;
  body.receiveShadow = true;
  g.add(body);
  g.add(createFull3DOutlineGroup(geo, charInkOutlineMat, thickness, seed, false));
  return g;
}

function subtleOutlinedEnvMesh(parent, geo, mat, x, y, z, options = {}) {
  const {
    rx = 0, ry = 0, rz = 0,
    thickness = 0.014,
    wobble = 0.003,
    seed = 1,
    edgeLines = true
  } = options;

  if (wobble > 0) handDrawnWobble(geo, wobble, seed, 0.15);

  const g = new THREE.Group();
  g.position.set(x, y, z);
  if (rx) g.rotation.x = rx;
  if (ry) g.rotation.y = ry;
  if (rz) g.rotation.z = rz;

  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  g.add(mesh);

  if (thickness > 0) {
    g.add(createFull3DOutlineGroup(geo, envInkOutlineMat, thickness, seed, edgeLines));
  }

  parent.add(g);
  return g;
}
```

---

## 3 PLANAR UV MAPPING, STYLE MODES (`2.5D` vs `3D`), FACES & HAIR SEATING

### 3.1 Mode B — `ink_style_2.5D` (`.skill_refs/ink_style_2.5D.html`, Default Standard)

* **Torso (`LatheGeometry` capsule):** `legLen = 0.51`, `torsoH = 0.66`, `torsoR = 0.238`, `headR = 0.268`. Apply `pearTaper = 1.09 - t * 0.15` and 2.5D bas-relief Z-depth (`z * 0.37 * pearTaper`), run `handDrawnWobble(bodyGeo, 0.018, seed, 0.16)`, project crisp distortion-free front UVs with `applyPlanarFrontUVs(bodyGeo, torsoR * 2.12, -torsoH * 0.51, torsoH * 1.02)`, and wrap with `outlinedCharMesh(bodyGeo, torsoMat, 0.023, seed, 0.0, 0.0)`.
* **Head & Larger Expressive Features:** Build `SphereGeometry(1.0, 28, 22)` scaled to `hRx = headR * 1.09`, `hRy = headR * 0.96`, `hRz = headR * 0.38`, layered forward at `(0, torsoH + headR * 0.88, 0.028)` for 2.5D parallax. Run `handDrawnWobble(headGeo, 0.014, seed + 1.4, 0.15)` and `applyPlanarFrontUVs(headGeo, hRx * 2.02, -hRy * 1.01, hRy * 2.02)`. Wrap with `outlinedCharMesh(headGeo, headMat, 0.023, seed + 1.4, 0.0, 0.0)`.
* **Hair & Hats (Crown-Seated Lock):** Anchor every hair cap, tuft, brim, and helmet directly to `headGroup` using the exact head radii (`hRx`, `hRy`, `hRz`), scaling hair/hat shells `1.05–1.22×` along `hRx/hRy` and `0.44–0.54×` along Z so hats and hair sit cleanly on the crown without clipping into eyes or floating away.
* **Facing:** Continuously track the camera yaw (`root.rotation.y = Math.atan2(camera.position.x - root.position.x, camera.position.z - root.position.z)`) so the 2.5D relief always faces the camera cleanly while catching dynamic 3D specular highlights.

### 3.2 Mode A — `ink_Style_3D` (`.skill_refs/ink_Style_3D.html`, Full 3D Comic Proportions)

* Full-volume 3D wobbled `LatheGeometry` bean torso (`z * 0.82`, `bodyGeo.rotateY(+Math.PI / 2)`) + 3D wobbled sphere head (`(1.09, 0.94, 0.95)`, `headGeo.rotateY(-Math.PI / 2)`) + clamped camera-aware head yaw (`±25°`).

### 3.3 Shared Limbs, Stick Feet & Ground Contact Shadow

* **Limbs & Pure Black Stick Feet:** Pure `#090b10` ink cylinders (`stickR = 0.018`, `upperArmL = 0.24`, `foreArmL = 0.22`), sphere elbow joints (`stickR * 1.08`), mitten hand spheres (`r = 0.035`, scaled `(1.0, 1.1, 0.55)` in 2.5D), and L-bent pure black stick feet (`fLen = 0.118`) with heel and toe sphere dots (`stickR * 1.15`). **Never** build bulky 3D shoes.
* **Ground Contact Shadow:** Dark translucent `CircleGeometry(0.45, 24)` (`opacity: 0.25`, `depthWrite: false`) at `y = 0.01` under every character.

---

## 4 `+35%` EXPRESSIVE FACIAL CANVAS & GROUNDED DETERMINISTIC MOTION

### 4.1 `+35%` Larger Expressive Facial Canvas (`512 × 512`) & Live Micro-Acting

Never leave faces static. Redraw the `512 × 512` head canvas deterministically from `t` and set `headTex.needsUpdate = true`:

* **Scaled Feature Geometry (`+35%` over standard small comic faces):**
  * Face center: `cx = 256 + lookX * 10`, `cy = 252 + lookY * 7`.
  * Eye centers: `ex = cx ± 84`, `ey = cy - 28`.
  * Eye radius: `40–46 px` (`10 px` `#090b10` outer stroke, `#ffffff` sclera, `14.5–15 px` `#090b10` pupil).
  * Expressive eyebrows: `12–14 px` thick `#090b10` strokes with dynamic tilt (`smirk`, `determined`, `shocked`, `happy`).
  * Bold expressive nose: `9 px` stroke arc at `(cx + 6, cy + 28)` radius `20 px` (`-0.35` to `1.40 rad`).
  * Mouth & Speech Phonemes: anchored at `(cx, cy + 94)`, `10–11.5 px` `#090b10` stroke, width `±52–62 px`, scaled vertically by `1.0 + mouthOpen * 0.72` during active VO lines (`Math.max(0, Math.sin(t * 8.4 + phase)) * speechEnvelope * 0.9`).
* **Live Per-Frame Micro-Animations:**
  * Periodic smooth blink every `~2.2 s` (`blinkCycle > 0.94`, `12.5 px` curved lid).
  * Subtle eye darts (`lookX = Math.sin(t * 0.95 + phase) * 0.65`, `lookY = Math.cos(t * 0.70 + phase) * 0.35`).
  * Brow bounce (`browBounce = Math.sin(t * 2.9 + phase) * 0.5 + 0.5`).

### 4.2 Grounded Character Acting & Deterministic Physics Helpers (Copy Verbatim)

Whole-body vertical hopping or bouncing during idle or talking beats is **strictly banned**:

1. **Planted Feet & Grounded Pelvis:** Both feet remain solidly planted at `y = 0.0`. Restrict vertical pelvis motion to subtle anatomical ribcage breathing: `pelvisGroup.position.y = baseHipY + Math.sin(t * 2.1 + phase) * 0.004` (`4 mm` max).
2. **Natural Weight-Shift & Spine Counter-Balance:** `pelvisGroup.rotation.z = Math.sin(t * 1.15 + phase) * 0.020`, `pelvisGroup.rotation.x = Math.cos(t * 1.4 + phase) * 0.014`.
3. **Expressive Head & Conversational Arm Arcs:** Head nods/tilts on stressed words (`±0.060 rad`); hats/hair follow through with `followThrough(t, 0.08, headNod) * 0.35`; arms move in smooth shoulder/elbow arcs with `anticipateSnap`.
4. **Deterministic Physics Helpers (copy verbatim):**

```js
// 1. Damped Spring Overshoot (deterministic function of elapsed time dt >= 0)
function springStep(dt, stiffness = 220, damping = 16) {
  if (dt <= 0) return 0;
  const w0 = Math.sqrt(stiffness);
  const zeta = damping / (2 * w0);
  if (zeta < 1) {
    const wd = w0 * Math.sqrt(1 - zeta * zeta);
    return 1 - Math.exp(-zeta * w0 * dt) * (Math.cos(wd * dt) + (zeta * w0 / wd) * Math.sin(wd * dt));
  }
  return 1 - Math.exp(-w0 * dt) * (1 + w0 * dt);
}

// 2. Volume-Conserving Squash & Stretch (sx * sy * sz === 1)
function applySquashStretch(obj, stretchY = 1.0) {
  const sy = Math.max(0.65, Math.min(1.45, stretchY));
  const sxz = 1 / Math.sqrt(sy);
  obj.scale.set(sxz, sy, sxz);
}

// 3. Anticipation -> Snap -> Settle Curve (u in [0, 1])
function anticipateSnap(u, anticFrac = 0.22, windup = -0.18) {
  if (u <= 0) return 0;
  if (u >= 1) return 1;
  if (u < anticFrac) {
    const k = u / anticFrac;
    return windup * Math.sin(k * Math.PI * 0.5);
  }
  const s = (u - anticFrac) / (1 - anticFrac);
  return windup + (1 - windup) * springStep(s * 0.45, 260, 15);
}

// 4. Secondary Motion / Follow-Through (evaluates a driver function delayed by lagSec)
function followThrough(t, lagSec, driverFn) {
  return driverFn(Math.max(0, t - lagSec));
}
```

---

## 5 MINIMAL 2D-ONLY TRANSPARENT OUTLINED VECTOR GUIDES (`build2DGuideVector`)

All callout labels, directional arrows, and target rings **MUST** be minimal 2D-only transparent vector graphics placed in the **exact spatial depth plane (`depthTest: true`)** of the target subject—never bulky opaque 3D/billboard boxes that obscure the scene or pierce through walls:

1. **Color-Coded Meaning:**
   * **Cyan (`#00e5ff`):** Structure, path, trajectory, motion (`LOAD PATH`, `SURVEY`, `AIRFLOW`).
   * **Warm Orange-Yellow (`#ffbe0b`):** Energy, reaction, fluid, pressure (`REACTION`, `PRESSURE`, `LIFT`).
   * **Crimson Red (`#ff3b6b`):** Stress, compression, limit, failure point (`FAILURE POINT`, `MAX LOAD`).
2. **Exact Subject Depth Layer (`depthTest: true`):** Place the 2D guide plane (`0.68 × 0.235 m`) and target ring (`0.16 × 0.16 m`) in the exact spatial depth plane of their target (`tmpAnchor.z + localOffset.z`, `depthTest: true`, `depthWrite: false`, `side: THREE.DoubleSide`) and align yaw with the subject (`rotation.set(0, ch.root.rotation.y, 0)`).
3. **Verbatim Vector Guide Builder (copy verbatim from `.skill_refs/ink_style_2.5D.html`):**

```js
function build2DGuideVector(labelText, colorCss, arrowDir = 'right') {
  const group = new THREE.Group();

  // 2D-only transparent canvas: NO background box/fill, just crisp outlined text + color-coded vector arrow
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 176;
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, 512, 176);

  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  // 1. Outlined 2D text (minimal, clean, no fill box behind it)
  ctx.font = '900 48px Inter, Arial Black, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  ctx.lineWidth = 11;
  ctx.strokeStyle = '#090b10';
  ctx.strokeText(labelText, 256, 56);

  ctx.fillStyle = colorCss;
  ctx.fillText(labelText, 256, 56);

  // 2. Clean 2D color-coded directional vector arrow below the text
  const drawOutlinedArrow = (x1, y1, x2, y2) => {
    const ang = Math.atan2(y2 - y1, x2 - x1);
    const headLen = 22;

    ctx.strokeStyle = '#090b10';
    ctx.lineWidth = 12;
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - headLen * Math.cos(ang - 0.52), y2 - headLen * Math.sin(ang - 0.52));
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - headLen * Math.cos(ang + 0.52), y2 - headLen * Math.sin(ang + 0.52));
    ctx.stroke();

    ctx.strokeStyle = colorCss;
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - headLen * Math.cos(ang - 0.52), y2 - headLen * Math.sin(ang - 0.52));
    ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - headLen * Math.cos(ang + 0.52), y2 - headLen * Math.sin(ang + 0.52));
    ctx.stroke();
  };

  if (arrowDir === 'up') {
    drawOutlinedArrow(256, 148, 256, 96);
  } else if (arrowDir === 'left') {
    drawOutlinedArrow(336, 118, 176, 118);
  } else {
    drawOutlinedArrow(176, 118, 336, 118);
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.anisotropy = 4;

  const guideMat = new THREE.MeshBasicMaterial({
    map: tex,
    transparent: true,
    depthTest: true,
    depthWrite: false,
    side: THREE.DoubleSide
  });

  const planeMesh = new THREE.Mesh(new THREE.PlaneGeometry(0.68, 0.235), guideMat);
  group.add(planeMesh);

  // Subtle 2D target ring on the exact point of action (no fill, just outlined ring)
  const ringCanvas = document.createElement('canvas');
  ringCanvas.width = 128;
  ringCanvas.height = 128;
  const rctx = ringCanvas.getContext('2d');
  rctx.beginPath();
  rctx.arc(64, 64, 42, 0, Math.PI * 2);
  rctx.lineWidth = 14;
  rctx.strokeStyle = '#090b10';
  rctx.stroke();
  rctx.lineWidth = 7;
  rctx.strokeStyle = colorCss;
  rctx.stroke();

  const ringTex = new THREE.CanvasTexture(ringCanvas);
  const ringMat = new THREE.MeshBasicMaterial({
    map: ringTex,
    transparent: true,
    depthTest: true,
    depthWrite: false,
    side: THREE.DoubleSide
  });
  const ringMesh = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 0.16), ringMat);
  group.add(ringMesh);

  return { group, planeMesh, ringMesh };
}
```

---

## 6 ENVIRONMENT ATMOSPHERE, WORLD SCALE & 3-LAYER DEPTH

1. **Environment-Matched Lighting & Palettes:**
   * **Outdoor Daytime (`city` / natural daylight):** Sky & fog `0x8ecae6` (`FogExp2`, density `0.011`), `toneMappingExposure = 1.04`, `HemisphereLight(0xdbeafe, 0x9c8e80, 0.88)`, golden-white afternoon `DirectionalLight(0xfff5e4, 1.28)` at `(7, 13, 8)` with `2048 × 2048` soft shadows (`bias: -0.0005`), and sky `RimLight(0xbae6fd, 0.42)` at `(-6, 6, -5)`.
   * **Subterranean / Night Interior (`mine` / workshop / night):** Deep cavern/night background `0x120a05`, fog `0x1a0e07` (`density: 0.032`), `toneMappingExposure = 0.96`, deep warm-amber `HemisphereLight(0xffb870, 0x2b170b, 0.55)`, `DirectionalLight(0xffa94d, 0.42)`, `RimLight(0xfed7aa, 0.28)`, flickering warm `PointLight(0xff9e44, 1.95)` lanterns, translucent `AdditiveBlending` light shafts, and slow-drifting golden dust `THREE.Points`.
2. **3-Layer Depth & World Scale Ratios:**
   * Always stage a foreground occluder (cone, hydrant, beam, leaf, railing), midground subject, and background architecture/terrain silhouette.
   * Realistic scale ratios: Characters `1.66–1.74 m` tall; Tables `0.78 m` high; Sedans `4.2 m` long × `1.38 m` tall (multi-part `MeshPhysicalMaterial` clearcoat body, wheel wells, alloy spoke rims, tinted glass, chrome grille); Buildings `5.4 m` (2-story); Trees `3.2–3.8 m` tall.