// Renders moon-city.html (1080x1920, 60s) and muxes it with space-sounds.wav.
// Usage: node render-moon.js [--preview t1,t2,...]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.join(__dirname, 'moon-city.html'));
  await page.evaluate(() => window.ready);
  const frames = await page.evaluate(() => window.FRAMES);
  const grab = async (i) => {
    const url = await page.evaluate((i) => { renderFrame(i); return document.getElementById('c').toDataURL('image/jpeg', 0.92); }, i);
    return Buffer.from(url.split(',')[1], 'base64');
  };
  const pi = process.argv.indexOf('--preview');
  if (pi > -1) {
    for (const s of process.argv[pi + 1].split(',')) fs.writeFileSync(path.join(__dirname, `pv_${s}.jpg`), await grab(Math.round(+s * 30)));
    await browser.close(); return;
  }
  const out = path.join(__dirname, 'moon-city-reels.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error',
    '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
    '-i', path.join(__dirname, 'space-sounds.wav'),
    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium',
    '-profile:v', 'high', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < frames; i++) {
    const buf = await grab(i);
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % 300 === 0) console.log(`frame ${i}/${frames}`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  await browser.close();
  console.log('done:', out);
})();
