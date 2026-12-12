# Theme `signal-orange` · Swiss Editorial 2.5D

Built-in reference theme. Four original styleframes rendered directly from this CSS live in `references/` (`01`–`04`). Inspect them before building a scene.

## 1. Color Tokens (`theme.css`)
- `--accent`: `#FF4D15` (signal orange for key numbers, active tabs, bars, LED dots)
- `--accent-deep`: `#D93B0B` (deeper accent for gradients and stacked cards)
- `--ink` / `--ink-card`: `#141414` / `#1B1B1E` (carbon dark cards, display ink on paper)
- `--paper` / `--paper-warm`: `#F4F3EF` / `#EAE5D9` (warm editorial paper surfaces and text on dark)
- `--muted`: `#8C8A84` (secondary labels, grids, borders)
- **Avoid:** purple/blue neon AI gradients, rainbow text, muddy drop shadows.

## 2. Typography & Readability
- Sans-serif: system Neo-Grotesk stack (`--font-sans`, zero external font CDN required).
- Contrast accent (1–2 words): `--font-serif` italic.
- Tabular figures (`font-variant-numeric: tabular-nums`) on every stat and counter.
- Minimum readable text size: **`36px`** on `1080×1920` and `1920×1080` canvases.
- Keep overlay copy tight: 2–5 words per beat, `white-space: nowrap` on short pills.

## 3. Safe Zones
- **Shorts 9:16 (`1080×1920`):** top `220px`, bottom `420px`, right `160px`, left `64px` (`.safe-stage`).
- **YouTube 16:9 (`1920×1080`):** outer margin `80px` (keep bottom-left `x < 280, y > 740` clear if using a host PiP).

## 4. Signature 2.5D Motifs (implemented in `theme.css` + starter template)
1. **LED Dot-Matrix Stat Card (`01-dark-matrix-stat.png`):** carbon card `#1B1B1E` with a deterministic orange dot equalizer driven by timeline time.
2. **Rising Signal-Orange Bars (`02-orange-bar-chart.png`):** rounded vertical bars with soft bottom fade, upward arrows, and animated counters (`12% → 19% → 29%`).
3. **Numbered Folder Tabs in 2.5D (`03-folder-tabs-25d.png`):** tabs `01 | 02 | 03` switching active state in sync with speech, backed by fanned translucent accent layers along `translateZ`.
4. **Speaker Card over Paper Grid (`04-editorial-paper-card.png`):** live video shrinks into a rounded top frame while warm dotted paper and bold editorial typography slide in below.
