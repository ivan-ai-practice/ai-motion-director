#!/usr/bin/env bash
set -euo pipefail

# Scaffold a clean isolated HyperFrames 2.5D motion project
# Usage:
#   ./scripts/new-project.sh <target-dir> [--format shorts|youtube] [--theme signal-orange | --theme-dir /path/to/theme]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

if [[ $# -lt 1 ]]; then
  echo "Usage: ./scripts/new-project.sh <target-dir> [--format shorts|youtube] [--theme signal-orange] [--theme-dir /path/to/theme]"
  exit 1
fi

TARGET_DIR="$1"
shift
FORMAT="shorts"
THEME="signal-orange"
THEME_DIR=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --format|-f)    [[ $# -ge 2 ]] || { echo "Missing value for $1"; exit 1; }; FORMAT="$2"; shift 2 ;;
    --theme|-t)     [[ $# -ge 2 ]] || { echo "Missing value for $1"; exit 1; }; THEME="$2"; shift 2 ;;
    --theme-dir|-d) [[ $# -ge 2 ]] || { echo "Missing value for $1"; exit 1; }; THEME_DIR="$2"; shift 2 ;;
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
rm -rf "$TARGET_DIR/theme"
mkdir -p "$TARGET_DIR/theme"
cp -R "$THEME_DIR/." "$TARGET_DIR/theme/"
cp "$REPO_DIR/references/12-principles.md" "$TARGET_DIR/12_PRINCIPLES.md"
cp "$REPO_DIR/references/best-practices.md" "$TARGET_DIR/BEST_PRACTICES.md"
cp "$REPO_DIR/scripts/qa_frames.mjs" "$TARGET_DIR/qa_frames.mjs"

echo ""
echo "Created isolated motion workspace: $TARGET_DIR"
echo "  Format : $FORMAT"
echo "  Theme  : $THEME_DIR"
echo ""
echo "Next steps:"
echo "  1. cd \"$TARGET_DIR\" && npm install"
echo "  2. Preview built-in 2.5D demo right away: npm run preview"
echo "  3. Drop your video as input.mp4 and ask your agent to sync 2.5D beats using theme/DESIGN_SYSTEM.md and BEST_PRACTICES.md"
echo "  4. Audit frames: npm run qa  |  Render MP4: npm run render"
