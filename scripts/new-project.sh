#!/usr/bin/env bash
set -euo pipefail

# Scaffold a clean isolated HyperFrames-native motion project
# Usage:
#   ./scripts/new-project.sh <target-dir> [--format shorts|youtube] [--theme signal-orange | --theme-dir /path/to/theme] [--fps 30]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

if [[ $# -lt 1 ]]; then
  echo "Usage: ./scripts/new-project.sh <target-dir> [--format shorts|youtube] [--theme signal-orange] [--theme-dir /path/to/theme] [--fps 25|30|60]"
  exit 1
fi

TARGET_DIR="$1"
shift
FORMAT="shorts"
THEME="signal-orange"
THEME_DIR=""
FPS="30"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --format|-f)    [[ $# -ge 2 ]] || { echo "Missing value for $1"; exit 1; }; FORMAT="$2"; shift 2 ;;
    --theme|-t)     [[ $# -ge 2 ]] || { echo "Missing value for $1"; exit 1; }; THEME="$2"; shift 2 ;;
    --theme-dir|-d) [[ $# -ge 2 ]] || { echo "Missing value for $1"; exit 1; }; THEME_DIR="$2"; shift 2 ;;
    --fps)          [[ $# -ge 2 ]] || { echo "Missing value for $1"; exit 1; }; FPS="$2"; shift 2 ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

case "$FORMAT" in
  shorts|9x16)  TEMPLATE="$REPO_DIR/templates/shorts-9x16" ;;
  youtube|16x9) TEMPLATE="$REPO_DIR/templates/youtube-16x9" ;;
  *) echo "Unknown format: $FORMAT (use shorts or youtube)"; exit 1 ;;
esac

if [[ -z "$THEME_DIR" ]]; then
  THEME_DIR="$REPO_DIR/themes/$THEME"
fi

if [[ ! -d "$THEME_DIR" ]]; then
  echo "Theme directory not found: $THEME_DIR"
  exit 1
fi

mkdir -p "$TARGET_DIR"
cp -R "$TEMPLATE/." "$TARGET_DIR/"

# Copy HyperFrames-native core kit, local OFL fonts, studio micro-SFX, and active theme
rm -rf "$TARGET_DIR/core" "$TARGET_DIR/theme" "$TARGET_DIR/assets/fonts" "$TARGET_DIR/assets/sfx"
mkdir -p "$TARGET_DIR/core" "$TARGET_DIR/theme" "$TARGET_DIR/assets/fonts" "$TARGET_DIR/assets/sfx"
cp -R "$REPO_DIR/core/." "$TARGET_DIR/core/"
cp -R "$REPO_DIR/assets/fonts/." "$TARGET_DIR/assets/fonts/"
cp -R "$REPO_DIR/assets/sfx/." "$TARGET_DIR/assets/sfx/"
cp -R "$THEME_DIR/." "$TARGET_DIR/theme/"

# Apply requested FPS if different from 30
if [[ "$FPS" != "30" ]]; then
  node -e '
    const fs = require("fs");
    const p = process.argv[1];
    const fps = process.argv[2];
    const html = fs.readFileSync(p, "utf8").replace(/data-fps="\d+"/, `data-fps="${fps}"`);
    fs.writeFileSync(p, html);
  ' "$TARGET_DIR/index.html" "$FPS"
fi

cp "$REPO_DIR/references/12-principles.md" "$TARGET_DIR/12_PRINCIPLES.md"
cp "$REPO_DIR/references/best-practices.md" "$TARGET_DIR/BEST_PRACTICES.md"
cp "$REPO_DIR/scripts/qa_frames.mjs" "$TARGET_DIR/qa_frames.mjs"

echo ""
echo "Created HyperFrames-native motion workspace: $TARGET_DIR"
echo "  Format : $FORMAT"
echo "  FPS    : $FPS"
echo "  Theme  : $THEME_DIR"
echo ""
echo "Next steps:"
echo "  1. cd \"$TARGET_DIR\" && npm install"
echo "  2. Preview in HyperFrames Studio: npm run preview"
echo "  3. Validate contract + layout + motion assertions: npm run check"
echo "  4. Render MP4 with native motion blur & SFX mix: npm run render"
