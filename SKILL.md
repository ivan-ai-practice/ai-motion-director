---
name: ai-motion-director
description: >-
  Complete open-source AI Video Studio & HyperFrames-native Motion System (v4.0):
  USB camera calibration & 3D LUT generator, multi-camera HTML teleprompter, 2-pass -14 LUFS broadcast audio mastering
  and 3-point cross-correlation sync, DaVinci Resolve lip-sync verification & Apple Vision rotoscoping, plus
  HyperFrames-native 2.5D motion graphics with 4 design systems and 2-Layer QA.
---

# AI Motion Director (v4.0 · Full Studio Production & HyperFrames Motion System)

> **Philosophy (HyperFrames-First + Art-Director Craft):** Lean 100% into **HyperFrames' native architecture** (sub-compositions, `data-motion-blur="on"`, `data-composition-variables`, native `<audio>` SFX tracks, `index.motion.json`, `hyperframes check`) combined with battle-tested AE-grade craft (`CustomEase`, `DrawSVG`, `MotionKit`, optical bevels, 35mm deterministic grain, 30° SVG isometry, and Transitions With A Cause).
>
> **Only 3 Hard Gates:**
> 1. Pass **`npm run check`** (`hyperframes check --snapshots --at-transitions --json`): `0` lint, runtime, layout, WCAG contrast, audio, or `index.motion.json` errors.
> 2. Respect phone legibility (`>= 36px`), `.safe-stage` (Shorts 9:16), and the speaker's face.
> 3. Pass the independent **`motion-critic` subagent** on `npx hyperframes snapshot --review` before `npm run render`.

Always read:
- [references/hyperframes-contract.md](references/hyperframes-contract.md) — exact HyperFrames architecture, `fromTo`, `immediateRender: false`, motion blur, media, audio, and `check` rules.
- [references/12-principles.md](references/12-principles.md) — 12 principles of motion graphics & camera choreography.
- [references/best-practices.md](references/best-practices.md) — 12 practical YouTube/Shorts craft rules & pitfalls.

---

## Built-in Toolkit (`core/` + `assets/` + `themes/`)

- **`core/motion-kit.js`** — GSAP 3.15+ (`CustomEase`, `DrawSVGPlugin`, `SplitText`) pro curves (`hfSnap`, `hfHit`, `hfWhip`, `hfSpring`, `hfCam`, `hfSilk`), seek-safe `odometer()` & `countUp()`, `kineticTitle()`, `drawAccent()`, `impactRecoil()`, `sheen()`, `initGrain()` (24fps deterministic 35mm grain), `mulberry32()` seeded PRNG, `stepped()` mixed-FPS collage mode.
- **`core/cinema-optics.css`** — 1px optical softbox catch-light bevels (`.fx-bevel-light`), smoked studio glass (`.fx-glass-smoked`), 3-layer shadows, specular sheen sweep, `.fx-homogenize`, `.fx-focal-blur`, and HyperFrames `.hf-video-frame` (`img.__render_frame__`) protection.
- **`core/iso-primitives.js`** — 30° procedural SVG isometric blocks (`isoStage`, `box`) and quadratic Bezier `connectorArc` with exact apex math.
- **`assets/fonts/` & `assets/sfx/`** — Local OFL Latin + Cyrillic `.woff2` (`Manrope`, `Unbounded`) + 5 dry studio micro-SFX WAVs (`whoosh`, `pop`, `click`, `tick`, `paper`) wired directly into native `<audio>` tracks.
- **4 Isolated Design Systems (`themes/`):** `signal-orange` (default), `obsidian-craft`, `olive-isometry`, `cobalt-archive`. Pick **exactly one** per video.

---

## Mode 1 · Moodboard → Custom Design System

Use when the user provides 3–8 visual references (e.g. from Pinterest) to create a new brand style.
1. Read [references/design-system-generator.md](references/design-system-generator.md).
2. Inspect every image visually and extract 4 color tokens (keeping WCAG AA `>= 3:1` for large text), font stack, backdrop texture, and 3–5 motifs into an isolated folder (`DESIGN_SYSTEM.md` + `theme.css`).
3. Scaffold with `./scripts/new-project.sh <dir> --format shorts|youtube --theme-dir <path> --fps 30`.

---

## Mode 2 · Reference Video → Clone Any Motion Language

Use when the user drops a reference video (`ref.mp4`) and wants to copy its motion language, pacing, or transitions.
1. Read [references/video-deconstructor.md](references/video-deconstructor.md).
2. Run HyperFrames native `npx hyperframes measure path/to/ref.mp4` (and/or `./scripts/deconstruct_ref.sh path/to/ref.mp4 ./deconstruct-out` for storyboard + scene-cut keyframes + waveform).
3. Visually dissect color worlds, typography, transitions (`T1..T6`), camera rhythm, speaker framing, and SFX beats into a reusable `DESIGN_SYSTEM.md` + `theme.css` + scene plan.

---

## Mode 3 · Direct & Build HyperFrames-Native Motion

1. **Scaffold:** Run `./scripts/new-project.sh <dir> --format shorts|youtube --theme <name> --fps 30`. Read `theme/DESIGN_SYSTEM.md`, `theme/theme.css`, and `references/hyperframes-contract.md`.
2. **Structure as Sub-Compositions:** Keep `index.html` thin (<120 lines) with `data-composition-variables`, `data-fps`, `data-motion-blur="on"`, mounted `compositions/*.html` scenes (`<template>`), and native `<audio>` SFX clips (each with `id` + exact `data-duration`, peaks `+1 frame` after visual hits).
3. **Choreograph with Craft:**
   - Instant strong Frame 0 (zero blank/cropped start frames).
   - Landed titles stay **dead still** (zero floating/breathing idle loops).
   - Use **Transitions With A Cause** (*Object Becomes The World*, *Carry Across*, *Iris*, *Whip* with mirrored eases).
   - Use `MotionKit.odometer()` / `countUp()` (never `onUpdate`), `clip-path` bar reveals (never squashed `scaleY`), `fromTo` with `immediateRender: false` on chained tweens, and `>= 2.0s` hold on the closing payoff.
   - Declare timing/visibility/movement assertions in `index.motion.json`.

---

## Mode 4 · 2-Layer QA Gate (`npm run check` + Independent `motion-critic`)

A scene is NOT ready for `npm run render` until BOTH gates pass:
1. **Layer 1 (HyperFrames Official Check):**
   - Run `npm run check` (`hyperframes check --snapshots --at-transitions --json`) → verify `ok: true` (`0` lint, runtime, layout, contrast, audio, and `index.motion.json` errors).
   - For vertical 9:16 projects, also verify `.safe-stage` bounds (`npm run qa`).
   - Run `npx hyperframes snapshot --review` (and optionally `npx hyperframes keyframes --shot motion.png --selector '#id'`).
2. **Layer 2 (Independent Critic Agent):**
   - Spawn a fresh critic subagent using [references/critic-agent.md](references/critic-agent.md) on a fast model, passing the review snapshot sheet, `theme/DESIGN_SYSTEM.md`, and the 1-line goal. If `verdict === "fail"`, apply `exact_fix` and re-check.
3. **Export MP4 with Native Motion Blur & SFX Mix:** Run `npm run render`.

---

## Mode 5 · End-to-End Studio Production Pipeline (`modules/`)

Use when producing a full YouTube episode or multi-camera shoot from capture to graded master before laying down HyperFrames motion graphics:

1. **Camera Setup & Calibration ([modules/camera-bridge/README.md](modules/camera-bridge/README.md)):**
   - Start `./modules/camera-bridge/start.sh` (`http://127.0.0.1:8765`), inspect `/api/snapshot`, lock face exposure at `55–70 IRE` and skin tone at `20–30° Hue` (`WB_GM` tint), or generate 33×33×33 `.cube` LUTs with `python3 modules/camera-bridge/generate_luts.py`.
2. **Multi-Camera Teleprompter ([modules/teleprompter/README.md](modules/teleprompter/README.md)):**
   - Generate a standalone browser teleprompter with `python3 modules/teleprompter/build_teleprompter.py script.md --size 44 --speed 55 --open` (add `--mirror` for beam-splitter glass).
3. **Broadcast Audio Mastering & Media Indexing ([modules/audio-editing/README.md](modules/audio-editing/README.md)):**
   - Measure camera-to-mic offset mathematically via `python3 modules/audio-editing/sync_offset.py --camera cam.mp4 --mic mic.wav`.
   - Build compact `_index/` contact sheets via `python3 modules/audio-editing/media_index.py <footage_dir>` before inspecting raw footage.
   - Master voice to YouTube broadcast loudness (`-14 LUFS` / `-1.0 dBTP`) via `python3 modules/audio-editing/master_voice.py raw.wav --out master.wav`.
4. **DaVinci Resolve Assembly, Grading & Rotoscoping ([modules/davinci-resolve/README.md](modules/davinci-resolve/README.md)):**
   - Verify active-timeline physical lip-sync (`|drift| <= 0.5 frame`, `Online Status == Online`) via `python3 modules/davinci-resolve/resolve_verify_sync.py` BEFORE final render.
   - For text-behind-speaker 2.5D motion layers on Apple Silicon, compile `modules/davinci-resolve/roto/roto_person.swift` or `roto_batch.swift` (`swiftc -O`).
   - Output the 5-file Production Master Package (`Graded_Master.mp4`, `cuts.json`, `master_transcript.json`, `master_transcript.md`, `PROJECT_README.md`) and hand off cleanly to **Mode 3 & Mode 4** (HyperFrames Motion).
