#!/usr/bin/env python3
"""
Deterministic 2-pass broadcast voice mastering for YouTube (-14 LUFS / -1.0 dBTP).

Applies:
  1. High-pass filter at 85 Hz (removes desk rumble / boom hum)
  2. Optional gentle downward breath expander (-13 dB below -40 dBFS)
  3. True 2-pass EBU R128 loudnorm (linear=true) to 48 kHz 16-bit PCM WAV
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def run_ffmpeg_pass1(src: Path, pre_filter: str, target_i: float, target_tp: float, target_lra: float) -> dict[str, str]:
    af = f"{pre_filter},loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json" if pre_filter else (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json"
    )
    cmd = ["ffmpeg", "-hide_banner", "-i", str(src), "-af", af, "-f", "null", "-"]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    matches = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", proc.stderr, flags=re.DOTALL)
    if not matches:
        raise RuntimeError(f"Could not parse loudnorm JSON from ffmpeg stderr:\n{proc.stderr[-800:]}")
    return json.loads(matches[-1])


def main() -> int:
    parser = argparse.ArgumentParser(description="2-pass YouTube broadcast voice mastering (-14 LUFS).")
    parser.add_argument("input", type=Path, help="Input voice file (WAV/M4A/MP3/MP4)")
    parser.add_argument("--out", "-o", type=Path, required=True, help="Output 48 kHz 16-bit PCM WAV path")
    parser.add_argument("--lufs", type=float, default=-14.0, help="Target integrated loudness in LUFS (default: -14.0)")
    parser.add_argument("--tp", type=float, default=-1.0, help="Target True Peak in dBTP (default: -1.0)")
    parser.add_argument("--lra", type=float, default=11.0, help="Target Loudness Range (default: 11.0)")
    parser.add_argument("--highpass", type=int, default=85, help="High-pass frequency in Hz (0 to disable, default: 85)")
    parser.add_argument(
        "--dsp-mic",
        action="store_true",
        help="Skip software breath expander (use when microphone hardware DSP gate/compressor is already active)",
    )
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        return 1

    chain: list[str] = []
    if args.highpass > 0:
        chain.append(f"highpass=f={args.highpass}")
    if not args.dsp_mic:
        chain.append("agate=threshold=0.01:ratio=2.5:range=0.22:attack=8:release=140:knee=3.0")
    pre_filter = ",".join(chain)

    print(f"[Pass 1/2] Measuring loudness of {args.input.name}...")
    stats = run_ffmpeg_pass1(args.input, pre_filter, args.lufs, args.tp, args.lra)
    print(f"  Measured: I={stats['input_i']} LUFS, TP={stats['input_tp']} dBTP, LRA={stats['input_lra']} LU")

    loudnorm_pass2 = (
        f"loudnorm=I={args.lufs}:TP={args.tp}:LRA={args.lra}:"
        f"measured_I={stats['input_i']}:measured_LRA={stats['input_lra']}:"
        f"measured_TP={stats['input_tp']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true"
    )
    full_af = f"{pre_filter},{loudnorm_pass2}" if pre_filter else loudnorm_pass2

    args.out.parent.mkdir(parents=True, exist_ok=True)
    print(f"[Pass 2/2] Rendering mastered 48 kHz PCM WAV -> {args.out}")
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(args.input),
        "-af", full_af,
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        str(args.out),
    ]
    subprocess.run(cmd, check=True)
    print(f"Done: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
