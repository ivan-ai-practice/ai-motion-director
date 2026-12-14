# Module: USB Camera Bridge & Optical Calibration (`modules/camera-bridge`)

Local USB camera controller (built for Sony ZV-E10 over PTP/SDIO via `pysonycam`) with a browser Live View monitor, real-time scopes, an agent-friendly HTTP API, and a parametric 33×33×33 `.cube` LUT generator.

## Why It Exists

Most creator workflows lose color consistency before editing even starts. This bridge lets you and your AI agent inspect live frames, verify exposure and skin-tone targets by instruments, adjust ISO / shutter / white balance / G-M tint over USB, and trigger camera recording remotely.

## Camera Prep (Sony ZV-E10)

1. `MENU` → **Network** → **Smartphone Connect** → **Off**
2. `MENU` → **Setup** → **USB Connection** → **PC Remote**
3. `MENU` → **Setup** → **USB Power Supply** → **On**
4. Exit camera menu so Live View is active on the camera screen.

> **macOS prerequisite:** install `libusb` (`brew install libusb`).

## Quick Start

```bash
chmod +x modules/camera-bridge/start.sh
./modules/camera-bridge/start.sh
```

Open **`http://127.0.0.1:8765`** in your browser.

## Agent HTTP API

| Endpoint | Purpose |
| --- | --- |
| `GET /api/status` | Current ISO, shutter, aperture, WB, color temp, focus, recording state |
| `GET /api/snapshot` | Fresh Live View JPEG frame for visual inspection by an AI agent |
| `POST /api/settings` | Set `iso`, `aperture`, `shutter_speed`, `exposure_compensation`, `white_balance`, `color_temp`, `focus_mode`, `exposure_mode`, `picture_profile` |
| `POST /api/preset/studio?mm=24&color_temp=4100&wb_gm=-4&iso=500` | Apply one-click calibrated studio preset (24mm YouTube or 18mm Shorts) |
| `POST /api/zoom/in?duration=0.35` / `POST /api/zoom/out?duration=0.18` | Step power-zoom lenses (e.g. 16–50mm PZ) |
| `POST /api/record/start` \| `stop` \| `toggle` | Start or stop SD-card recording on the camera |

## Instrument-Calibrated Studio Baseline

Verified in real 4K 25p studio shoots (`XAVC S 4K · 25p`, `PP Off` clean Rec.709, `1/50` shutter):

- **Face Exposure (Luma Waveform):** `55–70 IRE` — adjust `ISO` over USB until key-lit skin sits cleanly inside this band without clipping.
- **Skin Tone Line (Vectorscope):** `Hue 20–30°` — dial `Color Temp` and **`WB_GM`** (green/magenta tint) to cancel LED green spikes directly on the sensor instead of fighting them in post.
- **Autofocus:** `AF-C` with Human Face/Eye Priority ON, Product Showcase OFF.
- **Frame Hygiene Check:** Always inspect a fresh `/api/snapshot` before recording to verify no cables, light stands, or clipped background elements enter the frame.

## Parametric 3D LUT Generator (`generate_luts.py`)

Generate deterministic 33×33×33 `.cube` studio LUTs in `modules/camera-bridge/luts/`:

```bash
python3 modules/camera-bridge/generate_luts.py
```

These LUTs are designed to sit cleanly at 35–50% intensity over clean Rec.709 footage in DaVinci Resolve or previewed directly in the monitor UI.
