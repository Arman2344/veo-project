# Moon City — one film, five skills

A 44.7 s vertical reel (1080×1920, 30 fps, −16 LUFS) about a city on the Moon. Each part is made with one of the
five skills installed in `.claude/skills/`; HyperFrames assembles them, adds the hook, the wipes, the end card and the score.

Final film: `05-final/renders/moon-city.mp4`

| # | time (s) | part | skill | folder | what it is |
|---|---|---|---|---|---|
| 1 | 0–11.2 | opener | **Lemo-Opuscar** (Scale Zoom Explainer style) | `01-lemo/` | one dot → Earth → true-scale pull back → dive through two rings into Moon City; guide "Lumi" |
| 2 | 10.7–17.7 | collage | **gbro Collage B-roll** (its visual rules, built in code) | `02-collage/` | halftone paper pieces assemble the city from an empty purple field |
| 3 | 17.2–27.2 | cartoon | **Claude Animation Base** | `03-clawd-kit/` | Clawd's first step on the Moon becomes a moon-jump; sees Earth; lands proud |
| 4 | 27.2–36.2 | one take | **OneTake** (`dusk` look) | `04-onetake/` | one gold dot: a city light → a message → flies home to Earth |
| 5 | 35.7–44.7 | end card + assembly | **HyperFrames** | `05-final/` | hook line, wipes, closing card naming the five skills, score |

Seams: each next part wipes in over the last 0.5 s of the one before (the registry's `directional-wipe` recipe, full-frame);
Clawd's iris closes to night and cuts to OneTake's single dot.

## Sound
`05-final/audio/mix.py`: one 96 BPM grid in D major for the whole reel, written with the Lemo-Opuscar audio toolkit
(sampler + sfx) and VCSL samples (CC0). A different lead per part; effects only on visible actions.

## Rebuild
- Opener: `LIB=<lemo-opuscar clone> sh 01-lemo/build.sh`
- Collage: same Lemo render tools: `node core/render/video.mjs 02-collage --fps 24 --size 1080x1920`
- Clawd: in `03-clawd-kit/`: `npm install`, then `node render.mjs --soft-gl --frames` and `--encode` (pass `--chrome=`)
- OneTake: `python3 .claude/skills/onetake/scripts/render.py 04-onetake/comp.html --width 1080 --height 1920`
- Score: from the Lemo library root `.venv/bin/python 05-final/audio/mix.py out.wav`, then loudnorm to −16 LUFS
- Final: in `05-final/`: `npx hyperframes render` (through the skill's `plugin-cli.mjs` launcher)

## Licences
- OneTake is PolyForm Noncommercial: this film (part 4 and the reel) is for **non-commercial use only**.
- Fonts: Vazirmatn, Jost (SIL OFL 1.1). Samples: Versilian Community Sample Library (CC0). All pictures are original code.
