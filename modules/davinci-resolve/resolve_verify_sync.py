#!/usr/bin/env python3
"""
Physical lip-sync check directly against the active DaVinci Resolve timeline.
Cross-correlates native camera audio at Resolve's actual V1 LeftOffset against
A1 mastered audio across start, middle, and end clips (fails if |drift| > 0.5 frame).
"""
import argparse
import os
import subprocess
import sys
import numpy as np

# Ensure Resolve Scripting API module path is available
MODULES_DIR = "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules"
if MODULES_DIR not in sys.path:
    sys.path.insert(0, MODULES_DIR)
os.environ.setdefault("RESOLVE_SCRIPT_API", "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting")
os.environ.setdefault("RESOLVE_SCRIPT_LIB", "/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so")

import DaVinciResolveScript as dvr  # noqa: E402


def load_mono_16k(path: str, start: float, dur: float) -> np.ndarray:
    cmd = [
        "ffmpeg", "-v", "error",
        "-ss", f"{start:.4f}", "-t", f"{dur:.4f}",
        "-i", path,
        "-ac", "1", "-ar", "16000", "-f", "s16le", "-",
    ]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify physical V1 vs A1 lip-sync on active Resolve timeline.")
    parser.add_argument("--samples", type=int, default=6, help="Number of clips spread across timeline to check (default: 6)")
    parser.add_argument("--max-frames", type=float, default=0.5, help="Max allowed drift in frames (default: 0.5)")
    args = parser.parse_args()

    resolve = dvr.scriptapp("Resolve")
    if resolve is None:
        print("ERROR: Cannot connect to DaVinci Resolve (is it running without modal dialogs?)", file=sys.stderr)
        return 2

    proj = resolve.GetProjectManager().GetCurrentProject()
    tl = proj.GetCurrentTimeline()
    assert tl is not None, "No active timeline in Resolve"

    fps = float(tl.GetSetting("timelineFrameRate") or proj.GetSetting("timelineFrameRate") or 25.0)
    tl_start = tl.GetStartFrame()
    v1 = tl.GetItemListInTrack("video", 1) or []
    a1 = tl.GetItemListInTrack("audio", 1) or []
    assert v1 and a1, f"Missing items: V1={len(v1)}, A1={len(a1)}"

    v1_span = v1[-1].GetEnd() - v1[0].GetStart()
    a1_span = a1[-1].GetEnd() - a1[0].GetStart()
    print(f"Timeline: {tl.GetName()} ({fps:g} fps) | V1={len(v1)} clips (span={v1_span}f) | A1={len(a1)} clips (span={a1_span}f)")
    if v1_span != a1_span:
        print(f"FAIL: Timeline span mismatch V1={v1_span}f vs A1={a1_span}f!")
        return 1

    # Assume single mastered A1 WAV or map clip time to A1 item
    a1_item = a1[0]
    a1_path = a1_item.GetMediaPoolItem().GetClipProperty("File Path")
    a1_left_s = a1_item.GetLeftOffset() / fps
    a1_start_f = a1_item.GetStart()

    # Pick spread indices including first and last 2 clips
    n_v1 = len(v1)
    if n_v1 <= args.samples:
        idxs = list(range(n_v1))
    else:
        idxs = sorted(set(
            [0, n_v1 - 2, n_v1 - 1]
            + [int(round(i * (n_v1 - 1) / (args.samples - 1))) for i in range(args.samples)]
        ))

    max_err_frames = 0.0
    failed = False
    for idx in idxs:
        item = v1[idx]
        mp_item = item.GetMediaPoolItem()
        mp4_path = mp_item.GetClipProperty("File Path")
        if mp_item.GetClipProperty("Online Status") != "Online":
            print(f"FAIL: V1[{idx:02d}] {mp_item.GetName()} is NOT Online!")
            failed = True
            continue
        tl_in_f = item.GetStart() - tl_start
        dur_s = item.GetDuration() / fps
        src_in_s = item.GetLeftOffset() / fps
        a1_pos_s = a1_left_s + (item.GetStart() - a1_start_f) / fps
        test_dur = min(dur_s, 8.0)
        if test_dur < 1.0:
            continue

        a_master = load_mono_16k(a1_path, a1_pos_s, test_dur)
        pad = 0.5
        c_start = max(0.0, src_in_s - pad)
        actual_pad = src_in_s - c_start
        a_cam = load_mono_16k(mp4_path, c_start, test_dur + 2 * pad)
        nfft = 1 << (len(a_cam) + len(a_master) - 1).bit_length()
        corr = np.fft.irfft(np.fft.rfft(a_cam, nfft) * np.conj(np.fft.rfft(a_master, nfft)), nfft)
        bi = int(np.argmax(corr[:len(a_cam)]))
        err_sec = (bi / 16000.0) - actual_pad
        err_ms = err_sec * 1000.0
        err_frames = err_sec * fps
        peak = float(corr[bi] / (np.linalg.norm(a_master) * np.linalg.norm(a_cam[bi:bi + len(a_master)]) + 1e-9))
        max_err_frames = max(max_err_frames, abs(err_frames))
        status = "OK" if abs(err_frames) <= args.max_frames else "DRIFT!"
        if status != "OK":
            failed = True
        m, s = divmod(tl_in_f / fps, 60)
        print(f"  [{status}] V1[{idx:02d}] @ {int(m):02d}:{s:05.2f} ({mp_item.GetName()}, dur={dur_s:5.2f}s): err={err_ms:+6.2f} ms ({err_frames:+.2f} f), corr={peak:.3f}")

    if failed:
        print(f"FAIL: Max drift {max_err_frames:.2f} frames exceeds threshold {args.max_frames} frames!")
        return 1
    print(f"PASS: All checked clips synced within {max_err_frames:.2f} frames (<= {args.max_frames} f).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
