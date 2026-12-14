# Module: Interactive Studio Teleprompter (`modules/teleprompter`)

Zero-dependency generator that turns any Markdown or plain-text script into a standalone, offline HTML teleprompter built for single- and multi-camera studio shoots.

## Features

- **Multi-camera cues:** `[CAM A]` (teal) and `[CAM B]` (coral) visual markers, `#` section headers (gold), and `[PAUSE]` / `[B-ROLL]` cues (yellow).
- **Beam-splitter glass support:** Press `M` (or pass `--mirror`) to flip text horizontally for physical teleprompter glass.
- **Live on-set edits:** Press `E` to edit lines directly on set without rebuilding the file; changes, speed, and font size auto-save in `localStorage`.
- **Keyboard-first control:**
  - `Space` — Play / Pause
  - `↑` / `↓` — Increase / Decrease scroll speed (`px/sec`)
  - `A−` / `A+` — Adjust font size (`44px` default)
  - `E` — Toggle inline editing (`Esc` to exit)
  - `M` — Toggle horizontal mirror mode
  - `R` — Reset to top

## Quick Start

```bash
python3 modules/teleprompter/build_teleprompter.py \
  modules/teleprompter/examples/sample-script.md \
  --out /tmp/episode-teleprompter.html \
  --size 44 --speed 55 --open
```

Add `--mirror` when projecting onto a beam-splitter teleprompter rig.

## Script Format

```markdown
# EPISODE 01 · FULL STUDIO PIPELINE

[CAM A] Hook · Wide 24mm (pause 1s before speaking)
Most AI video demos stop at synthetic templates. Today we run a real studio shoot from camera calibration to HyperFrames motion.

[CAM B] Side Angle · Close-up 35mm
Notice how the teleprompter stays locked at 44px while the camera bridge tracks skin tone and exposure live.

[PAUSE 2s · Switch to screen recording]
```
