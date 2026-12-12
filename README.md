<p align="center">
  <img src="./assets/en/hero-banner.png" alt="AI Motion Director · 2.5D Agent Skill" width="100%" />
</p>

<h1 align="center">AI Motion Director</h1>

<p align="center">
  A complete open-source AI Motion System for energetic 2.5D motion graphics over live video (Shorts 9:16 &amp; YouTube 16:9) on HTML, GSAP, and HyperFrames — with 4 built-in design systems, Pinterest theme generator, reference video deconstructor, 12 motion principles, and an independent Critic Agent QA gate.
</p>

<p align="center">
  <a href="./README.md"><strong>English</strong></a> ·
  <a href="./README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Stack-HTML%20%2B%20GSAP%20%2B%20HyperFrames-FF4D15?style=flat-square&labelColor=141414" alt="Stack" />
  <img src="https://img.shields.io/badge/Themes-4%20Built--in%20%2B%20Custom-141414?style=flat-square" alt="Themes" />
  <img src="https://img.shields.io/badge/Agents-Antigravity%20%7C%20Claude%20Code%20%7C%20Codex%20CLI%20%7C%20Cursor-141414?style=flat-square" alt="Agents" />
  <img src="https://img.shields.io/badge/License-MIT-FF4D15?style=flat-square&labelColor=141414" alt="MIT License" />
</p>

---

## Live Output from the Built-in 3-Act Starter

This 18 fps GIF is rendered directly from `templates/shorts-9x16/index.html` using the `signal-orange` theme and **12 Principles of Motion Graphics** (`#cam` dolly push-ins, signal-orange world wipe, overlapping 2.5D layers, live counter, and expressive bar climax — zero external video required to test your setup):

<p align="center">
  <img src="./assets/demo-shorts.gif" alt="Live 2.5D Shorts starter rendered directly from templates/shorts-9x16/index.html" width="320" />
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

## Automated 4-Rule QA Gate + Independent Critic

<p align="center">
  <img src="./assets/en/safe-zones.png" alt="Shorts 9:16 Safe Zones and Automated QA Gate" width="100%" />
</p>

Every scaffolded project includes `npm run qa` (`qa_frames.mjs`), which launches headless Chromium and enforces:
- `0` console or missing-asset errors, and `0` external CDN requests
- `0` text nodes leaking outside `.safe-stage` (Shorts dead zones: top `220px`, bottom `420px`, right `160px`, left `64px`)
- `0` readable text nodes below `36px`
- `0` CSS `filter: blur(...)` animations inside `preserve-3d`
- Exports control PNGs into `qa_frames/` for the independent **`motion-critic`** subagent (`references/critic-agent.md`) to review before `npm run render`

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

# Install globally for Antigravity, Claude Code, Codex CLI & Cursor
./install.sh --target all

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
├── install.sh                       # Installer for Antigravity, Claude Code, Codex CLI & Cursor
├── assets/
│   ├── demo-shorts.gif              # Real 18fps 3-act GIF rendered from templates/shorts-9x16/index.html
│   ├── en/                          # English banners, 4-theme showcase, workflow & safe-zone diagrams
│   └── ru/                          # Russian banners, 4-theme showcase, workflow & safe-zone diagrams
├── references/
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
│   ├── shorts-9x16/                 # Working 3-act 1080x1920 2.5D HyperFrames starter
│   └── youtube-16x9/                # Working 1920x1080 2.5D HyperFrames starter
└── scripts/
    ├── new-project.sh               # Scaffolds an isolated folder with format, theme & qa_frames.mjs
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
