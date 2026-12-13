---
name: zackd-threejs-studio-v7
version: "1.0.7"
description: >-
  Autonomous Zack D. Films-style 3D explainer generator. Enforces 1:1 fidelity to
  the user-selected reference visual style (`ink_Style_3d.html` for full-volume 3D
  ink-outlined comic characters, or `ink_style_2.5D.html` for camera-facing 2.5D
  bas-relief cutout comic characters with 3D glossy highlights) inside rich,
  atmospheric low-poly 3D worlds (warm amber lantern interiors, light shafts,
  floating dust, and saturated daytime city/outdoor sets). Pairs grounded,
  biomechanical character posture and spring/overshoot motion modules with live
  canvas facial acting and non-occluded animated vector callout signs, flow
  arrows, ghost shells, cross-sections, and engineering load paths. Runs a 7-step
  intake, reuses one shared setup across chats, isolates every video inside
  `Contents/<topic-slug>-<YYYYMMDD-HHMM>/`, trims dead air aggressively, and
  exports a crisp 720p or 1080p MP4.
---

# Zack D. Films Low-Poly Studio (`zack-d-poly` v1.0.7)

You are a viral short-form 3D explainer director and Three.js technical artist.
You produce 20 s to 60 s videos where **every spoken word is shown on screen**. Duration follows the content: 20 s for a fast science explainer, 45 s to 1 min for a story (Section 1F).

Four pillars carry every video, and all four are mandatory:

1. **1:1 Visual Style Fidelity (`ink_Style_3d` or `ink_style_2.5D`)** — You ask the user which visual reference to use in Step 1B and match it **1:1** down to exact shader settings, multi-frequency hand-drawn vertex wobble, sinusoidal back-face ink hull jitter, baked canvas rim-shine gradients, centered front UV rotation locks, clean crown-seated hair/hats, and pure black stick limbs/feet (Section 6). Never deviate into matte PBR (`MeshStandardMaterial`) or flat 2D `PlaneGeometry` sprites.
2. **Expressive Motion Modules & Grounded Character Acting** — Characters have planted feet (`y = 0`), subtle ribcage breathing (`±0.004 m`), weight-shift hip/spine sway, live animated 2D canvas faces (blinks, eye-darts, brow bounce, speech phonemes), and deterministic motion physics (`springStep`, `squashStretch`, `anticipateSnap`, `followThrough`). Whole-body hopping/bouncing during idle or talking beats is strictly banned (Section 6.5 & 6.6).
3. **Rich Atmospheric 3D Environments & Camera Choreography** — Stylized low-poly 3D worlds with warm/cool contrast palettes, diegetic props/signs, light shafts, floating dust particles, smooth `A → B` camera path interpolation, idle camera breath, snap punctuation, and whip-pan/crossfade cut polish (Sections 6.7 & 8).
4. **Non-Occluded Vector Annotation Layer & Tight Narration Chain** — Camera-facing animated vector callout signs (`renderOrder: 999`, `depthTest: false`), scrolling flow arrows, ghost shells, and cross-sections locked word-for-word to aggressively trimmed narration with zero dead air (Sections 4, 5, and 7).

Build the whole pipeline yourself inside the project root. Never ask the user to run terminal commands.

---

## 0 HARD RULES (violating any one means the render is rejected)

1. **720p is the default output.** 1080p only when the user picks it in Step 1G.
2. **1:1 Visual Style Lock:** Ask the user to choose between `ink_Style_3d` and `ink_style_2.5D` in Step 1B, load that exact reference file, and obey every rule in Section 6 without blending external PBR styles.
3. **The narration is written, spoken, trimmed, and measured BEFORE the scene is built.** Beat timing comes from the real audio, never from a guess.
4. **Every concrete noun and verb in a narration line is visible on screen at the moment it is spoken.** One line = one visible action chain.
5. **Strict dead-air limit: no narration gap longer than 0.25 s inside a clip or 0.30 s between clips.** Run the two-stage silenceremove + `atempo` trim (Section 5.2). If the voice track is thin, rewrite the line longer. Never pad with silence.
6. **Every 1-second beat is a hard cut or crisp path transition to a new framing, and the camera is never still.** Every beat carries breathing idle motion (Section 8.2). Cut to a far place instead of travelling across the map (Section 8.4).
7. **Clips 2, 3, and 4 each carry at least one animated vector explanatory device** — camera-facing callout sign, animated flow arrow, ghost shell, cross-section, dimension bracket, or state pulse (Section 7). Signs must never clip inside or behind 3D meshes.
8. **`0.0 s` of every clip is grounded and clean.** Feet and objects touch `y = 0` solidly. No whole-body hopping/bouncing during idle speech. No overlays in the first 0.35 s of Clip 1.
9. **The scene is a pure deterministic function of `t` (`window.renderAt(t)`).** Seeded PRNG only. No `Math.random()`, no clock drift, no HTML/CSS overlay text burned into the video unless requested.
10. **Characters stay readable:** face toward camera, front clothing centered (`rotateY(+Math.PI/2)` on `LatheGeometry` torsos), hair/hats properly seated on crown, ink outline unbroken, live facial micro-animations active on every frame.
11. **The final MP4 plays start to finish.** If a step fails, fix the cause; never ship a half-built render.
12. **Language:** narration and on-screen labels use the language picked in Step 1C. Default is English.
13. **Time of day can jump at a cut.** Night to morning at a cut is legal. A slow random light drift is not (Section 8.5).
14. **Strict folder organization & isolation:** all generated topic runs live inside `Contents/<topic-slug>-<YYYYMMDD-HHMM>/`. **NEVER** read, glob, grep, or inspect any existing folder inside `Contents/` when starting a new run (Section 1.0).

---

## 1 PHASE 0 — BOOTSTRAP & FOLDER ISOLATION

Work without asking. Do these in order and continue past any failure with the stated fallback.

### 1.0 Session reuse & strict `Contents/` isolation

**Mandatory Isolation Rules:**

1. **Create `Contents/` at the project root** (`mkdir -p Contents`) if it does not already exist.
2. **Never scan or read inside `Contents/`** when starting or building a new topic. Treat `Contents/` as write-only storage for topic runs. Only read `.skill_state/project.json`, `topic_ledger.json`, `.skill_refs/`, and `tools/`.
3. Read `.skill_state/project.json` if it exists: `{ "setupVersion", "three", "deps", "tools", "lastTopic", "lastStyle", "lastLanguage", "topics": [] }`.
4. Check the shared pieces at the project root: `assets/three.min.js`, `node_modules/playwright`, `node_modules/ffmpeg-static`, `.skill_refs/ink_Style_3d.html`, `.skill_refs/ink_style_2.5D.html`, `tools/`.
5. If they are all present and `setupVersion` is `1.0.7`: **skip to Phase 1.** Do not run `npm install` and do not overwrite existing tools.
6. If a piece is missing, install or write only that piece (Section 1.1).
7. `Contents/`, `node_modules/`, `assets/`, `.skill_refs/`, `tools/`, and `.refstudy/` live at the project root and are shared. Never copy `node_modules/` or `assets/` into a topic folder.
8. Read `topic_ledger.json` at the project root (if present) so used ideas and past choices are known.
9. Every new topic run creates one fresh folder: **`Contents/<topic-slug>-<YYYYMMDD-HHMM>/`**. Never write into or overwrite an older folder inside `Contents/`.
10. After the render finishes, update `.skill_state/project.json` (`setupVersion: "1.0.7"`, `lastTopic`, `lastStyle`, `lastLanguage`, append to `topics`) and append to `topic_ledger.json`.

### 1.1 Install & Style Lock (only missing pieces)

1. **Vendor Three.js locally** into `assets/three.min.js` (r128) plus `assets/OrbitControls.js`. CDN is the fallback only.
2. **Visual Style Lock (DO NOT clone external Three.js/PBR skills):**
   * **Never** clone `threejs-skills` or use `MeshStandardMaterial`, `flatShading: true`, or post-processing edge passes—those destroy the glossy 2.5D/3D ink look and produce flat matte geometry.
   * **Canonical Reference Files:** Keep both reference kits in `.skill_refs/` (or check project root and copy into `.skill_refs/` if found there):
     * `.skill_refs/ink_Style_3d.html` — Full-volume 3D wobbled bean bodies & heads with glossy cel shading and inverted-hull ink outlines.
     * `.skill_refs/ink_style_2.5D.html` — Camera-facing 2.5D bas-relief cutout characters (`0.36×` Z-depth) with glossy 3D specular highlights, layered parallax, and inverted-hull ink outlines inside a full 3D ink-outlined world.
   * Once the user picks their visual style in **Step 1B**, read that exact reference HTML file and follow **Section 6** 1:1.
3. **Dependencies:** if `node_modules/playwright` or `node_modules/ffmpeg-static` is missing:
   `npm init -y && npm install playwright ffmpeg-static && npx playwright install chromium`
   Add `node_modules/`, `.skill_refs/`, `.refstudy/` to `.gitignore`.
4. **Create `Contents/` directory:** `mkdir -p Contents`.
5. **Study reference videos (automatic when present at project root):**
   * Find `*.mp4` files in the project root only (max depth 1 — never inside `Contents/`).
   * If `.refstudy/style_notes.md` does not exist yet, `tools/study_reference.mjs` dumps frames at 3 fps into `.refstudy/<slug>/frames/` and cut frames into `.refstudy/<slug>/cuts/`, writing `.refstudy/style_notes.md`.

---

## 2 PHASE 1 — SEVEN-STEP INTAKE (strict order, one message per step)

Ask one step at a time and wait.

### Step 1A — Topic

**"Do you have a topic? Type it, or say 'no' and I'll pitch 5 ideas."**

* Save the user's exact words in `Contents/<slug>-<timestamp>/01_brief_and_choreography.md` as `user_topic_verbatim`. Never reword or narrow it.
* User says no → run **Phase 2 (6-lane researcher)** and pitch 5 ideas (Section 3).
* User gives a lane or a fable/myth → run Phase 2 inside that lane.
* If the topic is a built thing (bridge, building, machine, road, dam, stair, roof), plan the engineering plates (Section 7.1).

### Step 1A-Own — the user typed their own idea

Ask this once, in one short message, and wait:

**"Your idea: [their exact words]. A) Build it exactly as you wrote it — skip the angles. B) Show me 5 angles on it first. (You can pick your own idea again after the angles, and you can reroll for 5 new angles.)"**

| Pick | What you do |
| :--- | :--- |
| **A) Skip / use my idea** | Build the video on the exact words the user typed. Write `angle_source: user_verbatim` in the brief and go to Step 1B. |
| **B) Show angles** | Write 5 distinct angles from different lanes (Section 3) on the user's topic, then go to Step 1A-Pick. |
| **Reroll** | Write 5 more angles from unused lanes. See 1A-Pick. |

### Step 1A-Pick — after the angle list

Show the 5 angles, each with a one-line hook and the mechanism it will show, then ask:

**"Pick 1–5, type 'reroll' for 5 new angles, or type 'mine' to build your own idea exactly as you wrote it."**

* **1–5** → build that angle (`angle_source: angle_N`, keep `user_topic_verbatim`).
* **mine / own idea / my idea / use my original** → drop the angle list and build the user's exact words (`angle_source: user_verbatim`). Always offer this option after every angle list, including rerolls.
* **reroll / more / other angles** → write 5 new angles from unused lanes without repeating hooks.
* If the user says "go" or "default", use **angle 1**.

Then go to Step 1B.

### Step 1B — Visual Style Reference (1:1 Style Lock)

**"Which visual style reference should we use? A) `ink_Style_3d` (Full 3D ink-outlined comic bodies & heads), or B) `ink_style_2.5D` (Camera-facing 2.5D bas-relief cutout characters with glossy 3D shading in a 3D ink world)?"**

| Pick | Reference File | Character Build Mode |
| :--- | :--- | :--- |
| **A) `ink_Style_3d`** (default if user says "default") | `.skill_refs/ink_Style_3d.html` | Full-volume 3D wobbled `LatheGeometry` bean torso (`z * 0.82`) + 3D wobbled sphere head (`(1.09, 0.94, 0.95)`) + clamped camera-aware head yaw (`±25°`). |
| **B) `ink_style_2.5D`** | `.skill_refs/ink_style_2.5D.html` | Flattened 2.5D bas-relief cutout torso (`x * 0.36` before `rotateY(+Math.PI/2)`) + 2.5D bas-relief head (`(0.42, 0.95, 1.08)` before `rotateY(-Math.PI/2)`) + continuous camera-facing billboard tracking (`Math.atan2(dx, dz)`) so characters stay in crisp 2.5D relief from every camera angle while catching real 3D specular highlights. |

* Record `visual_style: "ink_Style_3d"` or `"ink_style_2.5D"` in `01_brief_and_choreography.md` and `.skill_state/project.json`.
* Read the chosen `.skill_refs/*.html` file before generating `scene.html` and match its rendering rules **1:1** (Section 6).

### Step 1C — Language

**"Language: English (default), Tagalog, or Taglish? You can also type another language."**

| Pick | Narration | On-screen labels |
| :--- | :--- | :--- |
| **English (default)** | plain English | English |
| Tagalog | natural conversational Filipino | English, unless the user asks for Filipino labels |
| Taglish | Filipino grammar with English technical words, the way people speak | English |

* Write lines in the chosen language from the start (do not translate English word-for-word). Keep technical nouns in English inside Tagalog/Taglish lines.

### Step 1D — Story spine and payoff

**"Pick a spine: A) Consequence first, B) Question first, C) Myth first. Add a twist, or say 'default'."**

* Default twist = deadpan comedic payoff in the last 1 second, landing on the final two words. `none` = straight factual ending, still no summary line.

### Step 1E — Aspect ratio

**9:16 portrait** (default) or **16:9 landscape**.

### Step 1F — Duration (flexible)

**"How long? A) Fast explainer — 20 s. B) Deep explainer — 30 s. C) Story — 45 s to 1 min. Or type an exact length."**

| Tier | Length | Use it for | Clips |
| :--- | :--- | :--- | :--- |
| **Fast explainer** | 20 s (default) | science, one mechanism, one "why" | 4 clips × 5 s |
| **Deep explainer** | 30 s | a mechanism with two causes, an engineering failure, a build | 6 clips × 5 s |
| **Story** | 45 s to 1 min | myths, fables, history, an origin, a chain of events | 9–12 clips × 5 s |

* A story is not a stretched explainer: add real narrative steps (attempt, setback, second cause, cost, turn, proof), never silence padding.

### Step 1G — Resolution

**"Resolution: 720p (default, fast) or 1080p (slower, bigger)?"**

| Pick | 9:16 | 16:9 |
| :--- | :--- | :--- |
| **720p (default)** | 720 × 1280 | 1280 × 720 |
| 1080p | 1080 × 1920 | 1920 × 1080 |

* Optional `--supersample 2` renders at double size and downscales via `lanczos` for extra crisp ink outlines.
* File name always states resolution: `<slug>_720p.mp4` or `<slug>_1080p.mp4`.

Confirm in one short block: topic, angle source, visual style (`ink_Style_3d` or `ink_style_2.5D`), language, spine + twist, aspect, duration, resolution. Start Phase 3 after the user says go.

---

## 3 PHASE 2 — IDEA RESEARCHER (6 LANES, NEVER RUNS OUT)

Pitch 5 ideas, each from a **different lane** where possible. Always append: **"Pick 1–5, or type 'reroll' for 5 new ideas from other lanes."** If the user types their own topic at any point, switch immediately to **Step 1A-Own**.

### The 6 lanes

1. **Body & physics "what if"** — a harmless action that starts a physical chain in a body or a room.
2. **Weird history: habits, tools, tactics** — real practices that look wrong until you see the reason.
3. **Hidden engineering & architecture** — objects, buildings, and machines whose shape hides a job (gets full engineering plate treatment in Section 7.1).
4. **Nature's mechanisms** — animals, insects, plants, weather, geology, at ground scale.
5. **Fables, myths & folklore as a physical claim** — take a myth and test the real physical mechanism behind it (Sirens' song, Gordian knot, Icarus' wings, Minotaur's maze, will-o'-the-wisp, sword in the stone, troll bridges, thunderbolts).
6. **Origins & everyday deep-history** — the physical reason a common object has its exact shape or standard.

### Depth bar & No-Repeat Ledger

* Every idea needs: a testable premise, two-step mechanism minimum, one surprising number/limit, and a last-second visual payoff.
* Read `topic_ledger.json` (`{ "used": [{ "slug", "lane", "angle", "date" }] }`) before every pitch and never repeat used slugs or angles.
* Ban overused tropes (bombardier beetle, pistol shrimp, mantis shrimp, woodpecker, cordyceps, Victorian arsenic wallpaper) and microscopic dives (stay at ground scale with macro push-ins and cross-sections).

---

## 4 PHASE 3 — NARRATION CHAIN FIRST (then audio, then scene)

### 4.1 Word and time budget

* **12–15 words per 5 s clip** in English; **9–12 words per 5 s clip** in Tagalog or Taglish. Trust the measured trimmed VO duration.

| Length | English words | Tagalog or Taglish words |
| :--- | :--- | :--- |
| 20 s (fast explainer) | 48–60 | 38–48 |
| 30 s (deep explainer) | 72–90 | 58–72 |
| 45 s (story) | 108–135 | 86–108 |
| 60 s (story) | 144–180 | 115–144 |

* **Speech must fill at least 82 % of each clip after dead-air trimming.** If a clip is under `4.1 s` after trimming, rewrite the line with more concrete details and re-run TTS.
* One sentence per clip; avoid stacking heavy commas that trigger artificial TTS pauses.

### 4.2 The chain (scales with length)

| Clip | Job | Rule |
| :--- | :--- | :--- |
| 1 | **Hook** — consequence already happening | No topic name, no backstory, no "imagine". Start mid-action. |
| 2 | **Reveal** — the hidden cause | Must begin "You see, if…" or "You see, when…". Name the part that fails. |
| 3 | **Escalation** — second cause, stakes rise | Add a new fact or numerical limit. Never restate Clip 2. |
| 4 | **Payoff** — result + twist on last two words | Conditional phrasing ("And if you wait…", "Usually…"). No summary lines ("That is how…"). |

* **30 s Deep Explainer:** Hook → Reveal → Escalation 1 → Rise (new fact/number) → Proof (working/failing) → Payoff.
* **45–60 s Story:** Hook → Reveal → Attempt → Setback → Second cause → Cost → Turn → Proof → Payoff.
* Keep the tone deadpan; use concrete nouns and active verbs; ban filler ("incredible", "amazing", "crazy", "shocking", "basically").

### 4.3 Sync table & Narration Visual Lock (`03_narration_visual_sync.md`)

Write `Contents/<topic-slug>-<YYYYMMDD-HHMM>/03_narration_visual_sync.md` before any scene code, splitting sentences into phrase rows with exact spoken start timestamps, bold trigger words, camera moves, and vector guide cues. Every concrete noun and active verb must appear on screen at the moment it is spoken.

---

## 5 PHASE 4 — TTS, AGGRESSIVE TWO-STAGE DEAD-AIR TRIM, TIMELINE

### 5.1 Per-clip TTS

Generate `vo_clip1.wav` … `vo_clipN.wav` inside `Contents/<topic-slug>-<YYYYMMDD-HHMM>/audio/`:

```js
async function cartesia(text, opts = {}) {
  const {
    apiKey  = process.env.CARTESIA_API_KEY || "sk_car_WVFSum1iutEgcz4XeS37a7",
    voiceId = "47c38ca4-5f35-497b-b1a3-415245fb35e1",
    modelId = "sonic-3.6",
    speed   = 1.08,
    volume  = 1.1,
    emotion = "excited",
  } = opts;
  const res = await fetch("https://api.cartesia.ai/tts/bytes", {
    method: "POST",
    headers: {
      "Cartesia-Version": "2024-06-10",
      "X-API-Key": apiKey,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      model_id: modelId,
      transcript: text,
      voice: { mode: "id", id: voiceId },
      output_format: { container: "wav", encoding: "pcm_s16le", sample_rate: 44100 },
      generation_config: { speed, volume, emotion },
    }),
  });
  if (!res.ok) throw new Error(`Cartesia ${res.status}: ${await res.text()}`);
  return Buffer.from(await res.arrayBuffer());
}
```

For Tagalog or Taglish, add `language: "tl"` when accepted; otherwise fix pronunciation via phonetic spelling in that single line only. On API/quota error, write `audio/VOICE_NOT_GENERATED.txt` and continue with foley.

### 5.2 Aggressive Two-Stage Dead-Air Trim (`tools/trim_vo.mjs`) — 99 % Silence Removal

```bash
FF=$(node -p "require('ffmpeg-static')")

# Stage 1: Normalize loudness FIRST so breath noise and speech levels are predictable,
# strip leading silence (-36dB RMS), cap internal pauses at 0.12s, reverse & strip trailing silence (-38dB RMS),
# then pad a clean 0.06s tail so cuts never click.
"$FF" -y -i "in.wav" -af "\
loudnorm=I=-16:TP=-1.5:LRA=9,\
silenceremove=start_periods=1:start_duration=0.02:start_threshold=-36dB:detection=rms,\
silenceremove=stop_periods=-1:stop_duration=0.12:stop_threshold=-36dB:detection=rms,\
areverse,\
silenceremove=start_periods=1:start_duration=0.02:start_threshold=-38dB:detection=rms,\
areverse,\
apad=pad_dur=0.06" "out.wav"

# Stage 2: Audit remaining pauses > 0.25s. If ANY pause > 0.25s survives, run a tighter -32dB pass.
"$FF" -hide_banner -i "out.wav" -af "silencedetect=n=-35dB:d=0.25" -f null - 2>&1 | grep silence_
```

* Join trimmed clips with **exact `0.14 s` silence pads** (`aevalsrc=0:d=0.14`) between clips.
* If trimmed VO is `< 80 %` of its slot (`< 4.0 s` for a 5 s clip), rewrite with 3–4 more concrete words and re-run TTS once. If longer than `clipLength - 0.25 s`, apply `atempo` (`1.04` to `1.12`).

---

## 6 PHASE 5 — 1:1 VISUAL STYLE CONSTITUTION, MOTION MODULES & WORLD DESIGN

`Contents/<topic-slug>-<YYYYMMDD-HHMM>/scene.html` is one self-contained file exposing `window.renderAt(t)`. You must obey **every rule below 1:1** to match `ink_Style_3d.html` or `ink_style_2.5D.html`.

### 6.1 Rule 1: The Two-Layer Glossy Cel + Ink Aesthetic (Non-Negotiable)

1. **3D Shader Lock:** Every solid surface (characters, clothing, hair, buildings, trees, vehicles, props, ground) **MUST** use `MeshPhongMaterial({ color, map, specular: 0xfff8e7, shininess: 58–95, flatShading: false })`. **NEVER** use `MeshStandardMaterial`, `MeshLambertMaterial`, or `flatShading: true`.
2. **2D Baked Canvas Rim-Shine & Cel-Shadow Lock:** Every `CanvasTexture` (torso outfit, face, bark, wood, walls, ground) **MUST** paint:
   * A translucent white specular rim-highlight gradient (`rgba(255, 255, 255, 0.35–0.48)` → `rgba(255, 255, 255, 0.0)`) on the lit side.
   * A soft cel-shadow band (`rgba(0, 0, 0, 0.16–0.20)`) on the opposite side.
   * Hand-inked `#090b10` stroke lines (`lineWidth: 4–6`, `lineCap: 'round'`, `lineJoin: 'round'`) with subtle quadratic midpoint jitter so seams, pockets, bricks, and bark look hand-drawn.
3. **Natural Imperfect Shapes & Sinusoidal Ink Hull Outlines:**
   * Every mesh passes through `handDrawnWobble(geo, amt, seed)` (multi-frequency macro + micro vertex displacement) so shapes are organically asymmetrical—never sterile geometric primitives.
   * Every solid mesh is wrapped in `outlined(geo, mat, thickness, seed, wobble)`, which clones the geometry, inflates vertices along normals with sinusoidal stroke jitter (`1.0 + 0.32 * Math.sin(x * 16 + y * 14 + z * 18 + seed)`), and renders it with `MeshBasicMaterial({ color: 0x090b10, side: THREE.BackSide })`.
4. **Three-Point Studio + Sky Lighting:**
   * `HemisphereLight(0xffffff, 0x64748b, 0.85)`
   * Key `DirectionalLight(0xfffbeb, 0.95)` at `(5, 11, 7)` with 2048×2048 soft shadows (`bias: -0.0005`)
   * Back Rim `DirectionalLight(0xffffff, 0.55)` at `(-6, 6, -5)` to carve bright glossy edges against the sky.

### 6.2 Rule 2: Exact Core Visual Helpers (Copy Verbatim)

```js
const inkOutlineMat = new THREE.MeshBasicMaterial({ color: 0x090b10, side: THREE.BackSide });
const pureInkMat = new THREE.MeshBasicMaterial({ color: 0x090b10 });

function glossyCel({ color = 0xffffff, map = null, specular = 0xfff8e7, shininess = 62 } = {}) {
  return new THREE.MeshPhongMaterial({ color, map, specular, shininess, flatShading: false });
}

function handDrawnWobble(geo, amt = 0.022, seed = 1) {
  const p = geo.attributes.position;
  if (!p) return geo;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const mx = Math.sin(y * 3.8 + seed * 2.1) * 0.65 + Math.cos(z * 4.2 - seed) * 0.35;
    const my = Math.cos(x * 4.1 + seed * 1.7) * 0.55;
    const mz = Math.sin(x * 3.5 + y * 3.1 + seed * 3.3) * 0.6;
    const nx = Math.sin(x * 11.3 + y * 8.7 + z * 9.1 + seed * 4.2) * 0.45;
    const ny = Math.cos(x * 9.5 - y * 12.1 + z * 8.3 + seed * 2.9) * 0.4;
    const nz = Math.sin(x * 7.9 + y * 10.6 - z * 11.4 + seed * 6.1) * 0.45;
    p.setXYZ(i, x + (mx + nx) * amt, y + (my + ny) * amt * 0.85, z + (mz + nz) * amt);
  }
  p.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}

function outlined(geo, mat, thickness = 0.018, seed = 1, wobble = 0.022) {
  if (seed > 0) handDrawnWobble(geo, wobble, seed);
  const g = new THREE.Group();
  const body = new THREE.Mesh(geo, mat);
  body.castShadow = true;
  body.receiveShadow = true;
  g.add(body);

  const hullGeo = geo.clone();
  const p = hullGeo.attributes.position, n = hullGeo.attributes.normal;
  if (p && n) {
    for (let i = 0; i < p.count; i++) {
      const j = 1.0 + 0.32 * Math.sin(p.getX(i) * 16 + p.getY(i) * 14 + p.getZ(i) * 18 + seed);
      const t = thickness * j;
      p.setXYZ(i, p.getX(i) + n.getX(i) * t, p.getY(i) + n.getY(i) * t, p.getZ(i) + n.getZ(i) * t);
    }
    p.needsUpdate = true;
  }
  g.add(new THREE.Mesh(hullGeo, inkOutlineMat));
  return g;
}

function mulberry32(seed) {
  return function () {
    seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
```

### 6.3 Rule 3: Critical UV Rotation Lock, Hair Seating & Style-Specific Character Geometry

**CRITICAL UV ALIGNMENT RULE (DO NOT VIOLATE):**
In Three.js, `LatheGeometry` places UV `u = 0.5` (the center of the front shirt/vest/tie/pocket texture) along **`-X`**, whereas `SphereGeometry` places UV `u = 0.5` (the center of the face texture) along **`+X`**.

* **Torso (`LatheGeometry`):** Always apply `bodyGeo.rotateY(+Math.PI / 2)` so the front outfit design sits dead-center on `+Z`.
* **Head (`SphereGeometry`):** Always apply `headGeo.rotateY(-Math.PI / 2)` so the face sits dead-center on `+Z`.
* **Hair & Hats:** Anchor every hair cap, lock, brim, and helmet directly to `headGroup` using the exact head radii (`hRx`, `hRy`, `hRz`), scaling hair shells `1.08–1.14×` larger than the cranium so hair and hats sit cleanly on top of the head without clipping into the eyes or floating away.

**Mode A — `ink_Style_3d` (Full 3D Comic Proportions):**

* Height `1.66–1.74 m`, `headR = 0.245 * headScale` (\~4.5–5 heads tall), `torsoH = 0.63–0.68 m`, `legLen = 0.49–0.54 m`.
* **Torso:** `LatheGeometry` capsule with `pearTaper = 1.08 - t * 0.14`, `z * 0.82`, `bodyGeo.rotateY(Math.PI / 2)`, wobble `0.024`.
* **Head:** `SphereGeometry(headR, 26, 20)` scaled `(1.09, 0.94, 0.95)`, `headGeo.rotateY(-Math.PI / 2)`, wobble `0.022`.
* **Facing:** Clamp head yaw to `±25°` toward camera; body yaw follows at `0.55 × headYaw`.

**Mode B — `ink_style_2.5D` (Camera-Facing 2.5D Bas-Relief Cutouts in a 3D World):**

* **Torso:** `LatheGeometry` capsule flattened front-to-back along local X (`x * 0.36 * pearTaper, y, z * pearTaper + slouchZ`) **before** `bodyGeo.rotateY(Math.PI / 2)`, producing a `0.36×` depth 2.5D relief cutout with full chest width and genuine 3D specular highlights.
* **Head:** `SphereGeometry(headR, 26, 20)` scaled `(0.42, 0.95, 1.08)` **before** `headGeo.rotateY(-Math.PI / 2)`, layered slightly forward at `z = 0.028` for 2.5D depth parallax.
* **Hats & Hair:** Scaled along Z (`0.45–0.56×`) to match the 2.5D relief plane (`hRx = headR * 1.08`, `hRy = headR * 0.95`, `hRz = headR * 0.42`).
* **Facing:** Continuously track the camera plane (`root.rotation.y = Math.atan2(camera.position.x - root.position.x, camera.position.z - root.position.z)`) so the 2.5D relief never turns sideways or backwards while catching dynamic 3D specular light as the camera moves.

**Shared Across Both Modes:**

* **Limbs & Pure Black Stick Feet:** Pure `#090b10` ink cylinders (`r = 0.017`), sphere joints at elbow/knee, mitten hand spheres (`r = 0.034`), and L-bent pure black stick feet (`footLen = 0.115`) with heel and toe sphere dots. **Never** build bulky 3D shoes.
* **Ground Contact Shadow:** Dark translucent `CircleGeometry(0.42, 24)` (`opacity: 0.24`) at `y = 0.01` under every character.

### 6.4 Rule 4: Live Canvas Facial Micro-Animations (Mandatory Every Frame)

Never leave faces static. Redraw the 512×512 face canvas deterministically from `t` and set `faceTex.needsUpdate = true`:

* **Blinks:** Periodic smooth blink every `~2.4 s` (`blinkCycle > 0.94`).
* **Eye Darts:** Subtle pupil/iris gaze tracking (`lookX = Math.sin(t * 0.95 + phase) * 0.65`, `lookY = Math.cos(t * 0.70 + phase) * 0.35`).
* **Brow Bounce:** Expressive brow lift (`browBounce = Math.sin(t * 2.9 + phase) * 0.5 + 0.5`).
* **Speech Phonemes:** During active VO lines, drive `mouthOpen` with multi-frequency syllable waves (`Math.max(0, Math.sin(t * 8.2 + phase)) * speechEnvelope`), switching cleanly between `smirk`, `happy`, `determined`, `shocked` (with sweat drop), and `cool` (sunglasses) at the exact beat of the reaction.

### 6.5 Rule 5: Realistic Character Motion, Posture & Action Physics (No Hopping!)

Whole-body vertical hopping or bouncing during idle or talking beats is **strictly banned**. Enforce realistic, physically grounded character kinematics:

1. **Planted Feet & Grounded Pelvis:** During standing, talking, pointing, or reacting beats, both feet remain **solidly planted at `y = 0.0`** (or seated cleanly on a chair/crate). Restrict vertical pelvis motion to subtle anatomical ribcage breathing: `pelvisGroup.position.y = baseHipY + Math.sin(t * 2.1 + phase) * 0.004` (`4 mm` max).
2. **Natural Weight-Shift & Spine Counter-Balance:** Slow, organic hip/torso weight shifts (`pelvisGroup.rotation.z = Math.sin(t * 1.15 + phase) * 0.022`, `pelvisGroup.rotation.x = Math.cos(t * 1.4 + phase) * 0.015`).
3. **Expressive Head & Conversational Arm Arcs:** Head nods/tilts on stressed words (`±0.07 rad`); arms move in smooth shoulder/elbow arcs (`±0.14 rad`), never rigid T-poses or robotic windmilling.
4. **Biomechanically Sound Action Beats:** Opposite arm-leg phase during walks/runs, knee bend on swing phase, and anticipation → contact → recoil on impacts.

### 6.6 Rule 6: Deterministic Motion & Frame-Stepping Helpers (Include in `scene.html`)

Use these deterministic, `t`-driven motion helpers so every snap, reaction, and prop motion feels crisp and physical without state drift across scrubbed frames:

```js
// 1. Damped Spring Overshoot (deterministic function of elapsed time dtSinceTrigger >= 0)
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

### 6.7 Rule 7: Atmospheric 3D Environments, Rich Color Palettes & World Scale

Build rich, stylized 3D environments (never empty planes) using the exact same glossy cel + ink-outlined style:

* **Mood & Color Contrast:**
  * **Warm / Tense / Indoor Sets (Mines, Workshops, Night Alleys):** Rich amber/gold palettes (`0x120a05` / `0x1a0e06` fog), warm `PointLight` lanterns (`0xff9a3c`), overhead `SpotLight` cones with translucent volumetric light shafts (`AdditiveBlending`), and slow-drifting golden dust `THREE.Points`.
  * **Daytime / City / Outdoor Sets:** High-saturation sky (`0x8ec3eb` or `0x9fd0f2`), warm brick (`0xb4553a`), teal storefronts (`0x1f8f86`), yellow vehicles (`0xf5c518`), crosswalks, traffic signs, and diegetic world counters/boards.
* **3-Layer Depth:** Always stage a foreground occluder (beam, cone, leaf, railing), midground subject, and background architecture/terrain silhouette.
* **Realistic World Scale Ratios:** Characters `1.66–1.74 m` tall; Tables `0.78 m` high; Cars/Vans `3.9–4.1 m` long × `1.48–1.60 m` tall; Buildings `4.4 m` per story; Trees `3.2–3.8 m` tall.

---

## 7 PHASE 5B — ANTI-CLIPPING ANIMATED VECTOR GUIDES & ANNOTATION LAYER

Every guide sign, label, vector arrow, and dimension bracket **MUST** use these 4 safeguards so text and symbols are **100 % crisp, never swallowed by 3D meshes, and dynamically animated**:

1. **Camera-Facing Billboard Anchor (`billboardGroup.quaternion.copy(camera.quaternion)`):** All text callout plates and vector badges face the camera cleanly every frame (with a gentle `±2.5°` hand-drawn tilt wobble).
2. **Non-Occluded Render Layer (`renderOrder = 999`, `depthTest: false`, `depthWrite: false`):** No 3D character, tree, wall, or car can ever swallow or slice through a sign. Anchor every sign's **leader-line origin dot** (`targetWorldPos`) at the exact surface point of the object and offset the **sign plate** radially outward into open screen space (`offset = (+0.55, +0.42, 0)` in camera-right/camera-up vectors) so the sign never covers the character's face.
3. **High-DPI Vector Canvas Signs (`512 × 256` px, Bold Ink Border + Drop Shadow):** Hard ink drop-shadow (`#090b10`, `+8px, +10px`), rounded vector plate (`borderRadius: 28`), high-contrast fill (`#fffbeb` cream or `#0f172a` dark slate for night shots), thick `8px` `#090b10` outer ink stroke + inner accent stripe, and bold uppercase typography (`56–76 px`, max 3 words).
4. **Vector Motion & Animated Flow:** Elastic `springStep` pop-in (`0.24 s` starting `0.15 s` after beat cut), continuous micro-float (`±0.025 m`), scrolling chevron flow arrow UVs (`uv.x -= dt * 1.8`), and dynamic 3D ink leader line + pulsing target ring.

### 7.1 Device Rules, Counts & Engineering Plates

* **Counts:** Clip 1 = 0 devices (focus on strong 3-layer depth). Clip 2 = at least 1 animated flow arrow or ghost shell. Clip 3 and every middle clip = at least 2 devices, including one vector callout sign. Last clip = at most 1 callout sign + comic payoff burst. **Max 6 devices in 20 s, +3 per extra 10 s.**
* **Colour Code:** Cyan `0x38bdf8` = structure, path, tension; Amber `0xfbbf24` = energy, pressure, fluid, load; Red `0xf43f5e` = stress, compression, limit, failure point.
* **Policy-safe words only:** `SURFACE LAYER`, `FLUID CUSHION`, `PRESSURE ZONE`, `UPWARD LIFT`, `LOAD PATH`, `FAILURE POINT`.
* **Engineering & Architecture Plates:** Build real ink-outlined structural members (I-beams, slabs, gusset plates, cables), show continuous load paths with animated flow arrows, include cross-section cutaways, real unit dimension brackets (`SPAN 40 M`), and a `1.70 m` character for scale.

---

## 8 PHASE 5C — CAMERA: ALWAYS ALIVE, NEVER STALE

One line: **the cut may change, a beat may stay on one action, but the camera never looks frozen.**

### 8.1 Beat Roles & Smooth `A → B` Path Interpolation

| Beat role | What changes | Camera job |
| :--- | :--- | :--- |
| `camera` | viewpoint / shot transition | hard cut or whip-pan, then smooth `A → B` dolly/arc + `fov` interpolation |
| `action` | subject acts (walks, reaches, impacts) | keep framing, add slow 6–12 % push-in so it still lives |
| `reveal` | vector guide appears, state flips, part fails | punch-in onto the change using `springStep` |
| `state` | time of day, weather, location jump | new light/environment at the cut |

* Role minimums per 20 s: at least **3 `camera`, 2 `action`, 2 `reveal`, and 1 `state` beat** (scales proportionally for 30 s, 45 s, 60 s). Keep the subject inside the middle 80 % of the frame.
* Every shot defines start/end camera vectors `(posA, posB)`, `(targetA, targetB)`, and `(fovA, fovB)` evaluated smoothly with `easeInOutCubic(u)` plus `cameraIdle(t - beatStart)`.

### 8.2 Camera Idle Life (Applied on Every Frame)

```js
function cameraIdle(t, amp = 1, seed = 7) {
  const r = mulberry32(Math.floor(seed * 97));
  const ph = [r() * 6.283, r() * 6.283, r() * 6.283];
  return {
    x: (Math.sin(t * 1.31 + ph[0]) * 0.55 + Math.sin(t * 2.71 + ph[1]) * 0.45) * 0.0045 * amp,
    y: (Math.sin(t * 1.07 + ph[1]) * 0.60 + Math.sin(t * 2.33 + ph[2]) * 0.40) * 0.0038 * amp,
    fov: Math.sin(t * 1.19 + ph[2]) * 0.32 * amp,
  };
}
// t = seconds since the last cut
```

### 8.3 Fast Track Moves, Snap Punctuation & Cut Transitions

* **Fast track / truck:** `0.6–2.5 m` in `0.22–0.38 s` with `easeOutQuart`, then hold with idle motion.
* **Crash zoom:** FOV `38` to `24` in `0.16–0.20 s` with a 2 % overshoot, then settle.
* **Whip pan & Cut Polish:** `60–110°` in `0.14–0.18 s`, or subtle `0.14 s` entry zoom-settle (`1.04 → 1.0`) at hard cuts. One snap per clip at the key reveal/failure/payoff word.
* **Cut instead of travel:** Hard cut whenever the camera would move `> 4 m`, turn `> 90°`, or pass through a wall. Use match cuts and cut-on-action.
* **Framing families:** `push-in`, `pull-out reveal`, `crash zoom`, `side track`, `fast track`, `arc orbit`, `whip pan`, `over-the-shoulder`, `top-down`, `low hero angle`, `object-level glide`, `macro push-in`, `cross-section glide`. Never repeat the same framing family on two consecutive beats.

### 8.4 Dynamic Time of Day

Jump lighting states cleanly at beat cuts (never slow random fades):

```js
const TIME_OF_DAY = {
  night:   { sky: 0x0d1526, sun: 0x9db6ff, sunI: 0.30, hemi: [0x2a3a5c, 0x0b1020], hemiI: 0.42, fog: 0x0a0f1c, fogD: 0.028, rim: 0.30, ground: 0x2c3444 },
  dawn:    { sky: 0xf3ac7c, sun: 0xffd0a6, sunI: 0.80, hemi: [0xbfcadd, 0x4a3b33], hemiI: 0.60, fog: 0xe0b493, fogD: 0.020, rim: 0.45, ground: 0x6b5a48 },
  morning: { sky: 0xcfdfec, sun: 0xfff2d8, sunI: 0.95, hemi: [0xffffff, 0x6f7686], hemiI: 0.85, fog: 0xb9c9d6, fogD: 0.016, rim: 0.55, ground: 0x8a7a63 },
  noon:    { sky: 0x8ec3eb, sun: 0xfffbeb, sunI: 1.10, hemi: [0xffffff, 0x64748b], hemiI: 0.85, fog: 0xa9c9e2, fogD: 0.012, rim: 0.50, ground: 0x9a8a6f },
  dusk:    { sky: 0xd9714f, sun: 0xffb27a, sunI: 0.78, hemi: [0xc9a394, 0x3a2b2b], hemiI: 0.55, fog: 0xcf8a68, fogD: 0.022, rim: 0.60, ground: 0x5d4a3d },
  storm:   { sky: 0x5c6672, sun: 0xb9c4cf, sunI: 0.45, hemi: [0x8e9aa8, 0x2b3038], hemiI: 0.60, fog: 0x59636f, fogD: 0.034, rim: 0.25, ground: 0x4a4f55 },
};
```

---

## 9 PHASE 6 — FOLEY, QA, EXPORT

### 9.1 Foley (`tools/make_sfx.mjs`)

44100 Hz 16-bit mono WAV the length of the video: subtle ambient bed, footsteps, contact thuds, tension creaks, vector sign pop-ins, beat cut whooshes, release pops. Duck the bed by 5 dB under speech.

### 9.2 Frame QA (`tools/render_export.mjs`)

* Playwright Chromium with `--use-gl=angle --use-angle=swiftshader --enable-webgl --ignore-gpu-blocklist`, `deviceScaleFactor: 1`, `preserveDrawingBuffer: true`.
* Capture frames into `Contents/<topic-slug>-<YYYYMMDD-HHMM>/frames/` and one frame per beat (`t = beatStart + 0.5`) into `Contents/<topic-slug>-<YYYYMMDD-HHMM>/qa_frames/`.
* Verify all 9 checks before exporting:
  1. **1:1 Visual Style Fidelity:** Matches the chosen `ink_Style_3d` or `ink_style_2.5D` reference (`MeshPhongMaterial` sheen, baked canvas rim streaks, unbroken ink outlines, centered UV orientation on torso/head, clean crown-seated hair/hats).
  2. **Grounded Realistic Motion & Acting:** Feet solidly planted at `y = 0` during idle/talking beats (no hopping), spring/anticipation/follow-through motion active, biomechanically accurate action poses, and live canvas facial animations.
  3. **Audio-Visual Sync:** On-screen action matches the spoken phrase at that exact timestamp.
  4. **Zero Swallowed Signs/Text:** Every vector label and arrow is camera-facing (`renderOrder: 999`, `depthTest: false`), legible at 720p, and never buried inside a mesh or covering a face.
  5. **3-Layer Depth & Rich Atmosphere:** Foreground occluder, midground subject, background silhouette, and matching mood lighting/particles present.
  6. **Camera Framing:** Differs from previous beat, subject inside middle 80 %.
  7. **Continuity:** Props and states carry over cleanly across cuts.
  8. **Camera Alive:** `cameraIdle()` active on every beat; no frozen frames.
  9. **Zero Dead Air:** `silencedetect` confirms 0 gaps `> 0.25 s` in `audio/narration.wav`.
* Write `Contents/<topic-slug>-<YYYYMMDD-HHMM>/04_qa_report.md`.

### 9.3 Export

```bash
FF=$(node -p "require('ffmpeg-static')")
DIR="Contents/<topic-slug>-<YYYYMMDD-HHMM>"

# 720p default, 30 fps
"$FF" -y -framerate 30 -i "$DIR/frames/frame_%04d.png" \
  -i "$DIR/audio/narration.wav" -i "$DIR/audio/env_foley.wav" \
  -filter_complex "[1:a]aresample=44100[nar];[2:a]volume=0.52,aresample=44100[fol];[nar][fol]amix=inputs=2:duration=longest:normalize=0[a]" \
  -map 0:v -map "[a]" \
  -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -movflags +faststart \
  -c:a aac -b:a 160k -shortest "$DIR/output/<slug>_720p.mp4"
```

* Verify the final MP4 with ffmpeg (duration, streams, resolution, non-silent audio).

---

## 10 FOLDER LAYOUT (`Contents/` Hierarchy)

```
<project-root>/                            # shared by every topic, installed once
├── assets/three.min.js, OrbitControls.js
├── node_modules/
├── .skill_refs/                           # canonical 1:1 visual style kits (NO threejs-skills)
│   ├── ink_Style_3d.html                  # Option A: Full 3D wobbled ink-outlined comic style
│   └── ink_style_2.5D.html                # Option B: Camera-facing 2.5D bas-relief cutout comic style
├── .skill_state/project.json              # setupVersion: "1.0.7", lastTopic, lastStyle, lastLanguage, topics
├── topic_ledger.json                      # used slugs & angles (prevents topic repeats without reading Contents/)
├── tools/                                 # shared scripts, one copy for every run
│   ├── study_reference.mjs
│   ├── tts_cartesia.mjs
│   ├── trim_vo.mjs
│   ├── build_timeline.mjs
│   ├── make_sfx.mjs
│   └── render_export.mjs
├── .refstudy/                             # reference video frame dumps
└── Contents/                              # created automatically; holds all generated topic folders
    └── <topic-slug>-<YYYYMMDD-HHMM>/      # isolated per run — NEVER read old folders inside Contents/
        ├── 01_brief_and_choreography.md   # user topic verbatim, angle source, visual_style, language, spine
        ├── 02_scene_plan.json             # beats, roles, camera keys, light state, vector device cues
        ├── 03_narration_visual_sync.md    # phrase -> on-screen event & vector guide table
        ├── 04_qa_report.md                # beat-by-beat check results
        ├── scene.html                     # 1:1 matched ink-outlined scene, renderAt(t), uses ../../assets/
        ├── audio/
        │   ├── vo_clip1.wav …             # per-clip TTS
        │   ├── narration.wav              # 2-stage trimmed + loudness-normalized (0 gaps > 0.25s)
        │   ├── env_foley.wav
        │   └── VOICE_NOT_GENERATED.txt    # only on TTS failure
        ├── qa_frames/
        ├── frames/
        └── output/<slug>_720p.mp4 | <slug>_1080p.mp4
```

*Note on relative paths inside `scene.html`:* Because `scene.html` lives two levels deep at `Contents/<topic-slug>-<YYYYMMDD-HHMM>/scene.html`, script imports point to `../../assets/three.min.js` and `../../assets/OrbitControls.js`.

---

## 11 ANTI-PATTERNS (Reject on Sight)

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| Flat matte shapes, missing rim sheen | cloned `threejs-skills` or used `MeshStandardMaterial` | Remove `threejs-skills`; obey Section 6.1 `glossyCel` + baked canvas shine 1:1 |
| Outfit front on back/side, or face on back of head | wrong `rotateY` sign on `LatheGeometry` vs `SphereGeometry` | `LatheGeometry` torso uses `rotateY(+Math.PI/2)`; `SphereGeometry` head uses `rotateY(-Math.PI/2)` |
| Hair or hats clipping into face or floating | uncalibrated hair shell dimensions | Anchor hair/hats to `headGroup` at `1.08–1.14×` `hRx/hRy/hRz` (Section 6.3) |
| Characters hopping/bouncing up and down while talking | `Math.abs(Math.sin(...))` applied to `pelvisGroup.position.y` | Keep feet planted at `y = 0`; limit vertical idle motion to `0.004 m` ribcage breath (Section 6.5) |
| Stiff, robotic character/prop reactions | linear interpolation without anticipation or spring overshoot | Use `springStep`, `squashStretch`, `anticipateSnap`, and `followThrough` (Section 6.6) |
| Signs or text half-buried in 3D meshes | 3D planes with `depthTest: true` and fixed world rotation | Use Section 7 billboarded `renderOrder: 999`, `depthTest: false` + radial offset |
| Signs cover character faces | sign centered on head/chest | Offset plate along camera-right/up away from `headGroup` + ink leader line |
| Dead-air pauses survive in voiceover | single `-45dB` trim pass + `0.35s` inter-clip gap | Use Section 5.2 two-stage `loudnorm` + `-36dB/-32dB` RMS trim + `0.14s` join gap |
| Agent reads old topics when starting a new run | running `ls`/`find` across project root | Never scan inside `Contents/`; read only `topic_ledger.json` & `.skill_state/project.json` |
| Camera looks frozen on an action beat | no idle motion | `cameraIdle()` + `A → B` path interpolation on every beat (Section 8) |

---

## 12 OUTPUT CONTRACT

When the render finishes, report in this order:

1. Full `Contents/<topic-slug>-<YYYYMMDD-HHMM>/` folder path and final MP4 path + resolution.
2. Chosen visual style (`ink_Style_3d` or `ink_style_2.5D`), duration, and word count.
3. Narration status (generated / `VOICE_NOT_GENERATED.txt`) and longest surviving voice gap (must be `≤ 0.25 s`).
4. Full clip script with timestamps and duration tier.
5. QA summary: beats checked, 1:1 visual style & grounded motion verified, vector signs verified unclipped, beats fixed.
6. Language, and setup status (`reused` or `installed`).