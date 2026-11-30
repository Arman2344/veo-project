// moon.js: "Clawd's first step" — one continuous crane shot in Moon City. 1080×1920.
(() => {
  const GY = 1500;                     // ground line (world)
  const U = 30;                        // Clawd size unit (medium shot)
  const EARTH = [800, 150, 150];

  // Clawd's vertical path: crouch, a floaty moon-jump up (easeOut), a hang, a soft fall (ease in), a landing at 7.55
  const T0 = 2.75, TP = 4.6, TH = 5.6, TL = 7.55, HMAX = 780;
  function clawdY(t) {
    if (t < T0 || t >= TL) return GY;
    if (t < TP) return GY - HMAX * easeOut(seg(t, T0, TP));
    if (t < TH) return GY - HMAX - 18 * Math.sin(Math.PI * seg(t, TP, TH));
    const k = seg(t, TH, TL); return GY - HMAX * (1 - k * k * (1.6 - .6 * k));
  }
  function clawdX(t) {
    const step = lerp(470, 540, ease(seg(t, 1.9, 2.35)));
    return t < T0 ? step : lerp(540, 600, ease(seg(t, T0, TL)));
  }
  function camAt(t) {
    const cy0 = 1240, cyTop = 640;
    const up = ease(seg(t, 2.8, 4.7)), down = ease(seg(t, 5.9, 7.9));
    const cy = lerp(lerp(cy0, cyTop, up), 1180, down) + 8 * wob(t, .15);
    const z = lerp(lerp(1.15, 1.0, up), 1.18, down) + .17 * ease(seg(t, 8.1, 9.6)) + .01 * t;
    const cx = 560 + 14 * wob(t, .11, .3) + lerp(0, 40, up) * (1 - down);
    return [cx, cy, z];
  }

  function sky(t) {
    boilSeed('sky');
    paint(rectPts(-400, -900, W + 800, 2600), { wash: PAL.night, ink: null });
    boilSeed('skyband');
    paint(ellPts(560, 900, 1100, 700, 40, 6), { fill: PAL.indigo, fillOp: 150, bleed: .2, tex: .5, ink: null });
    // stars: fixed positions (hash), twinkle on the beat
    for (let i = 0; i < 70; i++) {
      const x = -300 + hash(i * 3.1) * (W + 600), y = -700 + hash(i * 7.7) * 1950, r = 3 + hash(i * 1.3) * 5;
      const tw = .6 + .4 * Math.sin(t * (1.5 + hash(i) * 2) + i);
      boilSeed('st' + i);
      paint(starPts(x, y, r * (0.9 + .2 * tw), .45, 4, hash(i) * 2), { wash: i % 5 ? PAL.cream : PAL.ochre, washOp: 200, ink: null });
    }
  }
  function earth(t, reveal) {
    const [x, y, r] = EARTH, sh = .5 + .5 * Math.sin(t * 2);
    glow(x, y, r * 2.6, '#7FB8FF', .55 + .45 * reveal + .1 * sh * reveal);
    boilSeed('earth');
    paint(ellPts(x, y, r, r, 44, 1.5), { wash: '#5D8FE0', ink: PAL.ink, sw: 1.3 });
    boilSeed('land');
    paint(ellPts(x - 45, y - 30, 62, 48, 18, 6, .4), { wash: PAL.sap, ink: null });
    paint(ellPts(x + 50, y + 45, 55, 38, 18, 6, -.3), { wash: PAL.sap, ink: null });
    paint(ellPts(x - 10, y + 95, 30, 18, 14, 4), { wash: PAL.sap, ink: null });
    boilSeed('cloud');
    paint(rrPts(x - 110, y - 70, 120, 18, 9, 2), { wash: PAL.cream, washOp: 230, ink: null });
    paint(rrPts(x + 10, y + 10, 100, 16, 8, 2), { wash: PAL.cream, washOp: 230, ink: null });
    boilSeed('earthshade');
    paint(ellPts(x + r * .32, y + r * .28, r * .8, r * .8, 30, 2), { fill: '#3A5BB0', fillOp: 120, bleed: .15, tex: .4, ink: null });
  }
  function city(t) {
    // far domes on the horizon, teal with warm windows
    const dome = (x, rx, ry, key) => {
      boilSeed(key);
      const pts = []; for (let i = 0; i <= 20; i++) { const a = Math.PI + i / 20 * Math.PI; pts.push([x + Math.cos(a) * rx, 1340 + Math.sin(a) * ry]); }
      paint(pts, { wash: PAL.teal, ink: PAL.ink, sw: 1.1 });
      for (let k = 0; k < 3; k++) { const wx = x - rx * .45 + k * rx * .45, wy = 1340 - ry * .32; glow(wx, wy, 40, '#FFC766', .5); boilSeed(key + 'w' + k); paint(ellPts(wx, wy, 12, 9, 10, 1), { wash: PAL.ochre, ink: null }); }
    };
    dome(120, 170, 120, 'd1'); dome(930, 210, 150, 'd2'); dome(700, 110, 70, 'd3');
    // a thin tower with a beacon
    boilSeed('tower'); paint(rrPts(820, 980, 34, 380, 14, 2), { wash: PAL.cream, ink: PAL.ink, sw: 1 });
    glow(837, 975, 60, '#FF8F7A', .6 + .4 * pulse(t, 4)); boilSeed('beacon'); paint(ellPts(837, 975, 11, 11, 12, 1), { wash: PAL.rose, ink: null });
  }
  function ground(t) {
    boilSeed('ground');
    const pts = [[-500, 1330]]; for (let i = 0; i <= 12; i++) pts.push([-500 + i * 175, 1340 + 26 * Math.sin(i * 1.7) + jit(3)]); pts.push([1600, 1340], [1600, 2600], [-500, 2600]);
    paint(pts, { wash: '#CFC8BC', ink: null });
    boilSeed('groundshade');
    paint(ellPts(560, 1900, 1100, 360, 40, 6), { fill: '#B4AC9F', fillOp: 150, bleed: .15, tex: .6, ink: null });
    [[180, 1640, 110, 26], [880, 1720, 150, 34], [430, 1880, 90, 22], [990, 1480, 70, 16]].forEach(([x, y, rx, ry], i) => {
      boilSeed('cr' + i); paint(ellPts(x, y, rx, ry, 24, 2), { wash: '#B4AC9F', ink: PAL.ink, sw: .6 });
      boilSeed('crl' + i); paint(ellPts(x + rx * .1, y - ry * .25, rx * .72, ry * .55, 20, 2), { wash: '#C2BAAE', ink: null });
    });
  }
  function rocket() {
    boilSeed('rocket');
    paint(rrPts(60, 620, 230, 890, 100, 2), { wash: PAL.cream, ink: PAL.ink, sw: 1.4 });
    boilSeed('nose');
    paint([[60, 760], [175, 450], [290, 760]].concat([[262, 720], [175, 690], [88, 720]]), { wash: PAL.rose, ink: PAL.ink, sw: 1.4, curv: .4 });
    boilSeed('fins');
    paint([[60, 1250], [-40, 1500], [70, 1500]], { wash: PAL.rose, ink: PAL.ink, sw: 1.3 });
    paint([[290, 1250], [390, 1500], [280, 1500]], { wash: PAL.rose, ink: PAL.ink, sw: 1.3 });
    boilSeed('window'); paint(ellPts(175, 880, 52, 52, 24, 1), { wash: PAL.teal, ink: PAL.ink, sw: 1.3 });
    boilSeed('hatch'); paint(rrPts(120, 1140, 110, 170, 30, 1), { wash: '#E9D9BD', ink: PAL.ink, sw: 1.1 });
    glow(175, 1220, 90, '#FFC766', .45);
    boilSeed('ramp'); paint([[200, 1290], [235, 1290], [430, 1506], [380, 1506]], { wash: '#9FA7B8', ink: PAL.ink, sw: 1.1 });
  }
  function dust(t) {
    // puffs at landing, rising and fading
    const a = t - TL; if (a < 0 || a > 1.2) return;
    const x = clawdX(t);
    for (let i = 0; i < 6; i++) {
      const s = i % 2 ? 1 : -1, k = easeOut(a / 1.2), dx = s * (60 + i * 30) * k, dy = -40 * k - i * 6;
      boilSeed('dust' + i);
      paint(ellPts(x + dx, GY - 10 + dy, 26 + 30 * k, 16 + 18 * k, 14, 3), { wash: PAL.cream, washOp: 200 * (1 - k), ink: null });
    }
  }
  const helmet = (u, sw) => {
    inkLine(ellPts(0, -5.1 * u, 6.3 * u, 6.0 * u, 40, 0), sw * 1.1, PAL.ink, 'ink');
    inkLine([[-4.4 * u, -8.2 * u], [-3.2 * u, -9.6 * u], [-1.6 * u, -10.4 * u]], sw * 1.6, PAL.cream, 'ink', .6);
    inkLine([[4.6 * u, -3.8 * u], [5.3 * u, -2.6 * u]], sw * 1.4, PAL.cream, 'ink');
  };

  function moonShot(t, lt, dur) {
    const [cx, cy, z] = camAt(t);
    camBegin(cx, cy, z);
    sky(t);
    const reveal = ease(seg(t, 3.6, 4.8));
    earth(t, reveal);
    city(t);
    ground(t);
    rocket();
    // emotions across the shot
    const lookE = { lookX: .75, lookY: -.85 };
    const mood = emotions(t, [
      [0, 'nervous', { lookY: .7, lookX: .2 }],
      [1.7, 'determined', { lookX: .4 }],
      [2.85, 'surprised', { lookY: .6 }],
      [3.45, 'scared', { lookY: .7 }],
      [4.5, 'surprised', { ...lookE, emote: '!' }],
      [4.95, 'starstruck', lookE],
      [5.95, 'love', lookE],
      [7.6, 'happy'],
      [8.4, 'proud', { lookX: 0, lookY: 0 }],
    ]);
    const x = clawdX(t), y = clawdY(t);
    // crouch before the hop, stretch on take-off, round at the top, squash on landing
    let sq = mood.sq || 0;
    sq += .2 * ease(seg(t, 2.4, T0)) * (t < T0 ? 1 : 0);
    if (t >= T0 && t < TP) sq += -.22 * (1 - seg(t, T0, T0 + .7));
    sq += .26 * Math.exp(-7 * Math.max(0, t - TL)) * Math.cos(18 * Math.max(0, t - TL)) * (t >= TL ? 1 : 0);
    // arms: flail while scared and rising, wave at Earth on the way down (one arm only; the other drifts)
    let aL = mood.aL, aR = mood.aR;
    if (t > 3.45 && t < 4.5) { aL = .6 + .9 * Math.sin(t * 17); aR = .3 + .9 * Math.sin(t * 15 + 1.3); }
    if (t > 6.2 && t < 7.4) { aR = 1.25 + .35 * Math.sin((t - 6.2) * 11); aL = .1 + .1 * Math.sin(t * 2); }
    const step = stroll(t, 1.9, 2.35, 470, 540, U);
    clawd(x, y, U, { ...mood, dy: (mood.dy || 0) + (t < T0 ? step.dy : 0), sq, aL, aR, walk: step.walk, view: t > 1.9 && t < 2.35 ? 'q' : 'front',
      rot: t > T0 && t < TL ? .06 * Math.sin((t - T0) * 1.3) : 0, draw: helmet, noShadow: y < GY - 20 });
    // shadow on the ground while airborne, shrinking with height
    if (y < GY - 20) { const k = 1 - (GY - y) / (HMAX + 100); boilSeed('shadow'); paint(ellPts(x, GY + 4, 150 * k, 22 * k, 20, 1), { wash: '#A69E92', washOp: 200, ink: null }); }
    dust(t);
    const at = toScreen(x, y - 4 * U);
    camEnd();
    if (lt < .7) iris(...at, lerp(0, 1500, easeIn(lt / .7)), PAL.night);
    if (lt > 9.2) iris(...at, lerp(1500, 0, ease(seg(lt, 9.2, 9.92))), PAL.night);
  }
  shots([[0, moonShot]]);
})();
