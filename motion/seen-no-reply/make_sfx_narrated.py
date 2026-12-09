"""SFX/music bed for the narrated version: same design as make_audio.py, but every event is
placed in video time via timeline.json (scene time -> video time), and the bed is kept lower
so the Gemini narration sits on top (it is also side-chain ducked at mix time)."""
import json
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

TL = json.load(open('timeline.json'))
V = lambda s: float(np.interp(s, TL['S'], TL['V']))
SR = 48000
DUR = TL['end']
t = np.arange(int(SR * DUR)) / SR
rng = np.random.default_rng(5)
out = np.zeros((2, t.size))
noise = rng.standard_normal(t.size)


def env(a, b, fade=.6):
    a, b = V(a), V(b)
    e = np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)
    return e * e * (3 - 2 * e)


def bp(x, lo, hi):
    return sosfilt(butter(3, [lo, hi], 'band', fs=SR, output='sos'), x)


def add(sig, g=1., pan=0.):
    out[0] += sig * g * np.sqrt((1 - pan) / 2)
    out[1] += sig * g * np.sqrt((1 + pan) / 2)


def burst(at, dur):  # 'at' already in video time
    m = (t >= at) & (t < at + dur)
    return m, t[m] - at


def thump(at, f0=50, dur=.35, g=.6):
    m, tt = burst(at, dur); s = np.zeros(t.size)
    f = f0 * (1 + 1.5 * np.exp(-tt * 35))
    s[m] = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
    add(s, g)


def hit(at, g=1.):
    at = V(at); thump(at, 40, 1.4, g)
    m, tt = burst(at, .5); s = np.zeros(t.size); s[m] = noise[m] * np.exp(-tt * 14)
    add(bp(s, 200, 6000), .35 * g)


def whoosh(at, d=.5, g=.4):
    at = V(at); m, tt = burst(at, d); s = np.zeros(t.size); x = tt / d
    s[m] = noise[m] * np.sin(np.pi * x) ** 2
    add(bp(s, 300, 2000), g * .8, -.3); add(bp(s, 1500, 7000), g * .6, .3)


def blip(at, f, dur=.18, g=.25, pan=0., raw=False):
    at = at if raw else V(at); m, tt = burst(at, dur); s = np.zeros(t.size)
    s[m] = (np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 22 / dur * .3)
    add(s, g, pan)


def pop(at, g=.5):
    at = V(at); m, tt = burst(at, .12); s = np.zeros(t.size)
    s[m] = np.sin(2 * np.pi * (900 - 5000 * tt) * tt) * np.exp(-tt * 40)
    add(s, g); m, tt = burst(at, .08); s = np.zeros(t.size); s[m] = noise[m] * np.exp(-tt * 70); add(bp(s, 1000, 8000), g * .4)


def pad(freqs, a, b, g, fade=1.):
    e = env(a, b, fade)
    for i, f in enumerate(freqs):
        sig = sum(np.sin(2 * np.pi * f * k * t + i * 1.3) / k ** 1.8 for k in (1, 2, 3))
        add(sig * e * (.8 + .2 * np.sin(2 * np.pi * .23 * t + i)), g, pan=(i - len(freqs) / 2) * .22)


def send(at):
    whoosh(at - .25, .35, .35); blip(at + .08, 1320, .12, .22); blip(at + .14, 1760, .14, .18)


send(0.3)
blip(1.0, 2093, .12, .18, .2); blip(1.09, 2637, .14, .16, .2)
e = env(2.4, 15.2, .5)
for k, f in enumerate([55, 82.4]):
    add(np.sin(2 * np.pi * f * t) * e, .12 / (k + 1))
whoosh(2.55, .45, .35); hit(3.0, 1.0)
bt = V(3.4)
while bt < V(15):
    rate = np.interp(bt, [V(3), V(15)], [62, 120]) / 60
    thump(bt, 52, .3, .5); thump(bt + .2 / rate * .9, 48, .28, .3)
    bt += 1 / rate
add(bp(noise, 3000, 9000) * env(8, 15, 1), .012)
pad([69.3, 103.8, 146.8], 8, 15.2, .05, .8)
for at in (8.4, 10.4, 12.4):
    whoosh(at - .1, .25, .2); pop(at + .05, .5); pop(at + 2.0, .35)
hit(12.0, .9)
whoosh(14.8, .6, .4)
for at in np.arange(V(15.5), V(20.4), 1.4):
    blip(at, 1400, .35, .10, np.sin(at), raw=True)
hit(20.5, 1.0); blip(23.4, 880, .5, .12)
whoosh(26.8, .5, .35); hit(27.0, .6)
pad([130.8, 196.0, 261.6, 329.6], 27, 35.4, .05, 1.2)
for at in (27.6, 28.6, 29.6):
    blip(at, 1046.5, .6, .10)
pad([146.8, 220.0, 293.7, 370.0], 35, 50.4, .045, .8)
for k, b in enumerate(np.arange(V(35.5), V(50), .5)):
    thump(b, 55, .25, .3 if k % 2 == 0 else .15)
    m, tt = burst(b + .25, .05); s = np.zeros(t.size); s[m] = noise[m] * np.exp(-tt * 80); add(bp(s, 6000, 12000), .1, .3)
for at in (35.0, 40.0, 45.0):
    whoosh(at - .3, .35, .3); blip(at + .05, 1568, .6, .22); blip(at + .12, 2349, .6, .14)
for i in range(10):
    pop(40.2 + i * .15, .18)
hit(42.0, .9); send(43.1)
whoosh(49.9, .6, .35)
pad([146.8, 220.0, 293.7], 50, 58, .04, 1.)
blip(51.3, 2093, .12, .16, .2); blip(51.39, 2637, .14, .14, .2)
for i, at in enumerate((51.0, 51.25, 51.5)):
    blip(at, [1046.5, 1318.5, 1568][i], .3, .12)
whoosh(57.35, .45, .4)

out /= np.max(np.abs(out)) * 1.1
out *= np.clip(t / .05, 0, 1) * np.clip((DUR - t) / .3, 0, 1)
wavfile.write('sfx-narrated.wav', SR, (out.T * 32767).astype(np.int16))
print('ok', round(DUR, 2))
