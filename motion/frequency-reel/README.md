# Frequency Reel (فرکانس)

A 9:16, ~157 s motion-graphics reel with Persian narration, rebuilt from scratch
from the narrative of a reference clip: new visual language, new voice, new soundtrack.

**Output:** `frequency-reel.mp4` — 1080×1920, 30 fps, H.264 + AAC.

## Pipeline

| File | Role |
| --- | --- |
| `script.json` | Narration, one entry per caption card: spoken text (`say`), on-screen text (`cap`), highlighted words (`hl`), scene id, pause after. |
| `vo/*.mp3` | Persian TTS clips (voice `fa-IR-FaridNeural`, rate −7 %, pitch −3 Hz), one per card. |
| `build_audio.py` | Trims and polishes each clip, lays them out in time, writes `timeline.json`, and synthesizes the score (mood-based pad, bells, sub, SFX on key beats) with voice ducking. Writes `soundtrack.wav` (not committed). |
| `scene.html` | Frame-exact canvas renderer. 19 scenes drawn procedurally, word-by-word karaoke captions, signal-strength HUD that fills one bar per step. |
| `render.js` | Playwright renders frames in parallel workers → x264 segments → concat + mux audio. |
| `fonts/` | Vazirmatn (SIL OFL). |

## Rebuild

```bash
python3 build_audio.py vo        # -> timeline.json, soundtrack.wav
node render.js --preview 10,50   # optional stills in preview/
WORKERS=4 node render.js         # -> frequency-reel.mp4
```

To change the wording: edit `script.json`, regenerate the matching `vo/<id>.mp3`
clips (any TTS), then rerun both commands. Scene timing follows the audio automatically.
