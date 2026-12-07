"""Synthesizes the 42s soundtrack for thought-to-action-short.mp4.

Follows the video's arc: tense drone + heartbeat (hook/problem), alarm pulse
(brain), rising major progression with a beat (3 steps), countdown ticks and a
big impact on "حرکت کن!", uplifting outro. Whooshes on every scene cut.
"""
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 44100
DUR = 42
t = np.arange(SR * DUR) / SR
rng = np.random.default_rng(11)
out = np.zeros((2, t.size))
noise = rng.standard_normal(t.size)


def env(a, b, fade=.8):
    e = np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)
    return e * e * (3 - 2 * e)


def lowp(x, f):
    return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), x)


def band(x, lo, hi):
    return sosfilt(butter(3, [lo, hi], 'band', fs=SR, output='sos'), x)


def add(sig, g=1., pan=0.):
    out[0] += sig * g * np.sqrt((1 - pan) / 2)
    out[1] += sig * g * np.sqrt((1 + pan) / 2)


def hit(at, f0=55, dur=.6, g=1., click=.3):
    m = (t >= at) & (t < at + dur); tt = t[m] - at
    s = np.zeros(t.size)
    f = f0 * (1 + 2.5 * np.exp(-tt * 30))
    s[m] = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 6 / dur)
    s[m] += click * noise[m] * np.exp(-tt * 80)
    add(s, g)


def whoosh(at, d=.7, g=.35):
    m = (t >= at - d) & (t < at + .2); tt = (t[m] - (at - d)) / (d + .2)
    s = np.zeros(t.size); s[m] = noise[m] * np.sin(np.pi * tt) ** 2
    add(band(s, 400, 5000), g, -.3); add(band(s, 600, 7000), g * .7, .3)


def chord(freqs, a, b, g, bright=1.):
    for i, f in enumerate(freqs):
        sig = sum(np.sin(2 * np.pi * f * k * t + i) / k ** (2.2 - bright) for k in (1, 2, 3))
        add(sig * env(a, b, .6) * (.8 + .2 * np.sin(2 * np.pi * .3 * t + i)), g, pan=(i - len(freqs) / 2) * .25)


def pluck(at, f, g=.18, pan=0.):
    m = (t >= at) & (t < at + 1.2); tt = t[m] - at
    s = np.zeros(t.size); s[m] = (np.sin(2 * np.pi * f * tt) + .4 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 4)
    add(s, g, pan)


# 0–11 tense drone + heartbeat
for f, g in [(55, .25), (82.4, .12), (116.5, .06)]:
    add(np.sin(2 * np.pi * f * t) * env(0, 11.3, 1), g)
add(lowp(noise, 150) * env(0, 11, 1), .25)
for b in np.arange(.4, 11, .85):
    hit(b, 50, .35, .55, .05); hit(b + .22, 48, .3, .35, .03)

# 11–19 brain alarm: pulsing minor cluster + siren-ish swell
alarm = np.sin(2 * np.pi * (440 + 30 * np.sin(2 * np.pi * 7 * t)) * t) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 3 * t)))
add(band(alarm, 300, 1200) * env(13, 16.5, .4), .05)
chord([69.3, 103.8, 138.6, 164.8], 11, 19.2, .09, .4)
for b in np.arange(11, 19, .5):
    hit(b, 45, .4, .45, .08)
hit(13.2, 40, 1.2, 1.0, .4)

# 19–33 rising progression with beat (C – G – Am – F, then up)
prog = [([130.8, 164.8, 196.0, 261.6], 19), ([98.0, 123.5, 146.8, 196.0], 22.5),
        ([110.0, 130.8, 164.8, 220.0], 26), ([87.3, 110.0, 130.8, 174.6], 29.5)]
for fr, a in prog:
    chord(fr, a, a + 3.7, .07, 1.)
    chord([f * 2 for f in fr], a, a + 3.7, .025, 1.)
bpm = 120; beat = 60 / bpm
for k, b in enumerate(np.arange(19, 33, beat)):
    hit(b, 52, .35, .6 if k % 2 == 0 else .3, .1)
    m = (t >= b + beat / 2) & (t < b + beat / 2 + .06)
    s = np.zeros(t.size); s[m] = noise[m] * np.exp(-(t[m] - b - beat / 2) * 70)
    add(band(s, 6000, 12000), .25, .4)
arp = [523.3, 659.3, 784.0, 1046.5]
for k, b in enumerate(np.arange(20, 33, beat / 2)):
    pluck(b, arp[k % 4] * (1 if b < 26 else 1.122), .05, pan=.5 * np.sin(k))
for at in (20, 24.2, 28.4):  # step reveals
    pluck(at, 1568, .22); pluck(at + .08, 2093, .15)

# 33–37.75 countdown: riser + ticks
rise = np.sin(2 * np.pi * np.cumsum(200 + 800 * np.clip((t - 33) / 4.75, 0, 1) ** 2) / SR)
add(rise * env(33.2, 37.75, .3) * .5, .08)
add(band(noise, 1500, 8000) * np.clip((t - 33) / 4.75, 0, 1) ** 2 * (t < 37.75), .08)
for k in range(5):
    at = 34 + k * .75
    hit(at, 70 + k * 10, .4, .7, .2); pluck(at, 880 * (1 + k * .12), .25)

# 37.75 impact + uplifting outro
hit(37.75, 38, 2.2, 1.4, .6)
whoosh(37.75, .9, .5)
chord([130.8, 164.8, 196.0, 261.6, 329.6], 37.75, 42.2, .08, 1.2)
chord([261.6, 329.6, 392.0, 523.3], 37.9, 42.2, .03, 1.2)
for k, b in enumerate(np.arange(38, 42, beat)):
    hit(b, 52, .3, .45, .1)
    pluck(b, [523.3, 784.0, 659.3, 1046.5][k % 4], .1, pan=.4 * np.sin(k))

for c in (5, 11, 19, 33):
    whoosh(c)

out /= np.max(np.abs(out)) * 1.12
out *= np.clip(t / .3, 0, 1) * np.clip((DUR - t) / 1.2, 0, 1)
wavfile.write('soundtrack.wav', SR, (out.T * 32767).astype(np.int16))
print('ok')
