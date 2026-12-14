# Roadmap

AI Motion Director started as a script-driven title and motion graphics workflow born from years of professional video studio work and weekly YouTube production. It is evolving into a complete, modular, **open-source AI studio production suite** built for creators and coding agents (**Codex**, Antigravity, Claude Code, Cursor).

## Shipped

- [x] **v2.0 — Core Design Systems & Reference Deconstructor**
  - 4 isolated visual design systems (`signal-orange`, `obsidian-craft`, `olive-isometry`, `cobalt-archive`)
  - Reference video deconstructor (`scripts/deconstruct_ref.sh`) + independent `motion-critic` QA gate
- [x] **v3.0 — HyperFrames-Native Motion Engine & CI**
  - Sub-compositions (`compositions/*.html`), native shutter motion blur, `CustomEase`/`DrawSVG` kit, 30° SVG isometry, offline fonts & SFX
  - `AGENTS.md`, `CHANGELOG.md`, and automated GitHub Actions CI

## In Progress (`v4.0 — Full Studio Production Suite`)

Expanding from motion-only into the full end-to-end production pipeline used to shoot, edit, grade, and animate real YouTube episodes:

- [ ] **Module: Interactive Teleprompter (`modules/teleprompter`)**
  - CLI generator turning any Markdown/text script into a zero-dependency browser teleprompter with speed, font-size, camera cues (`CAM A` / `CAM B`), inline editing, mirror mode for teleprompter glass, and `localStorage` persistence.
- [ ] **Module: USB Camera Bridge & Optical Calibration (`modules/camera-bridge`)**
  - Local HTTP/WebSocket USB bridge for Sony ZV-E10 (`pysonycam`), live browser monitor with waveform/vectorscope targets (`55–70 IRE`, `20–30° Skin Hue`, `WB G/M` tint control), and parametric 33×33×33 `.cube` LUT generator.
- [ ] **Module: Broadcast Audio Mastering & Speech-Driven Rough Cut (`modules/audio-editing`)**
  - Deterministic FFmpeg mastering CLI (`highpass 85 Hz`, `15ms` raised-cosine crossfades, soft downward breath expander, 2-pass `loudnorm -14 LUFS`), 3-point cross-correlation camera+mic sync, and context-efficient media indexer (`media_index.py`).
- [ ] **Module: DaVinci Resolve, Color Grading & Neural Rotoscoping (`modules/davinci-resolve`)**
  - Physical active-timeline lip-sync verifier (`resolve_verify_sync.py`, `< 0.5 frame` drift tolerance), Resolve Scripting API & `.otio` playbook, 3D LUT + 4K soft vignette grading workflow, and native Apple Vision person segmentation (`roto_person.swift` / `roto_batch.swift`).
- [ ] **Modular Installer (`install.sh --modules`)**
  - Install everything or pick individual studio modules (`motion`, `camera`, `teleprompter`, `audio`, `resolve`).

## Upcoming (`v4.1+ — Real Multi-Camera Production Showcases`)

- [ ] Multi-camera studio demo episodes filmed specifically for this repository (showing Camera Bridge → Teleprompter → Audio Mastering → DaVinci Resolve Color → HyperFrames Motion end-to-end).
- [ ] Additional camera profiles beyond Sony ZV-E10 and automated Resolve MCP timeline builders.
- [ ] Expanded automated test suite covering audio mastering metrics (`LUFS`/`TP`), LUT math, and teleprompter generation.
