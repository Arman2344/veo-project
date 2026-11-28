// Renders scene.html frame-by-frame and encodes to MP4 with a synthesized ambient soundtrack.
// Usage: node render.js [--preview t1,t2,...]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 } });
  await page.goto('file://' + path.join(__dirname, 'scene.html'));
  const frames = await page.evaluate(() => window.FRAMES);
  const grab = async (i) => {
    const url = await page.evaluate((i) => { renderFrame(i); return document.getElementById('c').toDataURL('image/jpeg', 0.93); }, i);
    return Buffer.from(url.split(',')[1], 'base64');
  };

  const pi = process.argv.indexOf('--preview');
  if (pi > -1) {
    for (const s of process.argv[pi + 1].split(',')) fs.writeFileSync(path.join(__dirname, `preview_${s}s.jpg`), await grab(Math.round(+s * 30)));
    await browser.close(); return;
  }

  const dur = frames / 30;
  const out = path.join(__dirname, 'solar-system.mp4');
  // ambient space pad: detuned low chord with slow swells
  const aexpr = `0.18*sin(2*PI*55*t)*(0.6+0.4*sin(2*PI*0.11*t))+0.12*sin(2*PI*82.4*t+sin(2*PI*0.2*t))+0.09*sin(2*PI*110.3*t)*(0.5+0.5*sin(2*PI*0.07*t+1))+0.05*sin(2*PI*164.8*t)*(0.5+0.5*sin(2*PI*0.13*t))+0.03*sin(2*PI*329.6*t)*(0.5+0.5*sin(2*PI*0.3*t))`;
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error',
    '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
    '-f', 'lavfi', '-i', `aevalsrc='${aexpr}|${aexpr}':s=44100:d=${dur}`,
    '-filter_complex', `[1:a]aecho=0.8:0.85:600|1100:0.35|0.25,lowpass=f=1800,afade=t=in:d=2,afade=t=out:st=${dur - 2}:d=2,volume=1.4[a]`,
    '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'medium',
    '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });

  for (let i = 0; i < frames; i++) {
    const buf = await grab(i);
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % 60 === 0) process.stdout.write(`frame ${i}/${frames}\n`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  await browser.close();
  console.log('done:', out);
})();
