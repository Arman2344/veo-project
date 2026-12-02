"""Builds narration timeline + full soundtrack for the frequency reel.

Inputs : script.json, vo/<id>.mp3 (Persian TTS clips, one per caption card)
Outputs: timeline.json (caption + scene timing used by scene.html), soundtrack.wav
"""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'vo')
SR = 44100
LEAD = 0.9          # silence before first line
TAIL = 1.2          # after last gap
rng = np.random.default_rng(7)


def load_clip(path):
    """Decode, trim silence both ends, add light polish; return float32 mono."""
    af = ('silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,'
          'areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse,'
          'highpass=f=75,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.2:g=1.5,'
          'acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', af, '-ac', '1', '-ar', str(SR),
                          '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


script = json.load(open(os.path.join(HERE, 'script.json')))
clips, t = {}, LEAD
for c in script:
    a = load_clip(os.path.join(VO, c['id'] + '.mp3'))
    clips[c['id']] = a
    c['start'] = round(t, 3)
    c['end'] = round(t + len(a) / SR, 3)
    t = c['end'] + c['gap'] * 0.9
TOTAL = round(t + TAIL, 3)

# scenes: contiguous runs of the same scene name
scenes = []
for c in script:
    if not scenes or scenes[-1]['name'] != c['scene']:
        scenes.append({'name': c['scene'], 'start': max(0.0, c['start'] - 0.45), 'chunks': []})
    scenes[-1]['chunks'].append(c['id'])
for i, s in enumerate(scenes):
    s['end'] = scenes[i + 1]['start'] if i + 1 < len(scenes) else TOTAL
    s['start'] = round(s['start'], 3); s['end'] = round(s['end'], 3)
scenes[0]['start'] = 0.0

json.dump({'total': TOTAL, 'chunks': script, 'scenes': scenes},
          open(os.path.join(HERE, 'timeline.json'), 'w'), ensure_ascii=False, indent=1)

N = int(TOTAL * SR) + SR
tt = np.arange(N) / SR

# ---------------- narration track ----------------
voice = np.zeros(N, np.float32)
for c in script:
    a = clips[c['id']]; i = int(c['start'] * SR)
    voice[i:i + len(a)] += a
# tiny room: two short taps, low level
room = voice.copy()
for d, g in ((0.023, 0.10), (0.041, 0.07), (0.067, 0.04)):
    k = int(d * SR); room[k:] += g * voice[:-k]
voice = room
voice /= (np.abs(voice).max() + 1e-9)

# ---------------- music ----------------
def env_adsr(n, a, r):
    e = np.ones(n, np.float32)
    na, nr = min(int(a * SR), n // 2), min(int(r * SR), n // 2)
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lowpass(x, fc):
    # 2nd-order-ish magnitude response applied in the frequency domain
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X /= (1 + (f / fc) ** 4) ** 0.5
    return np.fft.irfft(X, len(x)).astype(np.float32)


def note(f):
    return 440.0 * 2 ** ((f - 69) / 12)

# chord timeline by scene mood: tense (minor, darker) for plead/wall/scale-fear, open major elsewhere
MOOD = {'hook': 'open', 'plead': 'tense', 'wall': 'tense', 'tune': 'rise', 'spark': 'rise', 'hawkins': 'mystic',
        'scale': 'mystic', 'align': 'open', 'step1': 'warm', 'step2': 'warm', 'step3': 'warm', 'step4': 'warm',
        'step5': 'open', 'days': 'rise', 'why': 'mystic', 'clear': 'open', 'dawn': 'warm', 'phone': 'mystic',
        'eye': 'open'}
CHORDS = {  # midi notes
    'open':   [[50, 57, 62, 66, 69], [47, 54, 59, 62, 66], [43, 50, 55, 59, 62, 66], [45, 52, 57, 61, 64]],
    'warm':   [[43, 50, 55, 59, 62], [50, 57, 62, 66, 69], [47, 54, 59, 62, 66], [45, 52, 57, 62, 64]],
    'rise':   [[45, 52, 57, 61, 64], [47, 54, 59, 62, 66], [50, 57, 62, 66, 71], [52, 59, 64, 68, 71]],
    'mystic': [[50, 57, 62, 65, 69], [46, 53, 58, 62, 65], [48, 55, 60, 64, 67], [45, 52, 57, 60, 64]],
    'tense':  [[50, 57, 62, 65, 68], [49, 56, 61, 64, 68], [50, 57, 62, 65, 68], [46, 53, 58, 61, 65]],
}
pad = np.zeros(N, np.float32)
CH = 4.0  # seconds per chord
for s in scenes:
    seq = CHORDS[MOOD[s['name']]]
    t0 = s['start']
    k = 0
    while t0 < s['end'] - 0.3:
        t1 = min(s['end'], t0 + CH)
        n0, n1 = int(t0 * SR), int((t1 + 1.2) * SR)
        n1 = min(n1, N); n = n1 - n0
        seg_t = np.arange(n) / SR
        acc = np.zeros(n, np.float32)
        for m in seq[k % len(seq)]:
            f = note(m)
            for det in (-0.12, 0.0, 0.13):
                ff = f * 2 ** (det / 12)
                ph = rng.uniform(0, 6.28)
                acc += (np.sin(2 * np.pi * ff * seg_t + ph) + 0.28 * np.sin(4 * np.pi * ff * seg_t + ph)
                        + 0.1 * np.sin(6 * np.pi * ff * seg_t)).astype(np.float32)
        pad[n0:n1] += acc * env_adsr(n, 1.4, 1.6) / 12
        t0 = t1; k += 1
pad = lowpass(pad, 1500)

# sub drone + slow breathing
sub = (0.22 * np.sin(2 * np.pi * note(38) * tt) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * tt))).astype(np.float32)

# shimmering bells: sparse pentatonic arpeggio, denser in uplifting scenes
bells = np.zeros(N, np.float32)
PENTA = [74, 76, 78, 81, 83, 86, 88, 90, 93]
for s in scenes:
    mood = MOOD[s['name']]
    if mood == 'tense':
        continue
    step = {'open': 0.9, 'warm': 1.1, 'rise': 0.55, 'mystic': 1.4}[mood]
    tb = s['start'] + 0.3
    while tb < s['end'] - 0.3:
        m = PENTA[rng.integers(0, len(PENTA))]
        f = note(m); n = int(2.6 * SR); i = int(tb * SR)
        if i + n >= N: break
        st = np.arange(n) / SR
        b = (np.sin(2 * np.pi * f * st) + 0.25 * np.sin(2 * np.pi * f * 2.76 * st) * np.exp(-st * 6)) * np.exp(-st * 2.2)
        bells[i:i + n] += 0.05 * b.astype(np.float32) * rng.uniform(0.5, 1.0)
        tb += step * rng.uniform(0.7, 1.4)
# echo on bells
for d, g in ((0.33, 0.45), (0.66, 0.25), (0.99, 0.12)):
    k = int(d * SR); bells[k:] += g * bells[:-k]

# tension noise bed for tense scenes
noise = lowpass(rng.standard_normal(N).astype(np.float32), 500) * 0.25
tense_env = np.zeros(N, np.float32)
for s in scenes:
    if MOOD[s['name']] == 'tense':
        tense_env[int(s['start'] * SR):int(s['end'] * SR)] = 1
tense_env = np.convolve(tense_env, np.ones(int(0.8 * SR)) / int(0.8 * SR), 'same').astype(np.float32)
noise *= tense_env * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * tt)).astype(np.float32)

# ---------------- sfx ----------------
sfx = np.zeros(N, np.float32)
byid = {c['id']: c for c in script}


def add(i0, sig, g):
    i0 = int(i0 * SR); n = min(len(sig), N - i0)
    if n > 0: sfx[i0:i0 + n] += g * sig[:n]


def boom():
    n = int(2.2 * SR); st = np.arange(n) / SR
    f = 70 * np.exp(-st * 1.3) + 34
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-st * 1.9)).astype(np.float32)


def riser(d):
    n = int(d * SR); st = np.arange(n) / SR
    w = lowpass(rng.standard_normal(n).astype(np.float32), 2500)
    return (w * (st / d) ** 2 * 1.5).astype(np.float32)


def shimmer():
    n = int(2.5 * SR); st = np.arange(n) / SR; out = np.zeros(n, np.float32)
    for j, m in enumerate([81, 85, 88, 93, 97]):
        k = int(j * 0.07 * SR)
        out[k:] += (np.sin(2 * np.pi * note(m) * st[:n - k]) * np.exp(-st[:n - k] * 2.5)).astype(np.float32)
    return out / 3


def click():
    n = int(0.25 * SR); st = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1800 * st) * np.exp(-st * 40) + 0.6 * np.sin(2 * np.pi * 120 * st) * np.exp(-st * 18)).astype(np.float32)


for cid in ('c14', 'c18', 'c22', 'c25', 'c29'):
    add(byid[cid]['start'] - 0.9, riser(0.9), 0.35)
    add(byid[cid]['start'] - 0.02, boom(), 0.9)
add(byid['c07']['start'] - 0.2, riser(2.4), 0.4)
add(byid['c07']['end'] + 0.2, boom(), 0.7)
for cid in ('c13', 'c17', 'c28', 'c39', 'c44', 'c50'):
    add(byid[cid]['start'] + 0.6, shimmer(), 0.5)
add(byid['c19']['start'] + 0.9, click(), 0.8)
add(byid['c21']['start'] + 1.4, click(), 0.6)
add(byid['c31']['start'] - 0.3, riser(1.0), 0.45)
add(byid['c31']['start'] + 0.7, shimmer(), 0.6)
add(byid['c51']['end'] - 0.5, boom(), 0.6)

# ---------------- mix ----------------
music = pad * 0.9 + sub + bells + noise
# duck music under voice
venv = np.abs(voice)
win = int(0.25 * SR)
venv = np.convolve(venv, np.ones(win) / win, 'same')
duck = 1 - 0.45 * np.clip(venv / (venv.max() * 0.15 + 1e-9), 0, 1)
music *= duck.astype(np.float32)
fade = np.ones(N, np.float32)
fade[:int(1.5 * SR)] = np.linspace(0, 1, int(1.5 * SR))
fe = int(TOTAL * SR)
fade[fe - int(2.5 * SR):fe] = np.linspace(1, 0, int(2.5 * SR)); fade[fe:] = 0
mix_l = (voice * 0.95 + music * 0.30 + sfx * 0.32) * fade
# light stereo: bells/pad slightly offset
mix_r = (voice * 0.95 + np.roll(music, int(0.011 * SR)) * 0.30 + sfx * 0.32) * fade
st = np.stack([mix_l, mix_r], 1)[:fe]
st /= np.abs(st).max() * 1.05
raw = os.path.join(HERE, 'soundtrack_raw.f32')
st.astype(np.float32).tofile(raw)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw,
                '-af', 'loudnorm=I=-15:TP=-1.5:LRA=9', '-ar', str(SR), os.path.join(HERE, 'soundtrack.wav')], check=True)
os.remove(raw)
print('total', TOTAL, 'scenes', len(scenes))
for s in scenes: print(f"{s['name']:8s} {s['start']:7.2f} {s['end']:7.2f}")
