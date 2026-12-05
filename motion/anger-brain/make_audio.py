"""Synthesizes the background score + SFX for the anger-neuroscience reel.

Event times follow timing.json (written by build_sync.py from the narration),
so every hit lands on its shot. Kept quiet: the voice is mixed on top by
master_audio.sh with side-chain ducking.
"""
import json
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

TM = json.load(open('timing.json'))
S = [a for a, b in TM['SHOTS']]           # shot starts
E = [b for a, b in TM['SHOTS']]           # shot ends
LEN = [b - a for a, b in TM['SHOTS']]
SIX = TM['SIX_SEC_START']
SR = 44100
DUR = TM['TOTAL']
t = np.arange(int(SR * DUR)) / SR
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
    i0, i1 = int(st * SR), min(t.size, int((st + dur) * SR))
    return i0, i1, t[i0:i1] - st


def tone(st, dur, f, gain, pan=0.0, decay=4.0, harm=(1, .3, .1)):
    i0, i1, tt = at(st, dur)
    if i1 <= i0:
        return
    s = sum(h * np.sin(2 * np.pi * f * (k + 1) * tt) for k, h in enumerate(harm))
    s *= np.exp(-tt * decay) * np.clip(tt / .005, 0, 1)
    sig = np.zeros(t.size); sig[i0:i1] = s; add(sig, gain, pan)


def boom(st, gain=.5, f0=70):
    i0, i1, tt = at(st, 1.4)
    if i1 <= i0:
        return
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


# ---------------- music bed: dark pad (D minor) -> resolves to D major at the 6-second pause shot
def pad(freqs, a, b, gain, fade=2.0):
    e = env(a, b, fade)
    for i, f in enumerate(freqs):
        det = [f * .997, f, f * 1.003]
        s = sum(np.sin(2 * np.pi * d * t + i) for d in det) / 3
        add(s * e * (.7 + .3 * np.sin(2 * np.pi * .07 * t + i)), gain / len(freqs) ** .5, pan=(i % 2 - .5) * .6)

pad([73.42, 110, 146.83, 174.61], 0, S[7] + .6, .16, 1.5)            # Dm
pad([73.42, 110, 146.83, 185.0, 220], S[7] - .4, DUR, .15, 2.5)      # D major (calm)
pad([293.66, 369.99, 440], S[9], DUR, .05, 3)                         # heroic lift
add(lowp(noise, 90) * env(0, DUR, 2), .25)                            # sub rumble
add(lowp(noise, 160) * env(S[3], E[3], .8), .35)                      # hijack rumble swell

# ---------------- cuts
for c in S[1:]:
    whoosh(c)

# ---------------- shot 1: hook impact + shockwave booms (insult starts ~4s in)
boom(0.0, .7, 90)
k1 = (LEN[0] - 4) / 5           # warp: anim time 1..6 -> real 4..end
for k in range(6):
    st = 4 + (k * .9) * k1
    boom(st, .28, 60)
    tone(st, .4, 1400, .02, -.3, decay=9, harm=(1,))

# ---------------- shot 2: fast heartbeat (period .43s) + rising tension
for k in range(int((LEN[1] + .4) / .43)):
    st = S[1] + k * .43
    boom(st, .45, 55); boom(st + .13, .25, 50)
i0, i1, tt = at(S[1], LEN[1] + .4)
f = 220 * 2 ** (tt / LEN[1])
sig = np.zeros(t.size); sig[i0:i1] = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(tt / LEN[1], 0, 1) ** 2 * .6
add(sig, .06)

# ---------------- shot 3: alarm pulse + ring pings once the amygdala ignites
IG = S[2] + 9.0
i0, i1, tt = at(IG - .5, E[2] - IG + .7)
sig = np.zeros(t.size)
sig[i0:i1] = np.sin(2 * np.pi * (620 + 160 * np.sin(2 * np.pi * 1.25 * tt)) * tt) * np.clip(tt / 1, 0, 1) * np.clip((E[2] - IG + .7 - tt) / .5, 0, 1)
add(band(sig, 300, 2000), .035)
k = 0
while IG + k * .8 < E[2]:
    tone(IG + k * .8, 1.2, 880, .05, pan=.2 * (-1) ** k, decay=3)
    boom(IG + k * .8, .15, 80)
    k += 1

# ---------------- shot 4: electric crackle
for _ in range(int(14 * LEN[3])):
    st = S[3] + .2 + rng.uniform(0, LEN[3] - .4)
    i0, i1, tt = at(st, rng.uniform(.02, .09))
    s = band(rng.standard_normal(i1 - i0), 1500, 9000) * np.exp(-tt * 40)
    sig = np.zeros(t.size); sig[i0:i1] = s; add(sig, rng.uniform(.05, .14), rng.uniform(-.8, .8))

# ---------------- shot 5: cool shimmering arpeggio once the PFC lights up
notes = [587.33, 659.25, 880, 987.77, 1174.66, 987.77, 880, 659.25]
k = 0
while S[4] + 3.5 + k * .42 < E[4] - .5:
    tone(S[4] + 3.5 + k * .42, 2.0, notes[k % 8], .04, pan=np.sin(k), decay=1.8, harm=(1, .15)); k += 1
k = 0
while S[4] + 3.5 + k * .65 < E[4]:
    tone(S[4] + 3.5 + k * .65, 1.5, 293.66, .03, decay=2.2, harm=(1, .5)); k += 1

# ---------------- shot 6: data blips converging + shield chime
for _ in range(60):
    st = S[5] + rng.uniform(0, LEN[5] * .5)
    tone(st, .15, rng.choice([1318.5, 1567.98, 1760, 2093]), .025, rng.uniform(-.9, .9), decay=25, harm=(1,))
for f in [587.33, 880, 1174.66]:
    tone(S[5] + 2.9 * LEN[5] / 7, 3.0, f, .06, decay=1.0, harm=(1, .2))

# ---------------- shot 7: static (left) vs calm heartbeat (right)
grow = np.clip((t - S[6]) / (LEN[6] * .78), 0, 1) * env(S[6], E[6] + .2, .4)
add(band(noise, 2000, 7000) * (grow ** 1.5) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 13 * t))), .05, pan=-.85)
beat = S[6] + .3
while beat < E[6] - .2:
    period = 1.0 - .3 * (1 - (beat - S[6]) / LEN[6])
    boom(beat, .18, 50); boom(beat + .14, .1, 46)
    beat += period + .3

# ---------------- shot 8: 6 clock ticks after "شش ثانیه مکث" + breath + chime
for k in range(1, 7):
    tone(SIX + k, .2, 2400, .07, pan=0, decay=40, harm=(1, .4))
    tone(SIX + k, .2, 1200, .05, pan=0, decay=30, harm=(1,))
for f, g in [(587.33, .07), (880, .05), (1174.66, .04), (1479.98, .03)]:
    tone(SIX + 6, 4.0, f, g, decay=.8, harm=(1, .1))
breath = (0.5 - 0.5 * np.cos(2 * np.pi * (t - S[7]) / 5)) * env(S[7] + .3, E[7], .6)
add(band(noise, 400, 2500) * breath, .04)

# ---------------- shot 9: muted red pulses fading out
k = 0
while S[8] + k * .8 < E[8]:
    tone(S[8] + k * .8, .5, 180, .05 * max(0, 1 - k / 15), pan=.3, decay=8, harm=(1, .5, .3)); k += 1

# ---------------- shot 10: heroic swell + spark deflects
for f in [146.83, 220, 293.66]:
    s = sum(np.sin(2 * np.pi * f * h * t) / h for h in range(1, 6))
    add(lowp(s, 1200) * env(S[9], E[9] + 2, 3), .045)
rs = np.random.default_rng(71)
for _ in range(26):
    st = S[9] + (.6 + rs.uniform(0, 6.4) + .9) * LEN[9] / 8
    tone(st, .3, 3000, .025, rs.uniform(-.8, .8), decay=20, harm=(1,))

# ---------------- shot 11: resolve + sparkle
for f, g in [(293.66, .07), (440, .06), (587.33, .05), (739.99, .04), (880, .03)]:
    tone(S[10] + .05, 8, f, g, decay=.35, harm=(1, .2))
k = 0
while S[10] + .3 + k * .3 < DUR - 1:
    tone(S[10] + .3 + k * .3, .8, [1760, 2217.46, 2637.02, 2959.96][k % 4], .018, pan=np.sin(k * 1.3), decay=5, harm=(1,)); k += 1

# ---------------- master
out *= env(-1, DUR, 1.2)[None, :]
out = np.tanh(out * 1.2) / 1.2
out /= np.max(np.abs(out)) / 0.35
wavfile.write('soundtrack.wav', SR, (out.T * 32767).astype(np.int16))
print('wrote soundtrack.wav', out.shape, 'peak', np.max(np.abs(out)))
