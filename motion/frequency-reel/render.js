// Renders scene.html frame-by-frame (parallel workers) and muxes soundtrack.wav.
// Usage:
//   node render.js --preview 3,10.5,40      -> preview/preview_<t>s.jpg
//   node render.js                           -> frequency-reel.mp4
const { chromium } = require('playwright');
const { spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const HERE = __dirname;
const TL = JSON.parse(fs.readFileSync(path.join(HERE, 'timeline.json'), 'utf8'));
const FPS = 30;
const FRAMES = Math.ceil(TL.total * FPS);

async function openPage(browser) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.addInitScript(`window.TL = ${JSON.stringify(TL)};`);
  page.on('pageerror', (e) => console.error('PAGE ERROR', e.message));
  await page.goto('file://' + path.join(HERE, 'scene.html'));
  await page.evaluate(() => window.ready);
  return page;
}
const grab = async (page, i, q = 0.93) => {
  const url = await page.evaluate(([i, q]) => { renderFrame(i); return document.getElementById('c').toDataURL('image/jpeg', q); }, [i, q]);
  return Buffer.from(url.split(',')[1], 'base64');
};

async function worker(idx, of) {
  const a = Math.floor((FRAMES * idx) / of), b = Math.floor((FRAMES * (idx + 1)) / of);
  const browser = await chromium.launch();
  const page = await openPage(browser);
  const out = path.join(HERE, `seg_${idx}.mp4`);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-tune', 'film', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = a; i < b; i++) {
    const buf = await grab(page, i);
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if ((i - a) % 150 === 0) console.log(`[w${idx}] ${i - a}/${b - a}`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  await browser.close();
}

(async () => {
  const pi = process.argv.indexOf('--preview');
  if (pi > -1) {
    const browser = await chromium.launch();
    const page = await openPage(browser);
    fs.mkdirSync(path.join(HERE, 'preview'), { recursive: true });
    for (const s of process.argv[pi + 1].split(',')) fs.writeFileSync(path.join(HERE, 'preview', `p_${s}.jpg`), await grab(page, Math.round(+s * FPS), 0.85));
    await browser.close();
    return;
  }
  const wi = process.argv.indexOf('--worker');
  if (wi > -1) { await worker(+process.argv[wi + 1], +process.argv[wi + 2]); return; }

  const N = +(process.env.WORKERS || 4);
  console.log(`rendering ${FRAMES} frames with ${N} workers`);
  await Promise.all([...Array(N).keys()].map((i) => new Promise((res, rej) => {
    const p = spawn(process.execPath, [__filename, '--worker', String(i), String(N)], { stdio: 'inherit' });
    p.on('close', (c) => (c === 0 ? res() : rej(new Error('worker ' + i + ' failed'))));
  })));
  const list = path.join(HERE, 'segs.txt');
  fs.writeFileSync(list, [...Array(N).keys()].map((i) => `file 'seg_${i}.mp4'`).join('\n'));
  const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-i', path.join(HERE, 'soundtrack.wav'),
    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
    path.join(HERE, 'frequency-reel.mp4')], { stdio: 'inherit' });
  if (r.status !== 0) process.exit(1);
  for (let i = 0; i < N; i++) fs.unlinkSync(path.join(HERE, `seg_${i}.mp4`));
  fs.unlinkSync(list);
  console.log('done -> frequency-reel.mp4');
})();
