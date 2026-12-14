<p align="center">
  <img src="./assets/en/hero-banner.png" alt="AI Motion Director · 2.5D Agent Skill" width="100%" />
</p>

<h1 align="center">AI Motion Director</h1>

<p align="center">
  A complete open-source <strong>HyperFrames-native</strong> AI Motion System for pro YouTube 16:9 &amp; Shorts 9:16 motion graphics — with sub-compositions, native shutter motion blur, <code>CustomEase</code> + <code>DrawSVG</code> core kit, 30° SVG isometry, local Cyrillic+Latin OFL fonts, studio micro-SFX, 4 built-in design systems, reference video deconstructor, and 2-Layer QA (<code>hyperframes check</code> + Critic Agent).
</p>

<p align="center">
  <a href="./README.md"><strong>English</strong></a> ·
  <a href="./README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v4.0.0-FF4D15?style=flat-square&labelColor=141414" alt="Version v4.0.0" />
  <img src="https://img.shields.io/badge/Stack-Studio%20Pipeline%20%2B%20HyperFrames%20%2B%20Resolve-FF4D15?style=flat-square&labelColor=141414" alt="Stack" />
  <img src="https://img.shields.io/badge/Themes-4%20Built--in%20%2B%20Custom-141414?style=flat-square" alt="Themes" />
  <img src="https://img.shields.io/badge/Agents-Codex%20CLI%20%7C%20Antigravity%20%7C%20Claude%20Code%20%7C%20Cursor-141414?style=flat-square" alt="Agents" />
  <a href="https://github.com/ivan-ai-practice/ai-motion-director/actions/workflows/ci.yml"><img src="https://github.com/ivan-ai-practice/ai-motion-director/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/License-MIT-FF4D15?style=flat-square&labelColor=141414" alt="MIT License" />
</p>

---

## Why I Build This · Maintainer's Story

Before running my own YouTube channel, I spent several years working professionally in a video production studio. I built **AI Motion Director** as a personal open-source project because I needed tools that hold up under real weekly production deadlines — not toy demos.

It started with simple script-driven title templates, grew into full motion-graphics accompaniment rendered for my own YouTube episodes, and is now evolving into a complete open-source AI studio workflow (see [ROADMAP.md](./ROADMAP.md)): from USB camera calibration, teleprompter scripts, and broadcast audio mastering to DaVinci Resolve timeline sync, color grading, and HyperFrames-native 2.5D motion.

I actively maintain and refine every rule, curve, and QA gate on real shoots and multi-camera edits so other creators, editors, and coding-agent users (**OpenAI Codex**, Antigravity, Claude Code, Cursor) can build studio-grade video pipelines locally and reproducibly.

---

## Live Output from the Built-in HyperFrames-Native 3-Act Starter

This 20 fps GIF is transcoded directly from a real `hyperframes render` of `templates/shorts-9x16/` (`signal-orange` theme, `data-motion-blur="on"`, 3 mounted `compositions/*.html` scenes, `CustomEase`, `DrawSVG`, seek-safe odometer drum, `clip-path` bar reveals, 24 fps 35mm grain, and native `<audio>` SFX track — **0 errors on `hyperframes check`**):

<p align="center">
  <img src="./assets/demo-shorts.gif" alt="Live HyperFrames-native Shorts starter rendered directly from templates/shorts-9x16" width="320" />
  <br />
  <sub><em>Intentional YouTube Shorts / Reels right-rail safe zone (right 192px &amp; bottom 440px reserved for platform icons &amp; captions).</em></sub>
</p>

---

## 4 Isolated Design Systems Out of the Box

Switch the entire visual identity of any video with a single `--theme` flag — themes never mix tokens:

<p align="center">
  <img src="./assets/en/themes-showcase.png" alt="Four built-in design systems: signal-orange, obsidian-craft, olive-isometry, cobalt-archive" width="100%" />
</p>

| Theme | Style & Best Use |
| --- | --- |
| **`signal-orange`** | Swiss Neo-Editorial (`#141414` carbon, `#F4F3EF` warm paper, `#FF4D15` signal orange, LED matrices, rising bars) |
| **`obsidian-craft`** | Apple / Linear multi-world product craft (obsidian, paper, cobalt, lavender + smoked frosted glass + 5 transitions) |
| **`olive-isometry`** | Warm olive-graphite documentary explainer (`#1B1A15`, `#E8E4D4` cream, matte orange, bold `3.5px` ink borders) |
| **`cobalt-archive`** | Deep royal cobalt (`#04289C`) + archival white (`#F3F5FA`) for technical essays and benchmark breakdowns |

---

## Complete 4-Mode Studio Workflow

<p align="center">
  <img src="./assets/en/workflow.png" alt="Moodboard to Design System to 2.5D Motion" width="100%" />
</p>

1. **Mode 1 · Pinterest → Custom Theme (`references/design-system-generator.md`):** Drop 3–8 visual references locally and let the agent synthesize an isolated `DESIGN_SYSTEM.md` + `theme.css`.
2. **Mode 2 · Reference Video → Clone Any Animation (`references/video-deconstructor.md`):** Run `./scripts/deconstruct_ref.sh ref.mp4` (pure `ffmpeg`, plus optional `rea-video` CLI integration) to extract storyboard cuts + audio waveform, dissect camera/transitions/pacing, and recreate that motion language on your own video.
3. **Mode 3 · Direct 2.5D Motion with Freedom (`references/12-principles.md`):** Instead of a prison of bans, the agent directs boldly with a virtual `#cam` rig, Anticipation, Overlapping Action, Obscuration, and 12 Motion Principles.
4. **Mode 4 · 2-Layer QA (`npm run qa` + Independent `motion-critic` Agent):** Mechanical Chromium audit + a fresh independent art-director subagent (`references/critic-agent.md`, JSON `pass/fail` across 5 lenses) BEFORE exporting final MP4.

---

## Full Studio Production Suite (`v4.0` · `modules/`)

In `v4.0`, AI Motion Director expands beyond 2.5D motion graphics into the complete studio production pipeline I use every week to shoot, master, grade, and animate real YouTube episodes:

| Module | What It Does | Entry Point |
| --- | --- | --- |
| **USB Camera Bridge & LUTs** | Live View monitor, USB camera settings & recording (Sony ZV-E10 / `pysonycam`), `55–70 IRE` / `20–30° Skin Hue` calibration, and parametric 33×33×33 `.cube` LUT generator | [`modules/camera-bridge/`](./modules/camera-bridge/README.md) |
| **Multi-Camera Teleprompter** | Zero-dependency standalone HTML teleprompter from any `.md`/`.txt` script (`[CAM A]`/`[CAM B]` cues, `M` beam-splitter mirror mode, `E` live on-set edits) | [`modules/teleprompter/`](./modules/teleprompter/README.md) |
| **Broadcast Audio & Media Index** | True 2-pass EBU R128 `-14 LUFS` / `-1.0 dBTP` mastering (`highpass 85 Hz` + breath expander), 3-point FFT camera/mic sync, compact `_index/` contact sheets & SFX mixer | [`modules/audio-editing/`](./modules/audio-editing/README.md) |
| **DaVinci Resolve & Neural Roto** | Physical active-timeline lip-sync verifier (`< 0.5 frame` drift via Resolve Scripting API), color grading & `.otio` playbook, plus native Apple Vision person rotoscoping (Swift) | [`modules/davinci-resolve/`](./modules/davinci-resolve/README.md) |
| **HyperFrames Motion Engine** | Sub-compositions (`compositions/*.html`), native motion blur, `CustomEase` + `DrawSVG` kit, 30° SVG isometry, 4 isolated themes & 2-Layer QA | [`SKILL.md`](./SKILL.md) |

---

## Built-in HyperFrames-Native Pro Toolkit (`core/` + `assets/`)

- **Official HyperFrames Architecture (`references/hyperframes-contract.md`):** Thin root `index.html` + modular `<template>` sub-compositions (`compositions/*.html`), `data-fps="30"`, `data-composition-variables` (live re-branding in HyperFrames Studio & batch `--variables`), `data-motion-blur="on"`, and native `<audio>` SFX tracks timed `+1 frame` after visual hits.
- **Core Craft Kit (`core/`):** `motion-kit.js` (`CustomEase` curves `hfSnap`/`hfHit`/`hfWhip`/`hfSpring`/`hfCam`, seek-safe `odometer` & `countUp`, `drawAccent`, `impactRecoil`, `sheen`, 24 fps deterministic `initGrain`), `cinema-optics.css` (1px optical softbox bevels, smoked glass, 3-layer shadows, `.fx-homogenize`, `.fx-focal-blur`, `.hf-video-frame` render rules), and `iso-primitives.js` (procedural 30° SVG isometry & Bezier connector arcs).
- **Offline Assets Included (`assets/`):** Local OFL Latin + Cyrillic `.woff2` fonts (`Manrope`, `Unbounded`) + 5 dry studio micro-SFX WAVs (`whoosh`, `pop`, `click`, `tick`, `paper`).
- **2-Layer Verification (`npm run check` + Independent Critic):** Official `hyperframes check --snapshots --at-transitions` + declarative `index.motion.json` (`appearsBy`, `staysInFrame`, `keepsMoving`), checking lint, runtime, layout/safe-zones, WCAG AA contrast, readability holds, and native audio — followed by `npx hyperframes snapshot --review` + the independent `motion-critic` subagent.

---

## Automated 7-Layer HyperFrames Check + Independent Critic

<p align="center">
  <img src="./assets/en/safe-zones.png" alt="Shorts 9:16 Safe Zones and Automated QA Gate" width="100%" />
</p>

Every scaffolded project ships with `index.motion.json`, `npm run check`, and `npm run qa`, verifying all 7 HyperFrames gates before export:
- `0` lint & runtime errors (`fromTo`, `immediateRender: false`, sub-composition wiring, local assets)
- `0` layout collisions, text overlaps, or safe-zone leaks
- `0` `index.motion.json` failures (`appearsBy`, `staysInFrame`, `keepsMoving` — zero dead air)
- WCAG AA contrast (`>= 3:1` for large text) and readability holds (`>= 2.0s` closing payoff)
- Native `<audio>` SFX mix validation + transition PNG snapshots exported into `qa_frames/` for the independent **`motion-critic`** subagent (`references/critic-agent.md`)

---

## Prerequisites

- **Node.js 20+** and `npm`
- **Google Chrome, Edge, or Chromium** installed locally (used by `npm run qa` and HyperFrames)
- **ffmpeg / ffprobe** on `PATH` (for video deconstruction, duration probing, and MP4 rendering)
- **Windows users:** run `.sh` scripts in Git Bash / WSL, or copy `SKILL.md` + folders manually

---

## Quick Start

### 1. Clone and install the skill

**macOS / Linux / Git Bash:**
```bash
git clone https://github.com/ivan-ai-practice/ai-motion-director.git
cd ai-motion-director

# Install the full studio suite globally for Codex CLI, Antigravity, Claude Code & Cursor
./install.sh --target all --modules all

# Or install only HyperFrames motion (lightweight), or pick specific studio modules
./install.sh --target codex --modules motion
./install.sh --target all --modules teleprompter,camera,audio,resolve

# Or install into a specific repo (also writes .cursor/rules/ai-motion-director.mdc for Cursor)
./install.sh --target cursor --project /path/to/your-repo
```

**Windows (PowerShell manual install):**
Copy the repository folder into `%USERPROFILE%\.agents\skills\ai-motion-director` (or `.claude\skills\`, `.codex\skills\`, `.cursor\skills\`).

### 2. Scaffold and test any of the 4 themes

```bash
# Vertical Shorts / Reels (1080x1920) — pick any built-in theme
./scripts/new-project.sh ../my-short --format shorts --theme signal-orange
# Or: --theme obsidian-craft | olive-isometry | cobalt-archive

# Horizontal YouTube (1920x1080)
./scripts/new-project.sh ../my-clip --format youtube --theme obsidian-craft

cd ../my-short
npm install
npm run qa       # Verifies the built-in 3-act 2.5D demo passes with 0 errors
npm run preview  # Opens live HyperFrames preview in browser
```

### 3. Clone a reference video's motion style (Mode 2)

```bash
./scripts/deconstruct_ref.sh path/to/ref.mp4 ./deconstruct-out
```

Then ask your agent:
> *Use `ai-motion-director` Mode 2 (`references/video-deconstructor.md`). Inspect `./deconstruct-out/storyboard.jpg` and `./deconstruct-out/cuts/`, dissect the color worlds, transitions, and camera pacing, and generate a reusable theme in `./my-cloned-theme/`.*

### 4. Direct your own video (`input.mp4`) + Critic QA

Drop your raw clip into `../my-short/input.mp4` and prompt:
> *Use `ai-motion-director` Mode 3 & Mode 4. Inspect `input.mp4`, follow `12_PRINCIPLES.md` and `theme/DESIGN_SYSTEM.md`, build 4–7 dynamic 2.5D beats synced to speech, run `npm run qa` until PASS, review `qa_frames/` with an independent `motion-critic` subagent (`references/critic-agent.md`), and render MP4 via `npm run render`.*

### 5. Run the Studio Production Modules (`v4.0`)

```bash
# Build an interactive multi-camera HTML teleprompter from any Markdown script
python3 modules/teleprompter/build_teleprompter.py \
  modules/teleprompter/examples/sample-script.md --out /tmp/teleprompter.html --open

# Launch USB Camera Bridge & generate parametric 33x33x33 .cube studio LUTs
./modules/camera-bridge/start.sh
python3 modules/camera-bridge/generate_luts.py

# Measure exact camera-to-mic sync offset & master voice to -14 LUFS
python3 modules/audio-editing/sync_offset.py --camera cam.mp4 --mic mic.wav
python3 modules/audio-editing/master_voice.py raw_voice.wav --out Master_14LUFS.wav

# Verify physical lip-sync (< 0.5 frame drift) on the active DaVinci Resolve timeline
python3 modules/davinci-resolve/resolve_verify_sync.py
```

---

## Agent Compatibility

| Agent / Tool | Install Path (`install.sh`) | Native Video/Audio | Automated `npm run qa` | Independent Critic Subagent |
| --- | --- | :---: | :---: | :---: |
| **Antigravity** | `~/.agents/skills/ai-motion-director` | Yes | Yes | Yes (`flash` subagent) |
| **Codex CLI** | `~/.codex/skills/ai-motion-director` | Yes | Yes | Yes |
| **Claude Code** | `~/.claude/skills/ai-motion-director` | Frame-based | Yes | Yes |
| **Cursor** | `~/.cursor/skills/` + `.cursor/rules/*.mdc` | Frame-based | Yes | Secondary chat |

---

## Repository Structure

```text
ai-motion-director/
├── SKILL.md                         # Core Agent Skill (Art-Director Freedom + 4 Modes)
├── AGENTS.md                        # Repository guide & checks for Codex and coding agents
├── CHANGELOG.md                     # Version history (v2.0 -> v3.0+)
├── ROADMAP.md                       # Public roadmap toward the full studio production suite
├── install.sh                       # Installer for Codex CLI, Antigravity, Claude Code & Cursor
├── .github/workflows/ci.yml         # Automated Bash/JS/JSON/Python/installer CI checks
├── modules/                         # Full Studio Production Suite (v4.0)
│   ├── camera-bridge/               # USB Sony ZV-E10 Live View bridge, API & 3D .cube LUT generator
│   ├── teleprompter/                # Multi-camera interactive HTML teleprompter CLI + mirror mode
│   ├── audio-editing/               # 2-pass -14 LUFS mastering, 3-point sync, media_index & SFX mix
│   └── davinci-resolve/             # Resolve physical lip-sync check, grading guide & Apple Vision roto
├── core/
│   ├── motion-kit.js                # CustomEase curves, odometer, countUp, DrawSVG, 24fps grain
│   ├── cinema-optics.css            # Optical 1px bevels, smoked glass, 3-layer shadows
│   └── iso-primitives.js            # Procedural 30-degree SVG isometry & Bezier connectors
├── assets/
│   ├── demo-shorts.gif              # Real 20fps 3-act GIF rendered from templates/shorts-9x16
│   ├── fonts/                       # Offline OFL Cyrillic+Latin Manrope & Unbounded (.woff2)
│   ├── sfx/                         # 5 dry studio micro-SFX WAVs (whoosh, pop, click, tick, paper)
│   ├── en/                          # English banners, 4-theme showcase, workflow & safe-zone diagrams
│   └── ru/                          # Russian banners, 4-theme showcase, workflow & safe-zone diagrams
├── references/
│   ├── hyperframes-contract.md      # Official HyperFrames v3 sub-composition, blur & check contract
│   ├── 12-principles.md             # 12 Motion Graphics Principles + virtual #cam choreography
│   ├── best-practices.md            # 12 concrete motion & Chromium 2.5D guardrails
│   ├── critic-agent.md              # Independent Motion Critic subagent prompt & JSON schema
│   ├── design-system-generator.md   # Mode 1: Pinterest moodboard -> isolated theme.css
│   └── video-deconstructor.md       # Mode 2: Reference video -> motion language & theme cloning
├── themes/
│   ├── signal-orange/               # Swiss Neo-Editorial + 4 original styleframes
│   ├── obsidian-craft/              # 4-World Apple/Linear frosted glass system
│   ├── olive-isometry/              # Warm olive-graphite matte ink documentary system
│   └── cobalt-archive/              # Royal cobalt & archival paper essay system
├── templates/
│   ├── shorts-9x16/                 # 3-act 1080x1920 HyperFrames starter + compositions/ + index.motion.json
│   └── youtube-16x9/                # 3-act 1920x1080 HyperFrames starter + compositions/ + index.motion.json
└── scripts/
    ├── new-project.sh               # Scaffolds an isolated folder with format, theme, core/ & assets/
    ├── deconstruct_ref.sh           # Extracts storyboard, cut keyframes & waveform from any ref.mp4
    └── qa_frames.mjs                # Headless Chromium audit (safe zones, >=36px, blur-in-3D, CDN)
```

---

## Author & Links

Maintained by **Ivan · AI in Practice**:
- YouTube: [youtube.com/@ivan_ai_practice](https://www.youtube.com/@ivan_ai_practice)
- Telegram: [t.me/ivan_ai_practice](https://t.me/ivan_ai_practice)
- Materials & Community Bot: [t.me/ivan_ai_practice_bot](https://t.me/ivan_ai_practice_bot)
- Website: [ivanaipractice.ru](https://ivanaipractice.ru/)
