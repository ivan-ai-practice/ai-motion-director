# Changelog

All notable changes to **AI Motion Director** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [4.0.0] - 2026-12-14

### Added
- **Full Studio Production Suite (`modules/`):**
  - `modules/teleprompter/` — Zero-dependency interactive multi-camera HTML teleprompter generator (`build_teleprompter.py`) with `[CAM A]`/`[CAM B]` cues, beam-splitter glass Mirror mode (`M`), live inline editing (`E`), and `localStorage` persistence.
  - `modules/camera-bridge/` — USB camera control bridge (`server.py` for Sony ZV-E10 / `pysonycam`), live browser monitor, scope calibration playbook (`55–70 IRE`, `20–30° Skin Hue`, `WB G/M`), and parametric 33×33×33 `.cube` LUT generator (`generate_luts.py`).
  - `modules/audio-editing/` — True 2-pass `-14 LUFS` / `-1.0 dBTP` voice mastering CLI (`master_voice.py`), 3-point FFT cross-correlation camera+mic sync (`sync_offset.py`), context-saving `_index/` media contact-sheet generator (`media_index.py`), and micro-SFX mixer (`sfx_mix.mjs`).
  - `modules/davinci-resolve/` — Active-timeline physical lip-sync verifier (`resolve_verify_sync.py`, `< 0.5 frame` drift tolerance), DaVinci Resolve Scripting API & color grading playbook, and native Apple Vision neural rotoscoping (`roto_person.swift`, `roto_batch.swift`).
- **Mode 5 in `SKILL.md`:** End-to-end studio pipeline routing from capture to graded master handoff into HyperFrames motion.
- **Modular Installer (`install.sh --modules`):** Install the full studio suite (`--modules all`) or pick individual modules (`--modules motion`, `--modules teleprompter,audio,resolve`).

## [3.0.0] - 2026-12-14

### Added
- **HyperFrames-Native Architecture (`v3`):** Modular `<template>` sub-compositions (`compositions/*.html`), explicit `data-fps="30"`, `data-composition-variables`, native `data-motion-blur="on"`, and declarative `index.motion.json` QA assertions.
- **Core Craft Kit (`core/`):**
  - `core/motion-kit.js` — `CustomEase` presets (`hfSnap`, `hfHit`, `hfWhip`, `hfSpring`, `hfCam`, `hfSilk`), seek-safe `odometer()` and `countUp()`, `kineticTitle()`, `drawAccent()`, `impactRecoil()`, `sheen()`, and deterministic 24 fps 35mm grain (`initGrain()`).
  - `core/cinema-optics.css` — 1px optical softbox bevels, smoked glass panels, 3-layer studio shadows, `.fx-homogenize`, `.fx-focal-blur`, and HyperFrames video frame protection.
  - `core/iso-primitives.js` — Procedural 30-degree SVG isometry and Bezier connector arcs.
- **Offline Studio Assets (`assets/`):** Self-hosted OFL Latin + Cyrillic `.woff2` fonts (`Manrope`, `Unbounded`) and 5 dry micro-SFX WAVs (`whoosh`, `pop`, `click`, `tick`, `paper`) wired into native `<audio>` tracks.
- **Repository Governance & CI:** Added `AGENTS.md` (native Codex & agent instructions), `CHANGELOG.md`, `ROADMAP.md`, and `.github/workflows/ci.yml` automated verification pipeline.
- **Maintainer Story:** Documented the real studio production background behind the project in both English and Russian READMEs.

### Changed
- Upgraded `templates/shorts-9x16` and `templates/youtube-16x9` to multi-act sub-compositions passing `hyperframes check` with `0` errors.
- Updated `scripts/qa_frames.mjs`, `scripts/new-project.sh`, and `install.sh` for the `v3` core kit and assets.

## [2.0.0] - 2026-12-13

### Added
- Initial public release with 4 isolated design systems (`signal-orange`, `obsidian-craft`, `olive-isometry`, `cobalt-archive`).
- 12 Principles of Motion Graphics playbook, Pinterest-to-Design-System generator (Mode 1), reference video deconstructor (`scripts/deconstruct_ref.sh`, Mode 2), and independent `motion-critic` subagent gate (Mode 4).
- Cross-agent installer `install.sh` supporting Antigravity, Codex CLI, Claude Code, and Cursor.
- Bilingual `README.md` (EN) and `README.ru.md` (RU) with live GIF demo and showcase banners.
