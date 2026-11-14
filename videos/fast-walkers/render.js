// Renders anim.html to video frames.
// Usage: node render.js preview <outdir> t1 t2 ...   -> PNG stills
//        node render.js video <out.mp4> [fps]          -> silent H.264 video
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

(async () => {
  const [mode, out, ...rest] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 720, height: 1280 } });
  page.on('pageerror', e => console.error('PAGE ERROR', e.message));
  await page.goto('file://' + path.join(__dirname, 'anim.html'));
  await page.evaluate(() => window.ready);
  const grab = t => page.evaluate(t => { render(t); return document.getElementById('cv').toDataURL('image/jpeg', 0.93); }, t);

  if (mode === 'preview') {
    fs.mkdirSync(out, { recursive: true });
    for (const t of rest.map(Number)) {
      const d = await grab(t);
      fs.writeFileSync(path.join(out, `t${t.toFixed(2)}.jpg`), Buffer.from(d.split(',')[1], 'base64'));
    }
  } else {
    const fps = Number(rest[0] || 30), dur = 60;
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-vf', 'scale=1080:1920:flags=lanczos', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = 0; f < fps * dur; f++) {
      const d = await grab(f / fps);
      if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 150 === 0) console.log('frame', f);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
