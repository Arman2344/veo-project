// Renders scene.html (1080x1920, length from data.js, 30fps) to MP4 and muxes final_mix.wav (voice + music).
// Usage:
//   node render.js                 -> anger-brain-clean.mp4  (no text, for CapCut)
//   node render.js --text          -> anger-brain-subtitled.mp4 (title, labels, subtitles burned in)
//   node render.js --preview 3,15  -> pv_3.jpg, pv_15.jpg (add --text for text preview)
//   node render.js --srt           -> subtitles.srt
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const { CUES } = require('./data.js');

const args = process.argv.slice(2);
const TEXT = args.includes('--text');

if (args.includes('--srt')) {
  const ts = (s) => {
    const ms = Math.round(s * 1000), h = Math.floor(ms / 3600000), m = Math.floor(ms / 60000) % 60, sec = Math.floor(ms / 1000) % 60;
    return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')},${String(ms % 1000).padStart(3, '0')}`;
  };
  const srt = CUES.map((c, i) => `${i + 1}\n${ts(c[0])} --> ${ts(c[1])}\n${c[2]}\n${c[3]}\n`).join('\n');
  fs.writeFileSync(path.join(__dirname, 'subtitles.srt'), srt);
  console.log('wrote subtitles.srt');
  process.exit(0);
}

(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', (e) => { console.error('page error:', e.message); process.exit(1); });
  await page.goto('file://' + path.join(__dirname, 'scene.html') + (TEXT ? '?text=1' : ''));
  await page.evaluate(() => window.ready);
  const frames = await page.evaluate(() => window.FRAMES);
  const grab = async (i) => {
    const url = await page.evaluate((i) => { renderFrame(i); return document.getElementById('c').toDataURL('image/jpeg', 0.93); }, i);
    return Buffer.from(url.split(',')[1], 'base64');
  };
  const pi = args.indexOf('--preview');
  if (pi > -1) {
    for (const s of args[pi + 1].split(',')) fs.writeFileSync(path.join(__dirname, `pv_${s}${TEXT ? 't' : ''}.jpg`), await grab(Math.round(+s * 30)));
    await browser.close(); return;
  }
  const out = path.join(__dirname, TEXT ? 'anger-brain-subtitled.mp4' : 'anger-brain-clean.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error',
    '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
    '-i', path.join(__dirname, 'final_mix.wav'),
    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '21', '-preset', 'medium',
    '-profile:v', 'high', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let i = 0; i < frames; i++) {
    const buf = await grab(i);
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % 300 === 0) console.log(`frame ${i}/${frames} (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  await browser.close();
  console.log('done:', out);
})();
