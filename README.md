# Zack D. Films Low-Poly Studio (`zack-d-poly` v1.1.1)

An autonomous 3D explainer video pipeline built on **Three.js**, **Playwright**, **FFmpeg**, and modular agent skills (`zack-d-poly[V1.1.1].md`, `zack-d-poly-visual.md`, `owoevan-dev/sfx-skill`, and `owoevan-dev/music-skill`). It turns a topic—or a 6-lane idea researcher pitch—into a frame-checked **720p** (default) or **1080p** MP4 explainer with dead-air-trimmed narration, 4-layer foley, and 100% instrumental background music.

---

## How to Use

Choose the setup path that fits how you want to run it:

* **Part 1 — Automatic (Clone, Load the Skill, Let It Run):** Clone the repository, add your `.env` file, point your AI agent to the skill, and let the skill handle scanning, syncing missing pieces, intake, rendering, QA, and export automatically.
* **Part 2 — Manual Setup (Environment, Skills, References & Folder Structure):** Create the `.env` file, directories, skills, visual references, and project layout yourself before running a topic.

> **Important Note on Skill Filename (`SKILL.md`):**
> By default, the master skill file is named `skills/zack-d-poly[V1.1.1].md`. Some AI agent environments require a skill file to be named `SKILL.md` inside its own skill folder (for example, `skills/zack-d-poly/SKILL.md` or `.agents/skills/zack-d-poly/SKILL.md`). If your agent requires `SKILL.md`, rename `zack-d-poly[V1.1.1].md` to `SKILL.md` and update any occurrences of `skills/zack-d-poly[V1.1.1].md` inside that file (such as in the local file scan and auto-sync steps) to match its new `SKILL.md` path.

---

## Part 1: Automatic (Clone, Run the Skill, Let It Do the Rest)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/devencii00/Zack-D-Poly.git
   cd Zack-D-Poly
   ```

2. **Set up your `.env` file (optional, for voiceover generation):**
   Copy `.env.example` to `.env` and replace the placeholder with your voiceover API key:
   ```bash
   cp .env.example .env
   ```
   *(If you skip this step or run out of credits, the pipeline automatically writes `VOICE_NOT_GENERATED.txt` and continues exporting the video with foley and instrumental music.)*

3. **Rename to `SKILL.md` (only if required by your agent):**
   If your agent only detects `SKILL.md`, move/rename `skills/zack-d-poly[V1.1.1].md` to `SKILL.md` (e.g., `skills/zack-d-poly/SKILL.md`) and update any path occurrences of `zack-d-poly[V1.1.1].md` inside it to point to your `SKILL.md` path.

4. **Invoke the skill in your agent:**
   Open the project folder in your AI agent and tell it to run `zack-d-poly`.

   * **Pitch 5 ideas from the 6 lanes:**
     > `Use zack-d-poly and pitch me 5 ideas.`
   * **Start with your own topic:**
     > `Use zack-d-poly for: [your topic here]`

5. **Let the skill run:**
   The skill checks local files first and automatically sets up or syncs what is missing—including Three.js assets, `playwright`, `ffmpeg-static`, `skills/zack-d-poly-visual.md`, `.skill_refs/` (`ink_Style_3D.html` and `ink_style_2.5D.html`), and external audio skills (`owoevan-dev/sfx-skill` and `owoevan-dev/music-skill`). It walks through the 7-step intake one question at a time, trims dead air from narration, generates layered foley and 100% instrumental background music, runs 10-point frame QA, and exports the final MP4 inside `Contents/<topic-slug>-<YYYYMMDD-HHMM>/output/`.

---

## Part 2: Manual Setup (Environment, Skills, References & Folder Structure)

If you prefer to configure the environment, skills, visual references, and folder layout manually before running a video, follow the steps below.

### 1. Create the Project & Shared Directories

From your project root, create the shared directories used across runs:

```bash
mkdir -p assets skills .skill_refs .skill_state tools .refstudy Contents
```

### 2. Configure `.env` and `.gitignore`

Create `.env.example` as a committed template:

```env
CARTESIA_API_KEY=your_api_key_here
```

Copy it to `.env` and replace the placeholder with your key:

```bash
cp .env.example .env
```

Make sure `.gitignore` excludes your local `.env` file and generated caches:

```gitignore
.env
node_modules/
.refstudy/
```

### 3. Place the Studio Skills & Visual References

Put the two studio skill files inside `skills/` and the two visual style reference files inside `.skill_refs/`:

* `skills/zack-d-poly[V1.1.1].md` *(or `skills/zack-d-poly/SKILL.md` if your agent requires `SKILL.md`)* — Master Director skill governing intake, narration trimming, camera choreography, QA, and export.
* `skills/zack-d-poly-visual.md` — Visual Style & Motion Helper governing `charGlossyMat`, 360° welded outlines, planar UVs, `+35%` facial expressions, grounded deterministic motion, and transparent 2D vector guides.
* `.skill_refs/ink_Style_3D.html` — Reference implementation for full-volume 3D ink-outlined character and world proportions.
* `.skill_refs/ink_style_2.5D.html` — Reference implementation for 2.5D bas-relief cutout characters and 3D ink environments.

You can download them directly from the repository if needed:

```bash
REPO_RAW="https://raw.githubusercontent.com/devencii00/Zack-D-Poly/main"

curl -fsSL "$REPO_RAW/skills/zack-d-poly%5BV1.1.1%5D.md" -o "skills/zack-d-poly[V1.1.1].md"
curl -fsSL "$REPO_RAW/skills/zack-d-poly-visual.md" -o "skills/zack-d-poly-visual.md"
curl -fsSL "$REPO_RAW/.skill_refs/ink_style_2.5D.html" -o ".skill_refs/ink_style_2.5D.html"
curl -fsSL "$REPO_RAW/.skill_refs/ink_Style_3D.html" -o ".skill_refs/ink_Style_3D.html"
```

*(If your agent requires `SKILL.md`, rename `skills/zack-d-poly[V1.1.1].md` to `SKILL.md` in its expected skill folder and replace occurrences of `skills/zack-d-poly[V1.1.1].md` inside the file with your new `SKILL.md` path.)*

### 4. Install External Audio Skills & Dependencies

Install the foley and instrumental music skills into your agent's skills directory, and install local runtime dependencies:

```bash
npx skills add owoevan-dev/sfx-skill -y
npx skills add owoevan-dev/music-skill -y
npm init -y && npm install playwright ffmpeg-static && npx playwright install chromium
```

Ensure Python 3.10+ with `numpy` is available for audio processing (`pip install numpy`), and keep `music-skill` set to **100% instrumental** output (no vocals or singing).

### 5. Folder Structure

Shared files live at the project root, while each generated topic gets its own isolated folder inside `Contents/`:

```text
<project-root>/
├── .env                                   # Local API keys (ignored by Git)
├── .env.example                           # Committed template for environment variables
├── .gitignore
├── assets/
│   ├── three.min.js
│   └── OrbitControls.js
├── node_modules/
├── skills/
│   ├── zack-d-poly[V1.1.1].md             # or zack-d-poly/SKILL.md if required by your agent
│   └── zack-d-poly-visual.md
├── .agents/skills/                        # external audio skills (sfx-skill & music-skill)
├── .skill_refs/
│   ├── ink_Style_3D.html
│   └── ink_style_2.5D.html
├── .skill_state/
│   └── project.json
├── topic_ledger.json
├── tools/
│   ├── study_reference.mjs
│   ├── tts_cartesia.mjs
│   ├── trim_vo.mjs
│   ├── build_timeline.mjs
│   ├── make_sfx.mjs
│   ├── make_bgm.mjs
│   └── render_export.mjs
├── .refstudy/
└── Contents/
    └── <topic-slug>-<YYYYMMDD-HHMM>/
        ├── 01_brief_and_choreography.md
        ├── 02_scene_plan.json
        ├── 03_narration_visual_sync.md
        ├── 04_qa_report.md
        ├── scene.html
        ├── audio/
        │   ├── vo_clip1.wav
        │   ├── narration.wav
        │   ├── env_foley.wav
        │   ├── bgm_instrumental.wav
        │   └── VOICE_NOT_GENERATED.txt
        ├── qa_frames/
        ├── frames/
        └── output/
            └── <slug>_720p.mp4
```

---

## Core Pipeline Stages

| Stage | What Happens | Key Outputs |
| :--- | :--- | :--- |
| **Bootstrap & Sync** | Checks `.env`, local assets, skills, `.skill_refs/`, and audio skills; fetches missing pieces | Shared root folders & `.skill_state/project.json` |
| **7-Step Intake** | Collects topic (or pitches 5 ideas from 6 lanes), style (`ink_Style_3D` or `ink_style_2.5D`), language, spine/twist, aspect ratio, duration, and resolution | `01_brief_and_choreography.md` |
| **Narration & Audio** | Writes beat-locked narration, generates voiceover, trims dead air (`<= 0.25 s`), and builds 4-layer foley + 100% instrumental BGM | `03_narration_visual_sync.md` & `audio/*.wav` |
| **3D Scene & Camera** | Builds a deterministic `window.renderAt(t)` Three.js scene with 360° outlines, grounded acting, minimal 2D vector guides, and continuous camera motion | `02_scene_plan.json` & `scene.html` |
| **QA & Export** | Captures frames, runs 10-point visual/motion/audio checks, and mixes narration, foley, and ducked instrumental BGM into MP4 | `04_qa_report.md` & `output/<slug>_<720p\|1080p>.mp4` |