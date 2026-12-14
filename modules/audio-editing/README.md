# Module: Broadcast Audio Mastering & Speech-Driven Editing (`modules/audio-editing`)

Studio-tested voice processing, camera-to-mic cross-correlation sync, SFX mixing, and context-efficient media indexing for long-form YouTube episodes and short-form vertical videos.

## Tools Included

| Script | Purpose |
| --- | --- |
| `master_voice.py` | Honest 2-pass EBU R128 mastering (`highpass 85 Hz`, optional soft downward breath expander, 2-pass `loudnorm` to `-14 LUFS` / `-1.0 dBTP`, 48 kHz 16-bit PCM WAV) |
| `sync_offset.py` | 3-point FFT cross-correlation sync between camera scratch audio and external studio mic (`cam_time = mic_time + offset` + clock drift in ms) |
| `media_index.py` | Builds compact `_index/` 4×4 timecoded contact sheets + `MEDIA_README.md` so AI agents can inspect long multi-camera shoots without bloating context |
| `sfx_mix.mjs` | Mixes timed micro-SFX cues (`sfx_cues.json`) under mastered voice at `-18..-22 dB` via FFmpeg |

## Studio Audio SOP

1. **Always verify camera/mic sync mathematically — never guess signs:**
   ```bash
   python3 modules/audio-editing/sync_offset.py --camera C0305.MP4 --mic RODE_01.WAV
   ```
   Camera scratch audio is always muted on export; only the mastered external microphone track stays on `A1`.
2. **Cut hygiene:**
   - Keep the last clean take of every repeated phrase.
   - Always cut inside silence (outside word boundaries) with safe air padding (`+0.12s` lead-in, `+0.18s` tail, clamped to neighboring words by `0.03s`).
   - Compress dead pauses `> 1.4s` down to `~0.55s` inside chapters and `0.8–1.0s` between chapters.
   - Apply `15ms` raised-cosine fade-in/fade-out at every splice for zero clicks.
3. **2-pass YouTube broadcast mastering (`-14 LUFS`, `-1.0 dBTP`):**
   ```bash
   python3 modules/audio-editing/master_voice.py raw_voice.wav --out Master_voice_14LUFS.wav
   # If your mic already runs hardware DSP (e.g. RØDE Connect gate + compressor):
   python3 modules/audio-editing/master_voice.py raw_voice.wav --out Master_voice_14LUFS.wav --dsp-mic
   ```
4. **Index raw footage before agent editing:**
   ```bash
   python3 modules/audio-editing/media_index.py path/to/episode_footage/
   ```
   Feed only `_index/MEDIA_README.md` and 1–2 contact sheets to your AI agent instead of raw 4K video files.
5. **Mix subtle micro-SFX under voice (`-18..-22 dB`):**
   ```bash
   node modules/audio-editing/sfx_mix.mjs scene.mp4 sfx_cues.json --out scene_sfx.mp4
   ```
