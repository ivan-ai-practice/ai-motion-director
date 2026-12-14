#!/usr/bin/env python3
"""
3-Point Audio Cross-Correlation Sync (Camera Video vs External Studio Mic).

Measures exact hardware offset between a camera's scratch audio track and an
external studio microphone recording at start, middle, and end, reporting both
offset and clock drift in milliseconds.

Formula output:
    cam_time = mic_time + offset_seconds
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
import numpy as np


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def load_mono(path: Path, start: float, dur: float, sr: int = 16000) -> np.ndarray:
    cmd = [
        "ffmpeg", "-v", "error",
        "-ss", f"{max(0.0, start):.4f}", "-t", f"{dur:.4f}",
        "-i", str(path),
        "-ac", "1", "-ar", str(sr), "-f", "s16le", "-",
    ]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return arr - float(np.mean(arr)) if len(arr) else arr


def estimate_offset(cam_sig: np.ndarray, mic_sig: np.ndarray, sr: int) -> tuple[float, float]:
    n = 1 << (len(cam_sig) + len(mic_sig) - 1).bit_length()
    corr = np.fft.irfft(np.fft.rfft(cam_sig, n) * np.conj(np.fft.rfft(mic_sig, n)), n)
    max_lag = len(mic_sig)
    # Positive lag means cam_sig is delayed relative to mic_sig -> cam_time = mic_time + lag
    pos = corr[:max_lag]
    neg = corr[-max_lag:]
    combined = np.concatenate([neg, pos])
    idx = int(np.argmax(combined))
    lag_samples = idx - max_lag
    denom = float(np.linalg.norm(cam_sig) * np.linalg.norm(mic_sig)) + 1e-9
    confidence = float(combined[idx] / denom)
    return lag_samples / sr, confidence


def main() -> int:
    parser = argparse.ArgumentParser(description="Measure 3-point cross-correlation sync offset between camera and external mic.")
    parser.add_argument("--camera", type=Path, required=True, help="Camera video/audio file (e.g. C0305.MP4)")
    parser.add_argument("--mic", type=Path, required=True, help="External studio mic file (e.g. RODE_01.WAV)")
    parser.add_argument("--window", type=float, default=20.0, help="Analysis window in seconds per sample point (default: 20)")
    parser.add_argument("--sr", type=int, default=16000, help="Analysis sample rate (default: 16000)")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output")
    args = parser.parse_args()

    cam_dur = probe_duration(args.camera)
    mic_dur = probe_duration(args.mic)
    shared = min(cam_dur, mic_dur)
    if shared < 6.0:
        print("Error: clips must be at least 6 seconds long for sync analysis.", file=sys.stderr)
        return 1

    win = min(args.window, max(4.0, shared * 0.25))
    points = [
        ("start", min(5.0, max(0.0, shared * 0.1))),
        ("middle", max(0.0, shared * 0.5 - win * 0.5)),
        ("end", max(0.0, shared - win - 5.0)),
    ]

    measurements = []
    for label, pos in points:
        cam_sig = load_mono(args.camera, pos, win, args.sr)
        mic_sig = load_mono(args.mic, pos, win, args.sr)
        offset_s, conf = estimate_offset(cam_sig, mic_sig, args.sr)
        measurements.append({"point": label, "at_sec": round(pos, 2), "offset_sec": round(offset_s, 4), "confidence": round(conf, 4)})

    offsets = [m["offset_sec"] for m in measurements]
    median_offset = float(np.median(offsets))
    drift_ms = round((max(offsets) - min(offsets)) * 1000.0, 2)

    result = {
        "camera": str(args.camera),
        "mic": str(args.mic),
        "offset_sec": round(median_offset, 4),
        "drift_ms": drift_ms,
        "formula": f"cam_time = mic_time + ({median_offset:+.4f})",
        "measurements": measurements,
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Camera: {args.camera.name} ({cam_dur:.2f}s) vs Mic: {args.mic.name} ({mic_dur:.2f}s)")
        for m in measurements:
            print(f"  [{m['point']:6s} @ {m['at_sec']:6.1f}s] offset = {m['offset_sec']:+.4f}s (conf={m['confidence']:.3f})")
        print(f"Formula:  {result['formula']}")
        print(f"Max drift across clip: {drift_ms:.2f} ms")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
