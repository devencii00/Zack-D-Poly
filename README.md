# 🎬 Zack D. Films Low-Poly Three.js Studio (`zackd-threejs-studio`)

An autonomous AI agent skill for **Freebuff** (and compatible coding agents) that turns a single prompt—or a request for viral research—into a fully rendered, frame-inspected **2K / 1080p MP4 explainer video** built in faceted, bevel-edged low-poly **Three.js**.

Engineered around Zack D. Films' signature pacing of **physical thought experiments, "what-if" anatomical/physics tests, and hidden functional mechanics**, this pipeline handles everything from idea research and choreography to procedural foley, **Cartesia TTS** narration, frame-by-frame visual QA, and FFmpeg video export.

---

## ✨ Key Features

- **🧠 Built-In 5-Idea Researcher:** Don't have a topic yet? Generates 5 verified, anti-cliché physical thought experiments across 4 high-retention lanes (*Body & Physics Experiments*, *Historical Tools & Habits*, *Deceptive Architecture & Mechanics*, and *Macro Biological Mechanisms*)—strictly grounded in real-world scale without microscopic blood-cell dives.
- **📐 Dynamic Aspect Ratio & Duration:** Choose **9:16 Portrait** (`1440×2560` 2K / `1080×1920` 1080p) or **16:9 Landscape** (`2560×1440` 2K / `1920×1080` 1080p), and customize runtime (defaulting to a tight **20–25s / 4 × 5s** beat structure with a strict **45–55 word** narration lock).
- **🎨 Faceted Low-Poly Lookdev:** Generates chamfered boxes, lofted organic meshes with baked vertex-color gradients, realistic-proportion human characters (no mannequins or clay dummies), living natural environments, solid sky-blue horizons, and a 3-tier color-coding system (Cyan cutaways/outlines, Warm Orange-Yellow pressure/flow, Red structural stress).
- **🔊 Procedural Foley + Cartesia TTS (`sonic-3.6`):** Synthesizes raw environmental and mechanical WAV foley alongside Cartesia voiceover—with a graceful `VOICE_NOT_GENERATED.txt` fallback if API credits run out so builds never stall.
- **🔍 Deterministic Frame QA & Selective Beat Regeneration:** Exposes `window.renderAt(t)` for deterministic frame capture, inspects key frames per beat for grounding, framing, and clipping issues, patches defective beats automatically, and encodes the final MP4 via FFmpeg.
- **📂 Isolated Per-Topic Output:** Every video gets its own timestamped project directory in the root folder—never overwriting previous productions.

---

## 📁 Repository & Per-Topic Structure

```text
<project-root>/
├── .freebuff/
│   └── skills/
│       └── zackd-threejs-studio/
│           └── SKILL.md                   # Master autonomous pipeline skill
├── README.md
└── <topic-slug>-<YYYYMMDD-HHMM>/          # Auto-created per video topic
    ├── 01_brief_and_choreography.md       # Fact check, hook/payoff angle, beats & VO script
    ├── 02_scene_plan.json                 # Camera keyframes, color cues & SFX timestamps
    ├── scene.html                         # Self-contained Three.js low-poly scene
    ├── audio/
    │   ├── env_foley.wav                  # Synthesized environmental & mechanical foley
    │   ├── narration.wav                  # Cartesia sonic-3.6 voiceover (when credits available)
    │   └── VOICE_NOT_GENERATED.txt        # Fallback notice + script if TTS credits run out
    ├── qa_frames/                         # Captured PNG frames for visual QA inspection
    ├── scripts/
    │   ├── tts_cartesia.mjs               # Cartesia TTS generator with fallback handling
    │   ├── make_sfx.mjs                   # Procedural WAV foley synthesizer
    │   └── render_export.mjs              # Playwright WebGL capture + beat re-render + FFmpeg mux
    └── output/
        └── <topic-slug>_<2k|1080p>.mp4    # Final exported video
```

---

## 🚀 Quick Start

### 1. Install the Skill
Place `SKILL.md` into your workspace skill directory:
```bash
mkdir -p .freebuff/skills/zackd-threejs-studio
# Copy SKILL.md into .freebuff/skills/zackd-threejs-studio/SKILL.md
```
*(Optional: Mirror to `.agents/skills/zackd-threejs-studio/SKILL.md` for cross-agent compatibility.)*

### 2. Configure Cartesia API Key (Optional)
The TTS script reads `CARTESIA_API_KEY` from your environment (or uses the configured default). If credits are exhausted or no key is available, the pipeline automatically writes `audio/VOICE_NOT_GENERATED.txt` with the exact timestamped script and continues exporting the video.

```bash
export CARTESIA_API_KEY="your_cartesia_api_key"
```

### 3. Trigger in Freebuff
Open your project root in **Freebuff** and start with either prompt:

- **Pitch 5 fresh concepts first:**
  > `Use zackd-threejs-studio and pitch me 5 concepts.`
- **Start directly from your own topic:**
  > `Use zackd-threejs-studio for: What happens if you swallow dry cinnamon.`

Follow the interactive prompt to confirm **Aspect Ratio** (`9:16` or `16:9`) and **Duration** (default `20s`), and the skill will bootstrap dependencies (`playwright`, `ffmpeg-static`, and Three.js reference guidelines), generate all assets, run visual QA, and export the `.mp4` into `output/`.

---

## 🛠️ Pipeline Phases Overview

| Phase | Stage | Output |
| :--- | :--- | :--- |
| **Phase 0** | **Autonomous Bootstrap** | Clones Three.js reference guidelines & installs `playwright` + `ffmpeg-static` if missing |
| **Phase 1** | **Interactive Intake** | Locks topic, optional payoff twist, aspect ratio (`9:16` / `16:9`), and duration |
| **Phase 2** | **Research & Scaffolding** | Generates 5 concepts (if needed) & creates isolated `<topic-slug>-<timestamp>/` folder |
| **Phase 3** | **Choreography & VO Lock** | Builds 4 × 5s continuous beats with strict 10–13 words/clip (45–55 words total) |
| **Phase 4** | **Low-Poly Three.js Scene** | Builds `scene.html` with `window.renderAt(t)`, living environment & color-coded cutaways |
| **Phase 5** | **Foley & Cartesia TTS** | Renders `env_foley.wav` + `narration.wav` (or `VOICE_NOT_GENERATED.txt` fallback) |
| **Phase 6** | **Frame QA & MP4 Export** | Inspects captured frames, re-renders defective beats, and encodes 2K/1080p `.mp4` |

---

## 📋 Requirements

- **Node.js** `v18+` (used by the agent to auto-install `playwright` and `ffmpeg-static` on first run)
- **Git** (optional; used to sync external Three.js reference rules automatically)
- **Freebuff** (or any skill-compatible AI coding agent with shell and file-system access)