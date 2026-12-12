# Custom Design System Generator (Pinterest → Isolated Theme)

Turn 3–8 cohesive reference images (posters, editorial cards, charts, UI shots) into a reusable, isolated theme folder (`themes/<style-name>/` or `./theme/`).

## Step 1 · Collect Inputs
Ask the user for:
1. **3–8 visual reference images** sharing one clear aesthetic (saved locally in a folder such as `my-refs/`).
2. **A short theme slug** (e.g. `cobalt-paper`, `mono-swiss`, `warm-terracotta`).
3. **Optional 1-line mood note** (e.g. calm editorial, high-energy tech, brutalist poster).

*Note on licensing:* keep user-sourced Pinterest references local for inspiration. Never redistribute copyrighted third-party images inside public MIT repositories; for public themes, render your own styleframes from `theme.css`.

## Step 2 · Extract the Visual DNA
Inspect every reference image and distill exactly 5 specifications:
1. **4-role color palette (`:root` tokens):**
   - `--ink` / `--ink-card` (dark surface & display ink)
   - `--paper` / `--paper-warm` (light surface & dark-mode text)
   - `--accent` / `--accent-deep` (one primary signal accent)
   - `--muted` (subtle grid lines, borders, secondary labels)
2. **Typography stack:**
   - Primary sans-serif (`--font-sans`, offline-safe system stack or local `@font-face`), tight headline tracking.
   - Contrast accent font (`--font-serif` italic or monospace for technical labels).
3. **Background texture:**
   - Choose one: dotted paper, millimeter grid, dark dot matrix, or clean flat tone.
4. **3–5 signature graphic motifs:**
   - Card radii, folder tabs, rising bars, pill tags, fan stacks, or crosshair guides.
5. **Explicit "Avoid" list:**
   - Clarify what breaks the theme (e.g. no purple neon glow, no emojis, no muddy shadows).

## Step 3 · Write the Theme Package
Generate two required files (plus optional self-rendered styleframes in `references/`):
1. `DESIGN_SYSTEM.md` — concise style specification (< 70 lines) with HEX tokens, `>= 36px` type floor, safe zones, and motifs.
2. `theme.css` — drop-in stylesheet defining `:root` variables, `.bg-*` classes, `.card-*` classes, `.folder-tab`, `.pill-tag`, and `.bar-col` so `templates/*/index.html` immediately adopts the new look with zero HTML rewrites.

After generating the theme, run `./scripts/new-project.sh <dir> --theme-dir <path-to-theme>` and `npm run qa` to verify all tokens render cleanly.
