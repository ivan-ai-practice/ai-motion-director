# HyperFrames-Native Engineering Contract

This repository is built **HyperFrames-first**. Never fight the renderer with ad-hoc web hacks — use HyperFrames' native architecture, motion blur, variables, audio mixing, and automated checks.

---

## 1. Sub-Composition Architecture (`index.html` + `compositions/*.html`)

- **`index.html` is a thin orchestrator** (<120 lines): declares `data-composition-variables` on `<html>`, loads local GSAP (`gsap.min.js`, `CustomEase.min.js`, `DrawSVGPlugin.min.js`), `core/motion-kit.js`, `assets/fonts/fonts.css`, `core/cinema-optics.css`, `theme/theme.css`, and mounts one scene per file via `data-composition-src`.
- **Every scene lives inside `<template>` in `compositions/<id>.html`:**
  - Host `id`, inner root `data-composition-id`, and `window.__timelines["<id>"]` MUST match identically.
  - Scope styles to `[data-composition-id="<id>"]` and size the root with `position: absolute; inset: 0;`.
  - Never call `master.add(childTl)` — the HyperFrames runtime drives each mounted sub-composition automatically.
- **Lanes (`data-track-index`):** back-to-back scenes share `data-track-index="1"` (`data-track-kind="graphics"`); SFX clips share `data-track-index="2"` (each `<audio>` MUST have an `id` and explicit `data-duration` matching the WAV length so clips never overlap on the lane).

## 2. Deterministic Seeking & GSAP Rules

- **Always `fromTo`, never `from`** inside sub-compositions (random and backward seeks drift with `from`).
- **Always add `immediateRender: false`** on any second `fromTo` targeting an element already animated earlier on the same timeline.
- **Never use `onUpdate` for numbers or DOM text:** HyperFrames seeks with `suppressEvents = true`. Use `MotionKit.countUp()` (JS getter/setter proxy) or `MotionKit.odometer()`.
- **Never tween `display`, `visibility`, or `autoAlpha` on `.clip`:** animate a child element instead.
- **Never mix CSS `transform` with GSAP transforms** (`gsap_css_transform_conflict`).
- **Zero wall-clock or unseeded randomness:** no `Date.now()`, `Math.random()`, `setTimeout`, `requestAnimationFrame`, or `repeat: -1`. Use `MotionKit.mulberry32(seed)` and `MotionKit.initGrain(tl, ...)`.

## 3. Native Render-Time Motion Blur, FPS & Media

- Declare `data-fps="30"` (or `25` / `60`) on `#root`.
- Enable native shutter motion blur with `data-motion-blur="on" data-motion-blur-shutter="180"` on `#root`. Opt out individual `preserve-3d` or `backdrop-filter` subtrees with `data-motion-blur="off"`.
- **Live `<video>` A-roll rule:** time the `<video class="clip" data-start="..." data-duration="..." data-has-audio="true">` directly — never put `data-start` on its wrapper. Always wrap inside `.hf-video-frame` (which styles `video`, `img.__render_frame__`, and `img.__preview_render_frame__`).
- **Native SFX:** use `<audio id="..." class="clip" src="assets/sfx/..." data-start="..." data-duration="..." data-volume="..." data-track-index="2">`. Place the audio peak **+1 frame (`+0.033s` at 30fps)** after the visual impact (light arrives before sound). Verify loudness with `npx hyperframes audio` / `npx hyperframes normalize-audio` (`-16..-14 LUFS`, `<= -1 dBTP`).

## 4. Transitions With A Cause & Motion Craft

- **Landed titles stay DEAD STILL.** Never leave titles or UI cards breathing, floating, or pulsing after landing.
- **Arrive slow, leave clean:** use long-tailed curves (`MotionKit.EASE.snap`, `hit`, `silk`), make exits 40–50% shorter (`EASE.exit`), and mirror eases across cuts.
- **Use Transitions With A Cause** instead of generic slide wipes:
  - *Object becomes the world* (an accent pill/card expands past the frame and becomes the next scene's color flood).
  - *Carry across* (the outgoing KPI shrinks into a pinned top chip while the next card enters from below/right).
  - *Iris / Blur swap / Colour flood / Whip*.
- **Reveal bars with `clip-path: inset(...)`**, never `scaleY`/`scaleX` on containers holding icons or rounded corners (avoids squashed arrows).
- **Avoid H.264 banding on dark grounds:** use solid fills + local `radial-gradient` glow + deterministic 24fps film grain, never full-screen `linear-gradient`.

## 5. Automated Verification Gate (`hyperframes check` + `index.motion.json`)

Every project ships with `index.motion.json` (`appearsBy`, `staysInFrame`, `keepsMoving`). Before export:
1. `npm run check` (`npx hyperframes check --snapshots --at-transitions --json`) — verifies lint, runtime, layout overlaps, WCAG AA contrast (`>= 3:1` large text), audio tracks, readability holds (`0.5s + 0.3s/word`, closing line `>= 2.0s`), and `index.motion.json` assertions.
2. `npx hyperframes snapshot --review` — generates the visual review contact sheet for the independent Critic Agent.
3. Optional `npx hyperframes keyframes --shot motion.png --selector '#id'` — renders an onion-skin motion path diagnostic for any complex move.
