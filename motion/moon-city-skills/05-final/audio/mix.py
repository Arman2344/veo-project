"""Score + foley for the Moon City reel (44.7 s), on the reel's timeline.

Built with the Lemo-Opuscar audio toolkit (core/audio: sampler + sfx), VCSL samples (CC0).
Run from the Lemo-Opuscar library root:  .venv/bin/python <this file> <out.wav>
One grid for the whole reel: 96 BPM (0.625 s a beat), D major. A different lead per part, the same key and tempo:
  opener  bowed vibraphone pad, glockenspiel blips on the sight line, hand chimes on ring locks, harp on the title
  collage marimba: one note per paper piece that lands, on the grid
  clawd   vibraphone melody; a harp glissando up with the jump; near-silence at the top; marimba on landing
  onetake soft clicks for the keys and taps, a whoosh up, a low thump + chimes when the dot lands
  endcard harp arpeggio and pad; one hand chime per skill name
"""
import sys, json
sys.path.insert(0, '.')
import numpy as np, soundfile as sf
from core.audio import sampler as S
from core.audio.sfx import SR, add, limit, whoosh, click, clack, thump, pop

DUR = 44.7
B = 60 / 96
S.seed(7)
OFF = {'opener': 0.0, 'collage': 10.7, 'clawd': 17.2, 'onetake': 27.2, 'endcard': 35.7}
ev = []          # sampler events: (t, inst, pitch, dur, vel, pan[, gain])
fx = []          # (t, mono buffer, gain, pan)

# ---------------- harmony: one chord per bar (4 beats) ----------------
PROG = [['D4', 'F#4', 'A4', 'C#5'], ['B3', 'D4', 'F#4', 'A4'], ['G3', 'B3', 'D4', 'F#4'], ['A3', 'D4', 'E4', 'A4']]
BASS = ['D2', 'B1', 'G1', 'A1']
bar = 4 * B
def chord_at(t): return int(t // bar) % 4

# pad (bowed vibraphone) under the opener, the clawd float and the end card; a dip before each turn
def pad(t0, t1, vel=.32, gain=.8):
    t = t0 - (t0 % bar)
    while t < t1:
        c = chord_at(t); a = max(t, t0); d = min(t + bar, t1) - a
        if d > .3:
            for i, p in enumerate(PROG[c]):
                if p < 'A3' and p[-1] == '3': p = p[:-1] + '4'
                ev.append((a, 'vibraphone_bowed', p, d + .2, vel, -.4 + .27 * i, gain))
        t += bar
def bass(t0, t1, vel=.5, every=2):
    t = t0 - (t0 % bar)
    while t < t1:
        if t >= t0: ev.append((t, 'harp', BASS[chord_at(t)], bar, vel, 0, .9))
        if every == 2 and t + 2 * B < t1 and t + 2 * B >= t0: ev.append((t + 2 * B, 'harp', BASS[chord_at(t)].replace('1', '2').replace('2', '2'), bar / 2, vel * .7, 0, .8))
        t += bar

# ---------------- opener (0–11.2) ----------------
o = OFF['opener']
pad(o + 0.25, o + 7.7, vel=.26)
pad(o + 8.1, o + 11.2, vel=.3)                     # a short dip 7.7–8.1 under the dive through the ring
for i, p in enumerate(['A5', 'B5', 'D6', 'E6', 'F#6', 'A6']):     # sight line: rising blips 2.75–3.25
    ev.append((o + 2.75 + i * 0.1, 'glockenspiel', p, .4, .38 + .04 * i, .3, .7))
for t in (3.35, 6.25):                             # ring locks: a chime and a triangle
    ev.append((o + t, 'hand_chimes', 'A5', 1.4, .55, .2)); ev.append((o + t + .02, 'triangle', 'open', None, .3, .3, .5))
fx += [(o + 4.3, whoosh(.55, .8), .5, -.2), (o + 7.9, whoosh(.7, 1.0), .6, .2)]
for i, p in enumerate(['D4', 'F#4', 'A4', 'D5', 'F#5', 'A5']):    # title lands: harp arpeggio
    ev.append((o + 8.8 + i * .07, 'harp', p, 2.0, .62, -.3 + .12 * i))
ev.append((o + 8.8, 'glockenspiel', 'D6', 1.5, .45, .2, .7))
fx.append((o + 10.0, thump(.6, 90), .35, .15))   # Lumi touches down
ev.append((o + 10.0, 'marimba', 'A3', .6, .45, .15, .8))

# ---------------- collage (10.7–17.7): paper snaps + one marimba note per piece ----------------
c = OFF['collage']
bass(c + 0.4, c + 7.0, vel=.42)
pieces = [(0.4, 'D4'), (1.25, 'F#4'), (1.75, 'A4'), (2.5, 'B4'), (3.0, 'D5'), (3.5, 'E5'), (4.1, 'F#5')]
for j, (t, p) in enumerate(pieces):
    ev.append((c + t + .04, 'marimba', p, .6, .6, (j % 7 - 3) / 6, .9)); fx.append((c + t, clack(1.0 + .1 * (j % 3), .7), .45, 0))
for i in range(6):                                   # stars pin: glockenspiel, pentatonic
    ev.append((c + 4.6 + i * .16, 'glockenspiel', ['A5', 'B5', 'D6', 'E6', 'F#6', 'A6'][i], .5, .4, -.5 + .2 * i, .6))
fx.append((c + 4.0, whoosh(.3, .5), .3, -.3))       # Earth flips in

# ---------------- clawd (17.2–27.2) ----------------
k = OFF['clawd']
bass(k + 0.3, k + 2.7, vel=.36)
mel = [(0.8, 'F#4'), (1.4, 'E4'), (1.9, 'D4'), (2.15, 'E4')]          # nervous little steps
for t, p in mel: ev.append((k + t, 'vibraphone', p, .5, .5, -.1))
for i in range(9):                                   # the jump: harp glissando up
    ev.append((k + 2.75 + i * .045, 'harp', ['D4', 'E4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5'][i], 1.2, .5, -.3 + .07 * i))
fx.append((k + 2.75, whoosh(.9, .9), .55, 0))
for t in np.arange(3.45, 4.4, .16): ev.append((k + t, 'marimba', 'A5' if int(t * 10) % 2 else 'G5', .2, .35, .3, .6))   # flailing
pad(k + 4.5, k + 7.5, vel=.22, gain=.7)              # near-silence at the top: only the pad, then the payoff
for i, p in enumerate(['D6', 'F#6', 'A6', 'D7']): ev.append((k + 4.95 + i * .09, 'glockenspiel', p, 1.6, .5, .2, .7))   # starstruck
for i, p in enumerate(['A4', 'F#4', 'D5']): ev.append((k + 6.2 + i * .45, 'vibraphone', p, .8, .5, .2))                # the wave
fx.append((k + 7.55, thump(.9, 70), .6, 0)); ev.append((k + 7.55, 'marimba', 'D3', .8, .7, 0)); ev.append((k + 7.56, 'marimba', 'A3', .8, .55, 0))
for i, p in enumerate(['D5', 'F#5', 'A5', 'D6']): ev.append((k + 8.4 + i * .12, 'vibraphone', p, .7, .55, -.2 + .13 * i))  # proud
bass(k + 7.5, k + 9.3, vel=.4)

# ---------------- onetake (27.2–36.2) ----------------
n = OFF['onetake']
pad(n + 0.6, n + 5.2, vel=.2, gain=.6)
fx.append((n + 0.55, whoosh(.5, .5), .35, 0))
ev.append((n + 1.15, 'marimba', 'D4', .5, .5, -.2, .8)); ev.append((n + 1.27, 'marimba', 'A4', .5, .5, .2, .8))   # headline lands
fx.append((n + 2.05, click(1.2, .8), .5, .1)); ev.append((n + 2.06, 'hand_chimes', 'F#5', .8, .35, .1, .6))       # tap
for i in range(17): fx.append((n + 2.9 + 1.4 * i / 17, click(1.6 + .2 * (i % 3), .45), .22, .05 * (i % 5 - 2)))    # keys
fx.append((n + 4.85, click(1.0, .9), .55, -.2))                                                                     # send
fx.append((n + 4.95, pop(.6), .3, 0))
fx.append((n + 5.3, whoosh(1.0, 1.1), .7, 0))
fx.append((n + 6.35, thump(1.0, 55), .7, 0))
for i, p in enumerate(['D5', 'A5', 'D6']): ev.append((n + 6.36 + i * .08, 'hand_chimes', p, 2.0, .55, -.2 + .2 * i))
ev.append((n + 6.6, 'glockenspiel', 'F#6', 1.2, .45, .2, .7)); ev.append((n + 6.78, 'glockenspiel', 'A6', 1.2, .4, .3, .6))
pad(n + 6.4, n + 9.0, vel=.24, gain=.7)

# ---------------- end card (35.7–44.7) ----------------
e = OFF['endcard']
fx.append((e + 0.0, whoosh(.45, .6), .4, .2))
ev.append((e + 0.3, 'glockenspiel', 'A6', 1.0, .45, 0, .7))
for i, p in enumerate(['D3', 'A3', 'D4', 'F#4', 'A4', 'D5', 'F#5', 'A5']):  # the title: a full harp arpeggio
    ev.append((e + 1.25 + i * .06, 'harp', p, 3.0, .6, -.35 + .1 * i))
ev.append((e + 1.25, 'harp', 'D2', 4.0, .55, 0))
for i, p in enumerate(['D5', 'E5', 'F#5', 'A5', 'B5']):                     # one chime per skill name
    ev.append((e + 2.4 + i * .2, 'hand_chimes', p, 1.6, .45, -.4 + .2 * i))
for i, p in enumerate(['D4', 'F#4', 'A4', 'C#5']): ev.append((e + 1.25, 'vibraphone_bowed', p, 7.0, .3, -.4 + .27 * i, .8))
ev.append((e + 4.6, 'harp', 'D2', 4.0, .45, 0)); ev.append((e + 4.6, 'vibraphone', 'A5', 2.0, .35, .3))

# ---------------- render ----------------
music = S.render(ev, dur=DUR + 2, master=False)
for t, x, g, p in fx: add(music, x, t, g, p)
music = S.room(music, size=.55, mix=.22)
music = music[:int(DUR * SR)]
fade = int(1.2 * SR); music[-fade:] *= np.linspace(1, 0, fade)[:, None]
music = limit(music, ceil=.85)
sf.write(sys.argv[1] if len(sys.argv) > 1 else 'mix.wav', music.astype(np.float32), SR)
print('wrote', len(music) / SR, 's')
print(S.credits(sorted({x[1] for x in ev})))
