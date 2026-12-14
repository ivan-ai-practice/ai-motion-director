# Module: DaVinci Resolve, Color Grading & Neural Rotoscoping (`modules/davinci-resolve`)

Battle-tested DaVinci Resolve Studio automation, physical active-timeline lip-sync verification, color grading SOP, and native Apple Neural Engine person rotoscoping.

## Tools Included

| File | Purpose |
| --- | --- |
| `resolve_verify_sync.py` | Physical lip-sync check directly against the active DaVinci Resolve timeline (`V1` native camera audio vs `A1` mastered audio across start/middle/end; fails if `|drift| > 0.5 frame` or `Media Offline`) |
| `roto/roto_person.swift` | Native macOS Apple Vision (`VNGeneratePersonSegmentationRequest`) single-frame person mask generator |
| `roto/roto_batch.swift` | High-speed batch PNG person-mask generator on Apple Neural Engine for 2.5D text-behind-speaker layers |

## 1. Connecting to DaVinci Resolve Scripting API (macOS)

```bash
PYTHONPATH="/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting/Modules" \
RESOLVE_SCRIPT_API="/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting" \
RESOLVE_SCRIPT_LIB="/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so" \
python3 modules/davinci-resolve/resolve_verify_sync.py
```

## 2. Battle-Tested Resolve API Gotchas

1. **Modal dialogs silently block the API.** If `resolve.GetCurrentPage()` or write calls return `None`, close any open modal dialog (Project Manager, notifications, etc.) inside Resolve first.
2. **`endFrame` in `AppendToTimeline` is exclusive.** Always pass `"endFrame": start_f + dur_f` (NOT `start_f + dur_f - 1`). Off-by-one subtraction accumulates ~2 seconds of lip-sync drift across 50+ cuts.
3. **`.otio` paths with spaces can cause `Media Offline`.** If `mp.ImportTimelineFromFile(otio_path)` returns `None` or offline clips, build the timeline directly from online Media Pool clips via `mp.CreateEmptyTimeline()` + `mp.AppendToTimeline()` with explicit `mediaType` (`1` video / `2` audio) and `recordFrame`.
4. **Always run physical waveform verification BEFORE rendering:**
   ```bash
   python3 modules/davinci-resolve/resolve_verify_sync.py --samples 6 --max-frames 0.5
   ```
   Pair this with exporting 1 still frame (`GrabStill` + `ExportStills`) and inspecting it visually to confirm zero `Media Offline` cards and proper LUT/vignette application.
5. **PNG overlay duration default (5 seconds):** Static PNG overlays (such as a 4K soft studio vignette on `V2`) default to 5 seconds on insert. Immediately call `v2_item.SetEnd(tl_start + total_frames)` and assert `v2_item.GetDuration() == total_frames`.

## 3. Studio Color Grading Workflow (Clean Rec.709 Base)

- Group all A-cam clips into a **Color Group** (`Camera_A`) so adjustments propagate cleanly across every cut.
- **Node 1:** Apply your 33×33×33 `.cube` studio LUT (generated via `modules/camera-bridge/generate_luts.py` or your custom studio grade) at calibrated intensity (typically 35–50% over clean instrument-checked Rec.709).
- **Track `V2`:** Optional 4K transparent-center soft studio vignette (`14–18%` edge falloff) stretched across the full timeline.

## 4. Production Master Package (Handoff to HyperFrames Motion)

After rendering the graded master from DaVinci Resolve, keep these 5 files together in the episode render folder so your AI motion agent has zero guesswork:
1. `<Episode>_Graded_Master.mp4` (4K, graded + mastered `-14 LUFS` audio)
2. `cuts.json` (exact timeline cut boundaries)
3. `master_transcript.json` (word-level timestamps recalculated for the graded master)
4. `master_transcript.md` (human-readable transcript grouped by chapter/cut)
5. `PROJECT_README.md` (episode brief & visual style passport for the motion agent)

## 5. Native Apple Vision Rotoscoping (macOS Apple Silicon)

Compile once with Xcode Command Line Tools:

```bash
swiftc -O modules/davinci-resolve/roto/roto_person.swift -o /usr/local/bin/roto_person
swiftc -O modules/davinci-resolve/roto/roto_batch.swift -o /usr/local/bin/roto_batch

# Single frame mask
roto_person frame.png mask.png

# Batch sequence of frames (for placing kinetic titles behind the speaker)
roto_batch ./frames_in ./masks_out
```
