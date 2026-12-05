# Anger neuroscience and the secret of brain control — 9:16 (with Charon narration)

A 2D neon infographic built from the production pack (11 shots, #000208 / #00F0FF / #FF2A2A / #FFC857).
The video's length (2:22) and all of its timings follow the narrator's voice.

| File | Purpose |
|---|---|
| `anger-brain-subtitled.mp4` | Final version: narration + music + title + labels + subtitles matched to the voice |
| `anger-brain-clean.mp4` | Narration + music, no text (for CapCut) |
| `subtitles.srt` | Subtitles matched to the narration |
| `narration_raw.wav` | Original narration (AI Studio, Charon) |
| `narration_master.wav` | Processed narration (noise reduction, EQ, de-esser, compressor, −16 LUFS) |
| `soundtrack.wav` | Background music and sound effects only |
| `final_mix.wav` | Voice + music with ducking, −14 LUFS / −1 dBTP (standard for Reels/Shorts) |

## Rebuilding (if the narration changes)
```bash
pip install numpy scipy
python3 build_sync.py narration_raw.wav   # sync subtitles and shots to the voice -> data.js, timing.json
python3 make_audio.py                     # music and effects on the new timings
./master_audio.sh                         # voice mastering + final mix
node render.js --srt && node render.js && node render.js --text
```
The sentence boundaries in `build_sync.py` (the `BLOCKS` list) come from the pauses in this particular narration;
a new recording needs these numbers reviewed.
