// Renders scene.html (1080x1920, 58s) and muxes it with soundtrack.wav (loudness-normalised).
// Usage: node render.js            -> seen-no-reply-short.mp4 (original 58s, music only)
//        node render.js --voice    -> video-narrated-silent.mp4 (timed to timeline.json; audio mixed separately)
//        node render.js --preview 1,5.5,12   -> pv_<t>.jpg
//        node render.js --voice --fb  -> video-fb-silent.mp4 (Facebook Reels safe-zone layout)
//        node render.js --cover    -> cover.jpg
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.join(__dirname, 'scene.html'));
  await page.evaluate(() => window.ready);
  const voice = process.argv.includes('--voice');
  const fbMode = process.argv.includes('--fb');
  if (fbMode) await page.evaluate(() => { window.FB = true; });
  if (voice) await page.evaluate((tl) => { window.TL = tl; window.FRAMES = Math.ceil(tl.end * 30); }, JSON.parse(fs.readFileSync(path.join(__dirname, 'timeline.json'), 'utf8')));
  const frames = await page.evaluate(() => window.FRAMES);
  const grab = async (fn, i, q = 0.92) => {
    const url = await page.evaluate(([fn, i, q]) => { window[fn](i); return document.getElementById('c').toDataURL('image/jpeg', q); }, [fn, i, q]);
    return Buffer.from(url.split(',')[1], 'base64');
  };
  if (process.argv.includes('--cover')) {
    fs.writeFileSync(path.join(__dirname, 'cover.jpg'), await grab('renderCover', 0, 0.9));
    await browser.close(); return;
  }
  const pi = process.argv.indexOf('--preview');
  if (pi > -1) {
    for (const s of process.argv[pi + 1].split(',')) fs.writeFileSync(path.join(__dirname, `${fbMode ? 'fb_' : ''}pv_${s}.jpg`), await grab('renderFrame', Math.round(+s * 30)));
    await browser.close(); return;
  }
  const out = path.join(__dirname, voice ? (fbMode ? 'video-fb-silent.mp4' : 'video-narrated-silent.mp4') : 'seen-no-reply-short.mp4');
  const args = voice
    ? ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-an', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'veryfast', '-movflags', '+faststart', out]
    : null;
  const ff = spawn('ffmpeg', args || ['-y', '-loglevel', 'error',
    '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
    '-i', path.join(__dirname, 'soundtrack.wav'),
    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'veryfast',
    '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < frames; i++) {
    const buf = await grab('renderFrame', i);
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % 300 === 0) console.log(`frame ${i}/${frames}`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  await browser.close();
  console.log('done:', out);
})();
