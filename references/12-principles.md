# 12 Principles of Motion Graphics (Core Foundation)

Every scene built with **AI Motion Director** is grounded in these 12 motion principles (Disney physics + UX in Motion + cinematic camera choreography). Static "PowerPoint slides on a tripod" are banned — the frame must feel bold, physical, and continuously alive.

---

## 1. Anticipation (Wind-Up Before Impact)
Before a hero card launches or a major scene cuts, give a tiny counter-movement (`0.07–0.10s`, e.g. `scale: 0.95` or slight opposite drift) so the release feels weighted and physical.

## 2. Follow-Through & Overlapping Action
Never let the folder, its translucent 2.5D fan layers, icons, and typography land on the exact same frame. Offset secondary layers by `40–90ms` so the whole assembly settles with momentum.

## 3. Slow In & Slow Out (Asymmetric Easing)
- **Entrances (Deceleration):** start fast and brake cleanly (`expo.out` or `power4.out`).
- **Exits (Acceleration):** accelerate cleanly out of frame (`power3.in`) with zero sluggish braking.

## 4. Arcs & 3D Tilt Trajectories
Move cards and accents along subtle curved arcs (`x + y + rotateY/rotateZ`) rather than stiff vertical elevator paths.

## 5. Staging & Obscuration (One Hero at a Time)
One dominant visual focus owns each beat. When the next hero arrives, push the previous element back in Z-depth (`scale: 0.86`, `opacity: 0.30–0.40`) instead of fighting for attention.

## 6. Virtual Camera (`#cam` · Dolly, Pan & Zoom)
Wrap the scene inside a virtual `#cam` rig:
- Push in smoothly (`Dolly`) toward key numbers and punchlines (`scale: 1.0 → 1.08`).
- Pan smoothly when shifting focus between acts.
- Keep subtle continuous camera drift during holds so the frame never freezes dead.

## 7. Spatial Continuity & Bold Wipes
Avoid lifeless fade-in/fade-out slides. Transition between color worlds (Carbon Dark → Signal Orange Wipe → Warm Paper) or let Act 1 tilt away in 3D space as Act 2 enters from opposing depth.

## 8. Value Change (Living Data)
Numbers, progress bars, chart columns, and LED equalizers must visibly animate (`17% → 29%`, rising columns, rippling dot waves) — never drop static numbers onto the screen.

## 9. Secondary Action
Layer subtle supporting life underneath the primary beat: active folder tabs switching (`01 → 02 → 03`), LED wave ripples, upward arrow pops, and counter-scrolling background grids.

## 10. Timing & Rhythm (`90 / 10` Rule)
- **90% Productive:** dry, snappy, disciplined moves (`0.18–0.34s`, `power3.out`).
- **10% Expressive:** 1–2 bold hero hits per clip (`back.out(1.45)` / `expo.out` punch-in).

## 11. Exaggeration & Scale Contrast
Be bold with scale hierarchy: pair massive kinetic display headlines (`120–170px`) with crisp structural tags (`36px`) and distinct dark/light/signal-orange color-world shifts.

## 12. Continuous Living Motion (Zero Dead Air)
Never let a frame sit frozen for more than `0.6s`. Even while the viewer reads a stat, layer gentle camera dolly, background grid parallax, and deterministic wave/bar motion so the shot breathes from `t = 0` to the final frame.
