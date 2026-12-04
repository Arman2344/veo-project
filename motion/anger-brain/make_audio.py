"""Synthesizes the 80s background score + SFX for the anger-neuroscience reel.

Kept quiet (peak ~ -9 dBFS, mostly much lower) so the Charon narration from
Google AI Studio can sit on top in CapCut. Event times mirror scene.html.
"""
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 44100
DUR = 80
t = np.arange(SR * DUR) / SR
rng = np.random.default_rng(9)
out = np.zeros((2, t.size))
noise = rng.standard_normal(t.size)


def env(a, b, fade=1.0):
    e = np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)
    return e * e * (3 - 2 * e)


def band(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def lowp(x, f):
    return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), x)


def add(sig, gain=1.0, pan=0.0):
    out[0] += sig * gain * np.sqrt((1 - pan) / 2)
    out[1] += sig * gain * np.sqrt((1 + pan) / 2)


def at(st, dur):
    """slice of t for an event"""
    i0, i1 = int(st * SR), min(t.size, int((st + dur) * SR))
    return i0, i1, t[i0:i1] - st


def tone(st, dur, f, gain, pan=0.0, decay=4.0, harm=(1, .3, .1)):
    i0, i1, tt = at(st, dur)
    s = sum(h * np.sin(2 * np.pi * f * (k + 1) * tt) for k, h in enumerate(harm))
    s *= np.exp(-tt * decay) * np.clip(tt / .005, 0, 1)
    sig = np.zeros(t.size); sig[i0:i1] = s; add(sig, gain, pan)


def boom(st, gain=.5, f0=70):
    i0, i1, tt = at(st, 1.4)
    f = f0 * np.exp(-tt * 2.2) + 32
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3.2)
    sig = np.zeros(t.size); sig[i0:i1] = s; add(sig, gain)


def whoosh(center, gain=.18, length=.9):
    i0, i1, tt = at(center - length * .7, length)
    n = rng.standard_normal(i1 - i0)
    e = np.sin(np.pi * tt / length) ** 2
    lo = band(n, 300, 900) * (1 - tt / length) + band(n, 1500, 5000) * (tt / length)
    sig = np.zeros(t.size); sig[i0:i1] = lo * e
    add(sig, gain, pan=-.4); add(np.roll(sig, 300), gain * .8, pan=.4)


# ---------------- music bed: dark pad (D minor) -> resolves to D major at 49s
def pad(freqs, a, b, gain, fade=2.0):
    e = env(a, b, fade)
    for i, f in enumerate(freqs):
        det = [f * .997, f, f * 1.003]
        s = sum(np.sin(2 * np.pi * d * t + i) for d in det) / 3
        add(s * e * (.7 + .3 * np.sin(2 * np.pi * .07 * t + i)), gain / len(freqs) ** .5, pan=(i % 2 - .5) * .6)

pad([73.42, 110, 146.83, 174.61], 0, 49.6, .16, 1.5)          # Dm
pad([73.42, 110, 146.83, 185.0, 220], 48.6, 80, .15, 2.5)     # D major (calm)
pad([293.66, 369.99, 440], 66, 80, .05, 3)                     # heroic lift
add(lowp(noise, 90) * env(0, 80, 2), .25)                      # sub rumble
add(lowp(noise, 160) * env(18, 25, .8), .35)                   # hijack rumble swell

# ---------------- cuts
for c in [6, 12, 18, 25, 33, 40, 49, 57, 66, 74]:
    whoosh(c)

# ---------------- shot 1: hook impact + shockwave booms
boom(0.0, .7, 90)
for k in range(6):
    boom(1 + k * .9, .28, 60)
    tone(1 + k * .9, .4, 1400, .02, -.3, decay=9, harm=(1,))

# ---------------- shot 2: fast heartbeat (period .43s) + rising tension
for k in range(int(6.4 / .43)):
    st = 6 + k * .43
    boom(st, .45, 55); boom(st + .13, .25, 50)
i0, i1, tt = at(6, 6.4)
f = 220 * 2 ** (tt / 6.4 * 1.0)
sig = np.zeros(t.size); sig[i0:i1] = np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / 6.4) ** 2 * .6
add(sig, .06)

# ---------------- shot 3: alarm pulse + ring pings (every .8s from 13.5)
i0, i1, tt = at(13, 5.2)
sig = np.zeros(t.size)
sig[i0:i1] = np.sin(2 * np.pi * (620 + 160 * np.sin(2 * np.pi * 1.25 * tt)) * tt) * np.clip(tt / 1, 0, 1) * np.clip((5.2 - tt) / .5, 0, 1)
add(band(sig, 300, 2000), .035)
for k in range(6):
    tone(13.5 + k * .8, 1.2, 880, .05, pan=.2 * (-1) ** k, decay=3)
    boom(13.5 + k * .8, .15, 80)

# ---------------- shot 4: electric crackle
for _ in range(90):
    st = 18.2 + rng.uniform(0, 6.4)
    i0, i1, tt = at(st, rng.uniform(.02, .09))
    s = band(rng.standard_normal(i1 - i0), 1500, 9000) * np.exp(-tt * 40)
    sig = np.zeros(t.size); sig[i0:i1] = s; add(sig, rng.uniform(.05, .14), rng.uniform(-.8, .8))

# ---------------- shot 5: cool shimmering pentatonic arpeggio (calming)
notes = [587.33, 659.25, 880, 987.77, 1174.66, 987.77, 880, 659.25]
for k in range(16):
    tone(26 + k * .42, 2.0, notes[k % 8], .045, pan=np.sin(k), decay=1.8, harm=(1, .15))
for k in range(9):  # cyan waves leaving the PFC
    tone(26 + k * .65, 1.5, 293.66, .035, decay=2.2, harm=(1, .5))

# ---------------- shot 6: data blips converging + shield chime
for _ in range(40):
    st = 33 + rng.uniform(0, 3.5)
    tone(st, .15, rng.choice([1318.5, 1567.98, 1760, 2093]), .025, rng.uniform(-.9, .9), decay=25, harm=(1,))
for f in [587.33, 880, 1174.66]:
    tone(35.9, 3.0, f, .06, decay=1.0, harm=(1, .2))

# ---------------- shot 7: static (left) vs calm heartbeat (right)
grow = np.clip((t - 40) / 7, 0, 1) * env(40, 49.2, .4)
add(band(noise, 2000, 7000) * (grow ** 1.5) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 13 * t))), .05, pan=-.85)
beat = 40.3
while beat < 48.8:
    period = 1.0 - .3 * (1 - (beat - 40) / 9)
    boom(beat, .18, 50); boom(beat + .14, .1, 46)
    beat += period + .3

# ---------------- shot 8: 6 clock ticks (50.8 .. 55.8) + breath + chime
for k in range(1, 7):
    tone(49.8 + k, .2, 2400, .07, pan=0, decay=40, harm=(1, .4))
    tone(49.8 + k, .2, 1200, .05, pan=0, decay=30, harm=(1,))
for f, g in [(587.33, .07), (880, .05), (1174.66, .04), (1479.98, .03)]:
    tone(55.8, 4.0, f, g, decay=.8, harm=(1, .1))
breath = (0.5 - 0.5 * np.cos(2 * np.pi * (t - 49) / 8)) * env(49.3, 57, .6)
add(band(noise, 400, 2500) * breath, .05)

# ---------------- shot 9: muted red pulses fading out
for k in range(10):
    tone(57 + k * .8, .5, 180, .05 * (1 - k / 11), pan=.3, decay=8, harm=(1, .5, .3))

# ---------------- shot 10: heroic swell + spark deflects
for f in [146.83, 220, 293.66]:
    s = sum(np.sin(2 * np.pi * f * h * t) / h for h in range(1, 6))
    add(lowp(s, 1200) * env(66, 76, 3), .045)
rs = np.random.default_rng(71)
for _ in range(26):
    st = 66.6 + rs.uniform(0, 6.4) + .9
    tone(st, .3, 3000, .025, rs.uniform(-.8, .8), decay=20, harm=(1,))

# ---------------- shot 11: resolve + sparkle
for f, g in [(293.66, .07), (440, .06), (587.33, .05), (739.99, .04), (880, .03)]:
    tone(74.05, 6, f, g, decay=.45, harm=(1, .2))
for k in range(18):
    tone(74.3 + k * .3, .8, [1760, 2217.46, 2637.02, 2959.96][k % 4], .02, pan=np.sin(k * 1.3), decay=5, harm=(1,))

# ---------------- master
out *= env(-1, 80, .8)[None, :]
out = np.tanh(out * 1.2) / 1.2
out /= np.max(np.abs(out)) / 0.35
wavfile.write('soundtrack.wav', SR, (out.T * 32767).astype(np.int16))
print('wrote soundtrack.wav', out.shape, 'peak', np.max(np.abs(out)))
