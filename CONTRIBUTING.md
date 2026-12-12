# Contributing a Custom Theme

Want to share your own Pinterest-inspired motion design system with the community?

## How to add a theme

1. Create a folder `themes/<your-theme-name>/`.
2. Add the theme files and styleframe folder:
   - `DESIGN_SYSTEM.md` — palette (3–4 colors max), typography pair (`>= 36px` readable body text), safe zones, and 4–5 signature graphic motifs.
   - `theme.css` — clean `:root` tokens, background pattern classes, and card/2.5D helpers.
   - `references/` — 3–6 clean visual reference images (copyright-safe or self-made styleframes).
3. Test your theme on a 6–30s clip using `./scripts/new-project.sh`, verify `PASS` with `npm run qa`, and render with `npm run render`.
4. Open a Pull Request with 2–3 screenshots of your rendered frames.

Keep themes strictly isolated — never mix tokens across themes.
