# 12 Motion Rules & Common Pitfalls (HyperFrames v3)

Practical rules distilled from real YouTube/Shorts renders and the official HyperFrames runtime contract. Every scene should satisfy all 12 rules before final export.

---

## 1. No "AI Dashboard" Clutter
- **Avoid:** 4–6 identical mini-cards in a grid, heavy neon borders, fake status footers (`● Syncing...`), and floating/pulsing idle loops on landed UI.
- **Do instead:** 1 clear hero object per beat (one bold title, one bevelled KPI card with odometer, one clean chart, or one 30° isometric diagram) with generous breathing room.

## 2. Respect the Speaker's Face
- **Avoid:** heavy widgets hanging over a talking head for 10+ seconds.
- **Do instead:** show a crisp 2–5 word accent card in a safe zone for 2.5–4 seconds, or smoothly reframe the `<video>` (by tweening an inner wrapper, never the timed `<video>` tag itself) while graphics own the rest of the canvas.

## 3. Mobile Readability (`>= 36px` + Safe Zones + WCAG AA)
- Keep all readable text at **`>= 36px`** on `1080×1920` and `1920×1080` canvases.
- Keep large text contrast **`>= 3:1`** (WCAG AA — e.g. white text on `#D93B0B` deep accent instead of washed-out bright orange).
- For vertical Shorts (`1080×1920`), keep all key text inside `.safe-stage`: top `220px`, bottom `420px`, right `160px`, left `64px`.

## 4. Optical Craft & Motion Blur Without Chromium Glitches
- Enable native **`data-motion-blur="on"`** on `#root` for crisp fast moves; opt out `preserve-3d` or `backdrop-filter` subtrees with `data-motion-blur="off"`.
- **Critical Chromium pitfall:** never animate `filter: blur(...)` inside `preserve-3d` — Chromium flattens the 3D stack and snaps back at `blur(0px)`.
- Use `core/cinema-optics.css` materials: 1px softbox bevel catch-lights (`.fx-bevel-light`), 3-layer shadows, specular `.fx-sheen-sweep`, and deterministic 24fps film grain (`MotionKit.initGrain`).

## 5. Transitions With A Cause (No Generic Slide Wipes)
- Every scene cut should be motivated by an on-screen element: *Object Becomes The World* (accent pill expands to fill the frame), *Carry Across* (KPI pins to top strip), *Iris*, or *Whip* with mirrored eases (`power3.in` out → `hfSnap` in).
- Never crossfade between two worlds.

## 6. Landed Titles Stay Dead Still + 90/10 Curve Discipline
- Once a title or card lands, **hold it dead still** — never add cheesy floating, breathing, or pulsing idle loops.
- 90% of UI moves stay dry and crisp (`CustomEase` `hfSnap`, `hfSilk`, `prodIn`). Reserve spring overshoot (`hfSpring`) for 1–2 hero peaks per clip.
- Frame 0 must be bold, crisp, and complete — never blank black or half-cropped text.

## 7. Varied Entrances & Zero Distortion
- Vary title entrances (`blurWords`, `maskTilt`, `inkSweep`, `DrawSVG` underline) instead of `fadeInUp` everywhere.
- Reveal chart bars via **`clip-path: inset(...)`**, never `scaleY`/`scaleX` on containers with rounded corners or arrows (prevents squashed icons).
- Use `MotionKit.odometer()` or `MotionKit.countUp()` (JS getter/setter proxy) — never `onUpdate` counters that break on seek.

## 8. Readability Holds & Zero Dead Air
- Give every line at least `0.5s + 0.3s × words` on screen, and hold the closing payoff line for **`>= 2.0s`** before the video ends.
- Never leave 3+ seconds of frozen dead air mid-film (`keepsMoving` in `index.motion.json`).

## 9. 100% HyperFrames-Native Determinism
- Split scenes into `compositions/*.html` (`<template>` + `data-composition-src`) and declare `data-fps` and `data-composition-variables` on root.
- Always use `fromTo` (never `from`), add `immediateRender: false` on chained tweens targeting the same element, and never use `Math.random()`, `Date.now()`, `requestAnimationFrame`, or CSS `infinite` keyframes.

## 10. Local OFL Fonts & Zero External CDNs
- Ship local Latin + Cyrillic `.woff2` fonts (`assets/fonts/fonts.css` with `font-display: block`) plus HyperFrames bundled families (`Inter`, `Playfair Display`, `JetBrains Mono`). Never rely on OS-only fonts like `Georgia` or `SF Pro Display`.

## 11. Native `<audio>` SFX + 1-Frame Impact Offset
- Put studio micro-SFX (`assets/sfx/*.wav`) on `<audio id="..." class="clip" data-start="..." data-duration="..." data-track-index="2">`.
- Land each SFX peak **+1 frame (`+0.033s`) after the visual hit**, and check loudness with `npx hyperframes audio` / `normalize-audio` (`-16..-14 LUFS`).

## 12. 2-Layer Verification (`hyperframes check` + Independent Critic)
- Run `npm run check` (`hyperframes check --snapshots --at-transitions --json`) to enforce 0 lint, runtime, layout, contrast, audio, and `index.motion.json` errors.
- Generate `npx hyperframes snapshot --review` and run the independent Critic Agent ([critic-agent.md](critic-agent.md)) before `npm run render`.
