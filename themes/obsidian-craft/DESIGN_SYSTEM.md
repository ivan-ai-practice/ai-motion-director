# Theme `obsidian-craft` · Multi-World Product Craft (2.5D)

Apple / Linear inspired product-launch motion system built around **4 alternating color worlds**, smoked frosted glass, and editorial serif contrast.

## 1. Four Color Worlds (`theme.css`)
Alternate worlds cleanly across acts for kinetic contrast:
- **Obsidian (Primary):** `#090A0E` with subtle micro-grid and soft studio top glow (`.bg-dark-matrix`)
- **Warm Paper:** `#EAE5DC` for product demos, comparisons, and clean resets (`.bg-paper-dots`)
- **Electric Cobalt:** `#345CFF` full-bleed accent for fast chapter transitions and iris wipes (`.card-accent`)
- **Soft Lavender:** `#B8A3DC` subtle highlight world for integrations / secondary beats

## 2. Typography & Surfaces
- Display sans: `--font-sans` (`-0.04em` tight tracking, clean tabular figures).
- Editorial accent on 1 hero word: `--font-serif` italic.
- Surfaces: **Smoked Frosted Glass** (`.card-dark`) with subtle `1px` top catch-light rim and deep architectural drop shadow.
- Minimum readable font size: **`36px`**.

## 3. Signature Transition Vocabulary
1. **Blue Dot Iris Expand:** small `#345CFF` dot explodes across the frame (`scale: 0.1 → 45`) to flip worlds.
2. **Color-Block Slide Wipe:** crisp `0.28s` angled wipe transitioning Obsidian ↔ Paper ↔ Cobalt.
3. **Masked Wave-Tilt Reveal:** headlines emerge from overflow mask with subtle tilt (`+6° → 0°`).
4. **Bento Spotlight:** 1 active hero card at `100%`, neighboring cards dim to `35%` (Obscuration).
5. **3D Whip-Tilt Macro:** quick angled 2.5D sweep across a live UI card before pulling back.
