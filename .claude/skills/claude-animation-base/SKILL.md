---
name: claude-animation-base
description: Make short hand-painted cartoon videos in code (p5.js + p5.brush) starring Clawd or any custom character, with 31 acted emotions, model sheets and a frame-by-frame renderer to MP4. Use when asked for a hand-drawn / painted cartoon, character animation, or a Clawd animation. Source: github.com/JohnHeibel/ClaudeAnimationBase (MIT).
---

# Claude Animation Base

This folder is the full starter kit. Its base directory is referred to as `<KIT>` below.

1. Read `<KIT>/ANIMATION_GUIDE.md` in full before drawing anything, and follow it (storyboard first, build shot by shot, check contact sheets).
2. Look at the model sheets in `<KIT>/docs/` (emotions, views).
3. Work in a copy of the kit inside the user's project folder (e.g. `cp -r <KIT> ./my-cartoon`), never edit the kit itself.
4. In that copy: `npm install`, then `node render.mjs --clip --out=out/video.mp4`. On Linux it finds Playwright's Chromium; with no GPU add `--soft-gl`. Needs Node.js, Chrome/Chromium and ffmpeg.
5. Scenes live in `src/scenes/`; `src/scenes/demo.js` is the reference scene. `studio.html` scrubs the timeline in a browser.

See `<KIT>/README.md` for all render flags.
