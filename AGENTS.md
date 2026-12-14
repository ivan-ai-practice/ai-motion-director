# AGENTS.md

Guidance for AI coding agents (**OpenAI Codex**, Antigravity, Claude Code, Cursor) contributing to or running **AI Motion Director**.

## Project Mission

AI Motion Director is an open-source, studio-tested video production and HyperFrames-native motion system built from real YouTube and studio workflows. It turns coding agents into reliable production partners across camera setup, teleprompter prep, broadcast audio mastering, DaVinci Resolve timelines, and 2.5D HyperFrames motion graphics.

## Repository Layout

- `SKILL.md` — Primary agent skill entrypoint (modes, gates, and routing).
- `install.sh` — Cross-agent skill installer (`--target antigravity|claude|codex|cursor|all`, `--project`, `--modules`).
- `core/` — Reusable HyperFrames motion kit (`motion-kit.js`, `cinema-optics.css`, `iso-primitives.js`).
- `themes/` — Isolated visual design systems (`signal-orange`, `obsidian-craft`, `olive-isometry`, `cobalt-archive`). Never mix tokens across themes.
- `templates/` — Ready-to-render HyperFrames 3-act starters (`shorts-9x16`, `youtube-16x9`) with declarative `index.motion.json` assertions.
- `references/` — Domain playbooks (`hyperframes-contract.md`, `12-principles.md`, `best-practices.md`, `critic-agent.md`, `design-system-generator.md`, `video-deconstructor.md`).
- `scripts/` — CLI scaffolding, reference video deconstruction, and automated Chromium QA (`new-project.sh`, `deconstruct_ref.sh`, `qa_frames.mjs`).
- `modules/` — Optional studio production modules (added in `v4.0`: `teleprompter`, `camera-bridge`, `audio-editing`, `davinci-resolve`).
- `assets/` — Offline OFL fonts (`Manrope`, `Unbounded`), dry studio micro-SFX WAVs, and README showcase graphics.

## Verification & Quality Gates

Before proposing or committing any change, run the repository checks locally:

```bash
# 1. Shell syntax check
bash -n install.sh scripts/*.sh

# 2. JavaScript syntax check
node --check core/*.js scripts/*.mjs

# 3. JSON validation
python3 -c 'import glob, json; [json.load(open(p)) for p in glob.glob("**/*.json", recursive=True) if "node_modules" not in p]'

# 4. Python syntax check (for studio modules)
find modules scripts -name "*.py" -exec python3 -m py_compile {} + 2>/dev/null || true

# 5. End-to-end installer smoke test
./install.sh --target all --project /tmp/amd-smoke-test
rm -rf /tmp/amd-smoke-test
```

When modifying templates or motion compositions:
1. Run `npm run check` (`hyperframes check --snapshots --at-transitions --json`) and confirm `0` lint, runtime, layout, contrast, audio, or `index.motion.json` errors.
2. For 9:16 vertical templates, verify `.safe-stage` bounds via `npm run qa`.

## Engineering & Privacy Rules

- **No personal paths or secrets:** Never commit hardcoded `/Users/<name>/`, `/home/<name>/`, API keys, `.env` files, or private tokens. Use environment variables or CLI arguments.
- **No external runtime CDNs in templates:** Fonts and SFX must remain self-contained under `assets/` so renders are deterministic and offline-safe.
- **Keep `README.md` (EN) and `README.ru.md` (RU) in sync** whenever adding features, CLI flags, or modules.
- **Preserve backward compatibility** for existing `--format`, `--theme`, and `--target` flags in `install.sh` and `scripts/new-project.sh`.
