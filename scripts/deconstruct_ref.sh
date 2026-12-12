#!/usr/bin/env bash
set -euo pipefail

# Extract timestamped storyboard, scene-cut keyframes, and audio waveform from any reference video
# Usage:
#   ./scripts/deconstruct_ref.sh <ref.mp4> [output-dir]

if [[ $# -lt 1 ]]; then
  echo "Usage: ./scripts/deconstruct_ref.sh <path/to/ref.mp4> [output-dir]"
  exit 1
fi

INPUT="$1"
OUT_DIR="${2:-./deconstruct-out}"

if [[ ! -f "$INPUT" ]]; then
  echo "File not found: $INPUT"
  exit 1
fi

command -v ffmpeg >/dev/null 2>&1 || { echo "ffmpeg is required on PATH"; exit 1; }
command -v ffprobe >/dev/null 2>&1 || { echo "ffprobe is required on PATH"; exit 1; }

mkdir -p "$OUT_DIR/cuts"

# 1. Probe metadata
DURATION=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$INPUT")
STREAM_INFO=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,codec_name -of default=noprint_wrappers=1 "$INPUT")
cat > "$OUT_DIR/meta.txt" <<EOF
source=$INPUT
duration_s=$DURATION
$STREAM_INFO
EOF

# 2. Extract 16-tile (4x4) overview storyboard with exact frame cadence
STEP=$(awk -v d="$DURATION" 'BEGIN { s = d / 16.0; if (s < 0.1) s = 0.1; printf "%.4f", s }')
ffmpeg -y -v error -i "$INPUT" \
  -vf "fps=1/${STEP},scale=480:-2,tile=4x4:padding=8:margin=8:color=0x141414" \
  -frames:v 1 "$OUT_DIR/storyboard.jpg"

# 3. Extract scene-cut frames (threshold 0.25) + fallback 1 fps if video has smooth continuous transitions
ffmpeg -y -v error -i "$INPUT" \
  -vf "select='eq(n,0)+gt(scene,0.25)',scale=960:-2" \
  -vsync vfr "$OUT_DIR/cuts/cut_%03d.jpg"

CUT_COUNT=$(find "$OUT_DIR/cuts" -name "cut_*.jpg" | wc -l | tr -d ' ')
if [[ "$CUT_COUNT" -lt 4 ]]; then
  ffmpeg -y -v error -i "$INPUT" \
    -vf "fps=1,scale=960:-2" \
    "$OUT_DIR/cuts/sec_%03d.jpg"
fi

# 4. Extract audio waveform if audio stream exists
if ffprobe -v error -select_streams a:0 -show_entries stream=codec_type -of csv=p=0 "$INPUT" | grep -q audio; then
  ffmpeg -y -v error -i "$INPUT" \
    -filter_complex "showwavespic=s=1400x260:colors=#FF4D15|#F4F3EF" \
    -frames:v 1 "$OUT_DIR/waveform.png"
fi

echo "Deconstruction assets ready in: $OUT_DIR"
echo "  - $OUT_DIR/meta.txt (duration: ${DURATION}s)"
echo "  - $OUT_DIR/storyboard.jpg"
echo "  - $OUT_DIR/cuts/ ($(find "$OUT_DIR/cuts" -name '*.jpg' | wc -l | tr -d ' ') keyframes)"
[[ -f "$OUT_DIR/waveform.png" ]] && echo "  - $OUT_DIR/waveform.png"
echo ""
echo "Next: inspect storyboard.jpg and cuts/ with your agent using references/video-deconstructor.md"
