# Mode 2 · Reference Video Motion Deconstructor (Clone Any Animation Style)

Reverse-engineer any short reference video (`ref.mp4` — a product launch, YouTube explainer, or viral Shorts edit) into a **reusable Theme (`theme.css` + `DESIGN_SYSTEM.md`) + Motion Choreography Recipe** for HyperFrames + GSAP.

Works with zero extra Python packages via `scripts/deconstruct_ref.sh` (pure `ffmpeg` + `ffprobe`), and optionally integrates with `rea-video` if installed in your environment.

---

## Step 1 · Extract Evidence from `ref.mp4`

Run the bundled extraction script on your reference clip:

```bash
./scripts/deconstruct_ref.sh path/to/ref.mp4 ./deconstruct-out
```

This creates:
- `deconstruct-out/meta.txt` — exact resolution, FPS, duration, and audio sample rate.
- `deconstruct-out/storyboard.jpg` — timestamped high-res contact sheet across the whole clip.
- `deconstruct-out/cuts/` — key frames automatically captured on visual scene cuts + dense `0.5s` samples around transitions.
- `deconstruct-out/waveform.png` — audio energy envelope to align visual impacts with SFX and speech beats.

*(Optional deep breakdown: if `rea-video` CLI is installed locally, you can additionally run `rea-video decompose ref.mp4 -o ./deconstruct-out/rea` and inspect `VIDEO.md` + `video/rhythm.md`.)*

---

## Step 2 · Inspect Frames & Dissect 6 Layers (Evidence-Only)

Open `deconstruct-out/storyboard.jpg` and key frames in `deconstruct-out/cuts/` visually. Never guess — write "uncertain" if a detail is not visible. Extract:

1. **Color Worlds & Surfaces:**
   - How many distinct visual worlds alternate (e.g. obsidian dark, warm paper, electric cobalt)?
   - Surface finish: matte flat + thick ink borders, smoked frosted glass (`backdrop-filter`), or editorial paper + dot matrix?
   - Exact HEX palette (3–4 primary tokens).
2. **Typography & Hierarchy:**
   - Primary display font vibe (tight geometric sans, editorial grotesque, monospace tags) + accent pair (serif italic?).
   - Ratio of hero text to secondary captions, word count per beat (usually 2–5 words).
3. **Transition Vocabulary (Catalog `T1..T6`):**
   - Exact mechanisms used between beats: Iris Expand (dot `12px → 3000px`), Color-Block Slide Wipe (`0.25s`), Masked Wave-Tilt Reveal (`+6° → 0°`), Focus Blur-Dip (`0.25s`), 3D Whip-Tilt Macro, or Bento Spotlight Dimming.
4. **Camera & Pacing Grammar:**
   - Average beat duration (e.g. `1.8–3.5s` for energetic Shorts vs `3.5–4.5s` for calm explainers).
   - Camera behavior: continuous `#cam` dolly push-in & pan vs static camera with moving objects (`breathe <= 2.5%`).
5. **Layout & Focal Techniques:**
   - How live video / screencasts coexist with graphics (rounded speaker frame, Spotlight Pop-out over dimmed UI, 50/50 split, 3D angled browser window).
6. **Audio & SFX Hits (using `waveform.png`):**
   - Where impacts land (`whoosh` on wipes, `tick/click` on tabs and counters, `pop` on hero reveal, silence beats for emphasis).

---

## Step 3 · Synthesize Into a Reusable Theme + Choreography

Write the extracted language into a clean, copyright-safe, reusable theme package (never redistribute copyrighted screenshots from `ref.mp4` inside public repos!):

1. `themes/<new-style>/DESIGN_SYSTEM.md` — palette tokens, typography pair, camera grammar, and numbered transition catalog (`T1..T6`).
2. `themes/<new-style>/theme.css` — drop-in CSS variables, `.bg-*` worlds, `.card-*` surfaces, and motion helpers compatible with `templates/shorts-9x16/` and `templates/youtube-16x9/`.
3. `themes/<new-style>/choreography.md` — GSAP snippets implementing each transition (`T1..T6`) deterministically inside `window.__timelines`.

Now scaffold any new video with `./scripts/new-project.sh ../my-video --format shorts --theme-dir themes/<new-style>` and apply the cloned motion language to your own `input.mp4`!
