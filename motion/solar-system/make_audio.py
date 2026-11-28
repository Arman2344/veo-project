"""Synthesizes the 60s soundtrack for moon-city-reels.mp4.

Layers are modelled on NASA plasma-wave sonifications (Saturn radio emissions,
Earth's "chorus" waves, Jupiter's magnetosphere) plus a cinematic pad, whooshes
on every cut and bell pings as planet names appear.
"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 44100
DUR = 60
t = np.arange(SR * DUR) / SR
rng = np.random.default_rng(7)
out = np.zeros((2, t.size))


def env(a, b, fade=1.5):
    """1 inside [a,b] with smooth fades."""
    e = np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)
    return e * e * (3 - 2 * e)


def band(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def lowp(x, f):
    return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), x)


def add(sig, gain=1.0, pan=0.0):
    out[0] += sig * gain * np.sqrt((1 - pan) / 2)
    out[1] += sig * gain * np.sqrt((1 + pan) / 2)


noise = rng.standard_normal(t.size)

# --- cinematic drone across the whole piece (A minor-ish, slowly evolving)
for f, g in [(55, .30), (82.41, .18), (110, .14), (164.8, .08), (220, .05)]:
    lfo = .6 + .4 * np.sin(2 * np.pi * (.05 + f / 5000) * t + f)
    add(np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * .1 * t)) * lfo, g * .55, pan=np.sin(f) * .4)
add(lowp(noise, 120) * env(0, 60, 3), .35)  # deep space rumble

# --- Saturn-like radio emission: descending whistles (shot A + E)
def whistles(a, b, n, lo, hi, gain):
    for _ in range(n):
        st = rng.uniform(a, b - 2.5); d = rng.uniform(1.2, 2.6)
        f0, f1 = rng.uniform(hi * .7, hi), rng.uniform(lo, lo * 1.6)
        m = (t >= st) & (t < st + d); tt = t[m] - st
        f = f0 * (f1 / f0) ** (tt / d)
        ph = 2 * np.pi * np.cumsum(f) / SR
        e = np.sin(np.pi * tt / d) ** 2
        s = np.zeros(t.size); s[m] = (np.sin(ph) + .3 * np.sin(2 * ph)) * e
        add(s, gain, pan=rng.uniform(-.7, .7))
whistles(0.5, 9.5, 9, 300, 2200, .10)
whistles(52, 60, 5, 300, 1800, .07)
add(band(noise, 800, 3000) * (.5 + .5 * np.sin(2 * np.pi * 3.3 * t)) * env(0, 9.5), .025)

# --- station: mechanical hum + warm chord + telemetry beeps (shot B)
eB = env(8, 25, 1.5)
hum = sum(np.sin(2 * np.pi * 60 * k * t) / k for k in range(1, 6))
add(lowp(hum, 400) * eB * (.8 + .2 * np.sin(2 * np.pi * .5 * t)), .07)
for f in [220, 261.6, 329.6, 392]:
    add(np.sin(2 * np.pi * f * t) * (.5 + .5 * np.sin(2 * np.pi * .13 * t + f)) * eB, .045, pan=(f - 300) / 300)
for st in np.arange(9.5, 24, 1.7):
    for k in range(2):
        m = (t >= st + k * .14) & (t < st + k * .14 + .08); s = np.zeros(t.size)
        s[m] = np.sin(2 * np.pi * (1760 if k else 1320) * t[m]) * np.hanning(m.sum())
        add(s, .05, pan=.5 * np.sin(st))

# --- Earth "chorus": rising bird-like chirps (shot C)
for _ in range(70):
    st = rng.uniform(25, 40); d = rng.uniform(.12, .35)
    f0 = rng.uniform(900, 1600); f1 = f0 * rng.uniform(1.6, 2.6)
    m = (t >= st) & (t < st + d); tt = t[m] - st
    ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * (tt / d) ** 1.4) / SR
    s = np.zeros(t.size); s[m] = np.sin(ph) * np.sin(np.pi * tt / d) ** 2
    add(s, .07, pan=rng.uniform(-.8, .8))
for f in [196, 246.9, 293.7, 370]:  # hopeful major pad under earthrise
    add(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * .2 * t)) * env(25, 41, 3), .05, pan=(f - 280) / 250)

# --- Jupiter magnetosphere: wobbling filtered plasma noise (shot D)
eD = env(40, 53, 1.5)
wob = .5 + .5 * np.sin(2 * np.pi * (2 + 1.5 * np.sin(2 * np.pi * .15 * t)) * t)
add(band(noise, 180, 900) * wob * eD, .09)
add(band(noise, 2000, 5000) * (.5 + .5 * np.sin(2 * np.pi * 7 * t)) * eD, .02)
for i in range(8):  # bell pings as each planet label appears
    st = 41.5 + i * .4; f = 880 * 2 ** ([0, 3, 7, 10, 12, 15, 19, 22][i] / 12)
    m = t >= st; tt = t[m] - st; s = np.zeros(t.size)
    s[m] = (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt * 3)
    add(s, .07, pan=-.6 + i * .17)

# --- finale swell + low impact
eE = env(52, 60, 2)
for f in [110, 164.8, 220, 277.2, 329.6, 440]:
    add(np.sin(2 * np.pi * f * t) * eE * np.clip((t - 52) / 5, 0, 1), .05)
m = t >= 53; tt = t[m] - 53; s = np.zeros(t.size)
s[m] = np.sin(2 * np.pi * 45 * tt * (1 - .15 * tt.clip(0, 2))) * np.exp(-tt * 1.5); add(s, .45)

# --- whooshes into each cut
for c in [8, 24, 40, 52]:
    e = np.exp(-((t - c - .4) / .45) ** 2)
    sweep = band(noise, 300, 4000) * e
    add(sweep, .22, pan=-.5); add(np.roll(sweep, 900), .22, pan=.5)

# --- space reverb
ir_t = np.arange(int(SR * 3.5)) / SR
for ch in range(2):
    ir = rng.standard_normal(ir_t.size) * np.exp(-ir_t * 1.6)
    ir = lowp(ir, 5000); ir /= np.sqrt((ir ** 2).sum())
    out[ch] = .65 * out[ch] + .45 * fftconvolve(out[ch], ir)[:t.size]

out *= env(0, 60, 1.5)
out /= np.abs(out).max() * 1.12
wavfile.write('space-sounds.wav', SR, (out.T * 32767).astype(np.int16))
print('ok')
