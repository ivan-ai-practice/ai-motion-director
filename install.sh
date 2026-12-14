#!/usr/bin/env bash
set -euo pipefail

# Universal installer for ai-motion-director Agent Skill (v4.0 Studio Suite)
# Usage:
#   ./install.sh [--target antigravity|claude|codex|cursor|all] \
#                [--modules all|motion|teleprompter|camera|audio|resolve] \
#                [--project /path/to/repo]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="ai-motion-director"
TARGET="all"
MODULES="all"
PROJECT_DIR=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target|-t)
      [[ $# -ge 2 ]] || { echo "Missing value for $1"; exit 1; }
      TARGET="$2"
      shift 2
      ;;
    --modules|-m)
      [[ $# -ge 2 ]] || { echo "Missing value for $1"; exit 1; }
      MODULES="$2"
      shift 2
      ;;
    --project|-p)
      [[ $# -ge 2 ]] || { echo "Missing value for $1"; exit 1; }
      PROJECT_DIR="$2"
      shift 2
      ;;
    --help|-h)
      echo "Usage: ./install.sh [--target antigravity|claude|codex|cursor|all] [--modules all|motion|teleprompter,camera,audio,resolve] [--project /path/to/repo]"
      echo "  Without --project, installs globally into ~/.agents/skills, ~/.claude/skills, ~/.codex/skills, ~/.cursor/skills."
      echo "  With --project, installs inside that repository's agent skill folders (and .cursor/rules for Cursor)."
      echo "  --modules defaults to 'all' (HyperFrames motion + teleprompter + camera-bridge + audio-editing + davinci-resolve)."
      echo "  Pass '--modules motion' for the lightweight HyperFrames motion-only skill."
      exit 0
      ;;
    *)
      echo "Unknown option: $1"
      exit 1
      ;;
  esac
done

copy_modules() {
  local dest="$1"
  rm -rf "$dest/modules"
  if [[ "$MODULES" == "motion" ]]; then
    return 0
  fi

  mkdir -p "$dest/modules"
  if [[ "$MODULES" == "all" ]]; then
    cp -R "$SCRIPT_DIR/modules/." "$dest/modules/"
    return 0
  fi

  IFS=',' read -ra MOD_LIST <<< "$MODULES"
  for mod in "${MOD_LIST[@]}"; do
    case "$mod" in
      motion) ;;
      teleprompter) cp -R "$SCRIPT_DIR/modules/teleprompter" "$dest/modules/" ;;
      camera|camera-bridge) cp -R "$SCRIPT_DIR/modules/camera-bridge" "$dest/modules/" ;;
      audio|audio-editing) cp -R "$SCRIPT_DIR/modules/audio-editing" "$dest/modules/" ;;
      resolve|davinci-resolve) cp -R "$SCRIPT_DIR/modules/davinci-resolve" "$dest/modules/" ;;
      *)
        echo "Unknown module: $mod (expected: all, motion, teleprompter, camera, audio, resolve)" >&2
        exit 1
        ;;
    esac
  done
}

copy_skill() {
  local dest="$1/$SKILL_NAME"
  mkdir -p "$dest"
  cp "$SCRIPT_DIR/SKILL.md" "$dest/"
  rm -rf "$dest/references" "$dest/themes" "$dest/templates" "$dest/scripts" "$dest/core" "$dest/assets" "$dest/modules"
  cp -R "$SCRIPT_DIR/references" "$dest/"
  cp -R "$SCRIPT_DIR/themes" "$dest/"
  cp -R "$SCRIPT_DIR/templates" "$dest/"
  cp -R "$SCRIPT_DIR/scripts" "$dest/"
  cp -R "$SCRIPT_DIR/core" "$dest/"
  mkdir -p "$dest/assets"
  cp -R "$SCRIPT_DIR/assets/fonts" "$dest/assets/"
  cp -R "$SCRIPT_DIR/assets/sfx" "$dest/assets/"
  copy_modules "$dest"
  echo "Installed $SKILL_NAME (modules: $MODULES) -> $dest"
}

install_cursor_rule() {
  local rules_dir="$1"
  mkdir -p "$rules_dir"
  cat > "$rules_dir/ai-motion-director.mdc" <<'EOF'
---
description: Full studio video production suite (USB camera bridge, teleprompter, -14 LUFS broadcast audio, DaVinci Resolve sync/grading/roto) + HyperFrames 2.5D motion graphics.
globs:
alwaysApply: false
---

# AI Motion Director (Cursor Rule)

Follow the complete v4.0 studio & HyperFrames skill package installed in `.cursor/skills/ai-motion-director/`:
1. Read `.cursor/skills/ai-motion-director/SKILL.md`, `references/hyperframes-contract.md`, and `references/best-practices.md`.
2. For Mode 1 (custom theme from Pinterest references), read `references/design-system-generator.md`.
3. For Mode 2 (clone reference video motion), run `npx hyperframes measure` or `scripts/deconstruct_ref.sh`.
4. For Mode 3 & 4 (HyperFrames build + 2-layer QA), scaffold with `scripts/new-project.sh`, verify via `npm run check` + independent critic on `npx hyperframes snapshot --review`, and render via `npm run render`.
5. For Mode 5 (Studio Production modules), check `modules/camera-bridge/`, `modules/teleprompter/`, `modules/audio-editing/`, and `modules/davinci-resolve/`.
EOF
  echo "Installed Cursor rule -> $rules_dir/ai-motion-director.mdc"
}

if [[ -n "$PROJECT_DIR" ]]; then
  BASE="$PROJECT_DIR"
  case "$TARGET" in
    antigravity) copy_skill "$BASE/.agents/skills" ;;
    claude)      copy_skill "$BASE/.claude/skills" ;;
    codex)       copy_skill "$BASE/.codex/skills" ;;
    cursor)
      copy_skill "$BASE/.cursor/skills"
      install_cursor_rule "$BASE/.cursor/rules"
      ;;
    all)
      copy_skill "$BASE/.agents/skills"
      copy_skill "$BASE/.claude/skills"
      copy_skill "$BASE/.codex/skills"
      copy_skill "$BASE/.cursor/skills"
      install_cursor_rule "$BASE/.cursor/rules"
      ;;
    *) echo "Unknown target: $TARGET"; exit 1 ;;
  esac
else
  case "$TARGET" in
    antigravity) copy_skill "$HOME/.agents/skills" ;;
    claude)      copy_skill "$HOME/.claude/skills" ;;
    codex)       copy_skill "$HOME/.codex/skills" ;;
    cursor)      copy_skill "$HOME/.cursor/skills" ;;
    all)
      copy_skill "$HOME/.agents/skills"
      copy_skill "$HOME/.claude/skills"
      copy_skill "$HOME/.codex/skills"
      copy_skill "$HOME/.cursor/skills"
      ;;
    *) echo "Unknown target: $TARGET"; exit 1 ;;
  esac
fi

echo "Done. Mention 'ai-motion-director' in your agent prompt to start."
