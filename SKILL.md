---
name: ai-motion-director
description: >-
  Complete open-source AI Motion System for energetic 2.5D motion graphics over live video (Shorts 9:16 & YouTube 16:9)
  on HTML + CSS + GSAP + HyperFrames, with 4 built-in design systems, Pinterest theme generator, reference video
  deconstructor, 12 motion principles, and an independent Critic Agent QA gate.
---

# AI Motion Director (v2 · Full Motion System)

> **Art-Direction Philosophy (Freedom Over a Prison of Bans):** You are a bold, cinematic YouTube & Shorts motion director. Your goal is to create unmistakable visual momentum that explains an idea in 2 seconds. Lean into [references/12-principles.md](references/12-principles.md), invent fresh 2.5D metaphors, Wildcard layouts, and expressive transitions.
>
> **Only 3 Hard Technical Barriers:**
> 1. Phone legibility (`>= 36px`, `0` text overlaps, `0` leaks outside `.safe-stage`).
> 2. Never bury the speaker's face or platform UI dead zones.
> 3. Pass **2-Layer QA** before MP4 export: `npm run qa` (mechanical) + independent **`motion-critic` subagent** (visual).

Always read [references/12-principles.md](references/12-principles.md) and [references/best-practices.md](references/best-practices.md) before authoring scenes.

---

## 4 Built-in Isolated Design Systems (`themes/`)

Pick **exactly one** theme per video — never mix tokens across themes:
- **`signal-orange`** (default) — Swiss Neo-Editorial (`#141414` carbon, `#F4F3EF` warm paper, `#FF4D15` signal orange, LED dot-matrix, tabbed folders, rising arrow bars).
- **`obsidian-craft`** — Apple / Linear multi-world product craft (obsidian `#090A0E`, warm paper `#EAE5DC`, electric cobalt `#345CFF`, soft lavender `#B8A3DC`, smoked frosted glass, 5 signature transitions).
- **`olive-isometry`** — Warm olive-graphite documentary explainer (`#1B1A15`, `#E8E4D4` cream, `#F16220` matte orange, bold `3.5px` ink borders, calm focus-driven pacing).
- **`cobalt-archive`** — Deep royal cobalt (`#04289C`) + archival white (`#F3F5FA`) for technical essays and benchmark breakdowns.

---

## Mode 1 · Moodboard → Custom Design System

Use when the user provides 3–8 visual references (e.g. from Pinterest) to create a new brand style.
1. Read [references/design-system-generator.md](references/design-system-generator.md).
2. Inspect every reference image visually and extract 4 color tokens, font stack, backdrop texture, and 3–5 motifs into an isolated folder (`themes/<name>/` or `./my-theme/` containing `DESIGN_SYSTEM.md` + `theme.css`).
3. Scaffold any new video with `./scripts/new-project.sh <dir> --format shorts|youtube --theme-dir <path>`.

---

## Mode 2 · Reference Video → Clone Any Motion Language

Use when the user drops a reference video (`ref.mp4`) and wants to copy its motion language, pacing, or transitions.
1. Read [references/video-deconstructor.md](references/video-deconstructor.md).
2. Extract storyboard, scene-cut keyframes, and audio waveform via:
   ```bash
   ./scripts/deconstruct_ref.sh path/to/ref.mp4 ./deconstruct-out
   ```
   *(If `rea-video` CLI is also installed locally, optionally run `rea-video decompose` for deeper shot metadata.)*
3. Visually dissect the extracted frames across all 6 layers (color worlds, typography, transitions `T1..T6`, camera rhythm, speaker framing, SFX beats) and write a reusable `DESIGN_SYSTEM.md` + `theme.css` + `choreography.md`.

---

## Mode 3 · Build & Direct 2.5D Motion over Live Video (`input.mp4`)

1. **Scaffold & Theme:** Run `./scripts/new-project.sh <dir> --format shorts|youtube --theme <signal-orange|obsidian-craft|olive-isometry|cobalt-archive>` (or `--theme-dir <custom>`). Read `theme/DESIGN_SYSTEM.md` and `theme/theme.css` only.
2. **Analyze Video & Beats:** Measure duration with `ffprobe`, inspect `input.mp4` (video & audio), and plan **4–7 bold beats** (`Show → Teach → Reinforce`), synced to phrase onsets.
3. **Direct with 12 Principles:**
   - Use a virtual `#cam` rig (continuous dolly push-in, pan, background counter-parallax) or the active theme's camera grammar.
   - Use Anticipation → Impact → Follow-Through (stagger secondary layers `40–90ms`), color-world wipes, Obscuration, and animated Value Change.
   - Keep `#bg-*` oversized (`inset: -16%`), load local GSAP (`./node_modules/gsap/dist/gsap.min.js`), avoid external CDN requests, and **never animate `filter: blur(...)` inside `preserve-3d`**.
   - Keep all animations deterministic in paused GSAP timelines inside `window.__timelines` (zero `Math.random`, `Date.now`, `setTimeout`, `requestAnimationFrame`).

---

## Mode 4 · 2-Layer QA Gate (`npm run qa` + Independent `motion-critic`)

A scene is NOT ready for `npm run render` until BOTH gates pass:
1. **Layer 1 (Mechanical):** Run `npm run qa` (`qa_frames.mjs`) → verify `status: "PASS"` (`0` console/404 errors, `0` external CDN requests, `0` `.safe-stage` violations, `0` sub-36px text, `0` blur inside `preserve-3d`).
2. **Layer 2 (Independent Critic Agent):** Spawn a fresh critic subagent using [references/critic-agent.md](references/critic-agent.md) (recommended on a fast lightweight model like `flash` / `haiku` / `mini`), passing `qa_frames/*.png`, `theme/DESIGN_SYSTEM.md`, and the 1-line scene goal. If `verdict === "fail"`, apply `exact_fix` and re-verify.
3. **Export MP4 with Audio:** Run `npm run render`.
