# 12 Motion Rules & Common Pitfalls

Practical constraints distilled from real YouTube and Shorts motion renders. Every scene should satisfy all 12 rules before final export.

---

## 1. No "AI Dashboard" Clutter
- **Avoid:** 4–6 identical mini-cards in a grid, heavy glowing borders, fake status footers (`● Syncing...`), scattered pill badges, and random emojis.
- **Do instead:** 1 clear hero object per beat (one big stat, one bar chart, one tabbed folder card, or an A/B comparison) with generous breathing room.

## 2. Respect the Speaker's Face
- **Avoid:** heavy dark widgets hanging over a talking head for 12+ seconds.
- **Do instead:** either show a crisp 2–5 word accent card in a clear safe zone for 2.5–4 seconds, or smoothly shrink the live video into a rounded frame so the graphic owns the rest of the canvas.

## 3. Mobile Readability (`>= 36px` + Shorts Safe Zones)
- Keep all readable text at **`>= 36px`** on `1080×1920` and `1920×1080` canvases. If a phrase does not fit, shorten the words rather than shrinking the font.
- For vertical Shorts (`1080×1920`), keep all text and key visuals strictly inside `.safe-stage`: top `220px`, bottom `420px`, right `160px`, left `64px`.

## 4. Real 2.5D Depth Without Chromium Glitches
- Separate planes along Z (`perspective: 1600px`, `transform-style: preserve-3d`, `translateZ`) with subtle tilt (`rotateY / rotateX ±3..7°`).
- **Critical Chromium pitfall:** never animate `filter: blur(...)` inside `preserve-3d` — Chromium flattens the 3D stack and snaps back at `blur(0px)`. Animate `x`, `y`, `z`, `scale`, `rotation`, and `opacity` only.
- Oversize tilted background layers (`inset: -12%`) so borders never peek through.

## 5. Show Change, Not Static Captions (`Show → Teach → Reinforce`)
- Every motion beat should visualize a state change: numbers count up (`17% → 29%`), bars grow, folder tabs switch (`01 → 02 → 03`), or an old state shrinks to make room for the hero insight.

## 6. 90/10 Rhythm & Live Frame Zero
- 90% of transitions stay crisp and dry (`power3.out`, `0.28–0.42s`).
- Reserve expressive overshoot (`back.out(1.4)` / `expo.out`) for 1–2 hero peaks per video.
- Never start on a blank black frame at `t = 0`.

## 7. Layout Variety (Every 2.5–5 Seconds)
- Never repeat the exact same lower-third card 3 times in a row. Alternate: overlay badge → shrunken speaker card + paper chart → dark LED stat card → return to full speaker.

## 8. Sync to Phrase Onset
- Trigger each beat right as the speaker starts the key phrase (`-0.1s` to `0.0s`), not a second late.
- Clear the previous card before the next enters so text layers never collide.

## 9. 100% Deterministic Timelines for HyperFrames
- Every visual state must be a pure function of GSAP timeline time (`window.__timelines`).
- Never use `Math.random()`, `Date.now()`, `setTimeout`, `setInterval`, or `requestAnimationFrame`.

## 10. Clean Offline Assets (Zero CDN Timeouts)
- Load GSAP locally (`./node_modules/gsap/dist/gsap.min.js`) and rely on system or bundled local fonts. External CDNs stall headless renders.

## 11. Strict Theme Isolation
- Pull colors, typography, and card classes strictly from `./theme/theme.css`. Never mix styles or inject unrequested neon purple gradients.

## 12. Visual + Automated QA Before Exporting MP4
- Run `npm run qa` (`qa_frames.mjs`) to verify `0` console errors, `0` safe-zone clips, and `0` sub-36px text nodes, then inspect every exported PNG in `qa_frames/` with your own eyes before running `npm run render`.
