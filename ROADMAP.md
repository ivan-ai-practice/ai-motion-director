# Roadmap

AI Motion Director started as a script-driven title and motion graphics workflow born from years of professional video studio work and weekly YouTube production. It is evolving into a complete, modular, **open-source AI studio production suite** built for creators and coding agents (**OpenAI Codex**, Antigravity, Claude Code, Cursor).

## North Star Vision

1. **Drop Raw Recording → Multi-Variant Pro Edit (`Pick & Ship`):**
   Hand the pipeline a raw studio recording (camera + mic + screen capture), let agents execute sync, rough cut, broadcast `-14 LUFS` mastering, DaVinci Resolve grading, and generate **multiple visual/directorial scene variants** in parallel — so the creator simply reviews the variants, picks the winning scenes, and exports.
2. **Reverse-Engineer → Verify → Share Community Motion Packs:**
   Feed in your existing videos or reference footage → automatically deconstruct cuts, pacing, transitions, and typography → reconstruct every animation as clean, reusable HyperFrames sub-compositions → run automated multi-layer verification (`hyperframes check` + independent `motion-critic` review) → share verified packs with the open-source community.

---

## Shipped

- [x] **v2.0 — Core Design Systems & Reference Deconstructor**
  - 4 isolated visual design systems (`signal-orange`, `obsidian-craft`, `olive-isometry`, `cobalt-archive`)
  - Reference video deconstructor (`scripts/deconstruct_ref.sh`) + independent `motion-critic` QA gate
- [x] **v3.0 — HyperFrames-Native Motion Engine & CI**
  - Sub-compositions (`compositions/*.html`), native shutter motion blur, `CustomEase`/`DrawSVG` kit, 30° SVG isometry, offline fonts & SFX
  - `AGENTS.md`, `CHANGELOG.md`, and automated GitHub Actions CI
- [x] **v4.0 — Full Studio Production Suite (`modules/`)**
  - **Interactive Teleprompter (`modules/teleprompter`):** CLI generator turning any Markdown/text script into a zero-dependency browser teleprompter with speed, font-size, camera cues (`CAM A` / `CAM B`), inline editing, mirror mode for teleprompter glass, and `localStorage` persistence.
  - **USB Camera Bridge & Optical Calibration (`modules/camera-bridge`):** Local HTTP/WebSocket USB bridge for Sony ZV-E10 (`pysonycam`), live browser monitor with waveform/vectorscope targets (`55–70 IRE`, `20–30° Skin Hue`, `WB G/M` tint control), and parametric 33×33×33 `.cube` LUT generator.
  - **Broadcast Audio Mastering & Speech-Driven Rough Cut (`modules/audio-editing`):** Deterministic 2-pass `loudnorm -14 LUFS` mastering CLI, 3-point FFT cross-correlation camera+mic sync, context-efficient media indexer (`media_index.py`), and SFX mixer (`sfx_mix.mjs`).
  - **DaVinci Resolve, Color Grading & Neural Rotoscoping (`modules/davinci-resolve`):** Physical active-timeline lip-sync verifier (`resolve_verify_sync.py`, `< 0.5 frame` drift tolerance), Resolve Scripting API & color grading playbook, and native Apple Vision person segmentation (`roto_person.swift` / `roto_batch.swift`).
  - **Modular Installer (`install.sh --modules`):** Install everything or pick individual studio modules (`motion`, `camera`, `teleprompter`, `audio`, `resolve`).

---

## Next Milestones (`v4.1` → `v5.0`)

### v4.1 — Real Multi-Camera Studio Showcases & Test Suite
- [ ] Film dedicated multi-camera studio demo footage specifically for this open-source project (Camera Bridge → Teleprompter → Audio Mastering → DaVinci Resolve Color → HyperFrames Motion end-to-end).
- [ ] Add automated unit/integration tests covering audio mastering metrics (`LUFS`/`TP`), cross-correlation sync accuracy, LUT math, and teleprompter output.
- [ ] Expand camera bridge presets beyond Sony ZV-E10.

### v4.2 — Reference Reverse-Engineering & Verified Community Pack Library
- [ ] Upgrade `deconstruct_ref.sh` + Mode 2 into an automated **Reference-to-Verified-Pack pipeline**: extract cuts, timing beats, typography, color worlds, and transitions from any sample clip → generate candidate HyperFrames scenes → auto-verify via `hyperframes check` + independent critic agent → export shareable community pack.
- [ ] Publish a contributor template and review checklist so creators can contribute reverse-engineered animation packs and design systems via PR.

### v5.0 — Multi-Variant Autonomous Edit & Scene Picker (`Raw Footage → Pick Scenes`)
- [ ] One-command episode orchestrator taking raw camera + mic footage through rough cut, Resolve timeline build, and **2–3 parallel directorial motion variants** per chapter.
- [ ] Interactive visual **Scene Picker** (side-by-side MP4 preview sheet with real audio and archetype tags) so the creator chooses the best takes/animations per block and triggers final assembly with zero manual timeline drudgery.
- [ ] Deep Codex / coding-agent parallel wave workflows for high-throughput scene generation, automated PR review, and multi-pass visual QA.
