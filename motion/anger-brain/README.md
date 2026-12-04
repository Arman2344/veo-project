# Anger neuroscience and the secret of brain control — 80 s / 9:16

A 2D neon infographic built from the production pack (11 shots, #000208 / #00F0FF / #FF2A2A / #FFC857).

| File | Purpose |
|---|---|
| `anger-brain-clean.mp4` | No text; for adding the subtitles and narration in CapCut |
| `anger-brain-subtitled.mp4` | Pinned title, floating labels and two-line subtitles burned in (safe zone 30% from the bottom) |
| `subtitles.srt` | Subtitle table for import into CapCut |
| `soundtrack.wav` | Background music and sound effects (−25 LUFS, quiet enough to sit under the narration) |
| `scene.html` / `data.js` | Animation source; text and timings are in `data.js` |
| `render.js` / `make_audio.py` | Video render / audio synthesis |
| `fonts/` | Vazirmatn (OFL license) |

## Adding the narration (Charon)
1. In Google AI Studio, generate the narration with the Charon voice and the pack's Style Prompt → WAV.
2. In CapCut: video `anger-brain-clean.mp4` + narration on a separate track; turn the music down by about −6 dB if needed.
3. Import `subtitles.srt`, or use `anger-brain-subtitled.mp4` directly.

## Rebuilding
```bash
pip install numpy scipy && python3 make_audio.py
node render.js --srt          # subtitles.srt
node render.js                # clean
node render.js --text         # subtitled
node render.js --preview 3,16 # preview frames
```
