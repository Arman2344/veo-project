"""Synthesizes the soundtrack (music bed + SFX) for the 60s video. Output: soundtrack.wav"""
import numpy as np, wave, sys

SR = 44100
DUR = 60.0
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(1)
t_all = np.arange(N) / SR


def put(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N:
        return
    j = min(N, i + len(sig))
    out[i:j] += sig[: j - i] * gain


def env(n, a=0.01, r=0.2):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lowpass(x, k):
    y = np.zeros_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc); y[i] = acc
    return y


# ---- music bed: chord pad per scene ----
def note(m): return 440 * 2 ** ((m - 69) / 12)
chords = {  # midi notes
    'Am': [57, 60, 64, 69], 'F': [53, 57, 60, 65], 'C': [48, 55, 60, 64], 'G': [55, 59, 62, 67],
    'Dm': [50, 57, 62, 65], 'E': [52, 56, 59, 64],
}
prog = [(0, 4, 'Am'), (4, 8, 'F'), (8, 13, 'Dm'), (16, 21, 'Am'), (21, 26, 'E'), (26, 30.5, 'F'), (30.5, 35, 'C'),
        (35, 39, 'Am'), (39, 43, 'G'), (43, 46.8, 'F'), (46.8, 50, 'G'), (50, 53, 'C'), (53, 56, 'G'), (56, 60, 'Am')]
for a, b, ch in prog:
    n = int((b - a) * SR); t = np.arange(n) / SR
    sig = np.zeros(n)
    for m in chords[ch]:
        f = note(m)
        sig += np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.003 * t) + .25 * np.sin(2 * np.pi * f * 2 * t)
    lfo = .75 + .25 * np.sin(2 * np.pi * .5 * t)
    put(sig * lfo * env(n, .25, .35), a, .018)
    # sub bass
    put(np.sin(2 * np.pi * note(chords[ch][0] - 12) * t) * env(n, .05, .3), a, .09)

# ---- drums (100 bpm) ----
def kick():
    n = int(.35 * SR); t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
def hat():
    n = int(.06 * SR); x = rng.standard_normal(n)
    return np.diff(np.concatenate([[0], x])) * np.exp(-np.arange(n) / SR * 60)
def clap():
    n = int(.18 * SR); x = rng.standard_normal(n)
    return np.diff(np.concatenate([[0], x])) * np.exp(-np.arange(n) / SR * 22)
beat = 60 / 100
for a, b, full in [(3.3, 13, True), (26, 35, True), (35, 50, True), (50, 56, False), (56, 60, True)]:
    k = 0; t = a
    while t < b - .05:
        put(kick(), t, .55 if (k % 2 == 0 or full) else .0)
        if full and k % 2 == 1: put(clap(), t, .12)
        put(hat(), t + beat / 2, .07)
        t += beat; k += 1

# ---- whooshes at cuts ----
def whoosh(d=.7, up=True):
    n = int(d * SR); x = rng.standard_normal(n)
    t = np.arange(n) / n
    kk = .02 + .35 * (t if up else 1 - t)
    y = np.zeros(n); acc = 0.0
    for i in range(n):
        acc += kk[i] * (x[i] - acc); y[i] = acc
    return y * np.sin(np.pi * t) ** 2
for c in [8, 16, 26, 35, 43, 50, 56]:
    put(whoosh(), c - .45, .9)
    put(kick(), c, .5)

# ---- speed-ramp swoosh at start and hook pop ----
put(whoosh(1.0, False), 0.0, .8)

# ---- heartbeat during freeze (13-16) ----
def thump(f=55, d=.18):
    n = int(d * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 22)
hb = 13.0
while hb < 16.2:
    put(thump(), hb, 1.0); put(thump(48), hb + .17, .7); hb += 1 / 1.2
# riser from 15 to 16
n = int(1.0 * SR); t = np.arange(n) / SR
put(np.sin(2 * np.pi * np.cumsum(200 + 900 * t ** 2) / SR) * t ** 2 * .5, 15.0, .25)

# ---- neural zaps (scene 3) ----
zr = np.random.default_rng(5)
for zt in np.sort(zr.uniform(17.2, 22.4, 26)):
    n = int(.07 * SR); t = np.arange(n) / SR; f0 = zr.uniform(1500, 3200)
    put(np.sin(2 * np.pi * (f0 * t - 9000 * t * t)) * np.exp(-t * 50), zt, .07)
# block impact at 22.5
n = int(1.4 * SR); t = np.arange(n) / SR
boom = np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-t * 6)) / SR) * np.exp(-t * 3)
put(boom, 22.5, .9); put(rng.standard_normal(int(.4 * SR)) * np.exp(-np.arange(int(.4 * SR)) / SR * 9), 22.5, .25)
# alarm buzz under the red brain
n = int(3.4 * SR); t = np.arange(n) / SR
put(np.sign(np.sin(2 * np.pi * 110 * t)) * (.5 + .5 * np.sin(2 * np.pi * 4 * t)) * env(n, .05, .8), 22.6, .02)

# ---- counter ticks ----
for a, b in [(26.3, 28.5), (35.2, 37.4)]:
    t = a
    while t < b:
        n = int(.012 * SR); put(np.sin(2 * np.pi * 3000 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 400), t, .15); t += .055
# city pings (scene 6)
for i in range(32):
    tt = 43.5 + i * .085
    n = int(.25 * SR); x = np.arange(n) / SR
    put(np.sin(2 * np.pi * (1200 + (i % 5) * 180) * x) * np.exp(-x * 18), tt, .05)
# +10% impact
put(boom, 46.8, .8)

# ---- breath (scene 7) ----
n = int(1.8 * SR); x = rng.standard_normal(n)
put(lowpass(x, .05) * np.sin(np.pi * np.arange(n) / n) ** 2, 50.3, 1.6)

# ---- caption pops ----
pops = [3.3, 5.8, 8.3, 13.15, 17.2, 19.85, 22.55, 24.45, 29, 32.2, 37.6, 40.3, 43.5, 46.75, 50.2, 52.9, 54.7, 57.1]
for p in pops:
    n = int(.08 * SR); x = np.arange(n) / SR
    put(np.sin(2 * np.pi * (600 + 900 * np.exp(-x * 40)) * x) * np.exp(-x * 45), p, .09)

# ---- CTA chime ----
for i, m in enumerate([76, 79, 84]):
    n = int(1.2 * SR); x = np.arange(n) / SR
    put(np.sin(2 * np.pi * note(m) * x) * np.exp(-x * 3), 56.1 + i * .12, .12)
    put(np.sin(2 * np.pi * note(m) * x) * np.exp(-x * 3), 57.7 + i * .1, .08)

# fade-out tail
fo = int(.4 * SR); out[-fo:] *= np.linspace(1, 0, fo)
out /= np.max(np.abs(out)) / .89
stereo = np.stack([out, out], 1)
with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'soundtrack.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((stereo * 32767).astype('<i2').tobytes())
print('ok')
