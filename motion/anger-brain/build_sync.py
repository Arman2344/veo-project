"""Aligns subtitles + shots to the Charon narration and writes data.js.

Narration sentence boundaries come from detected pauses in narration.wav;
inside a sentence, cue boundaries are placed by spoken-character share and
snapped to the nearest energy dip (a gap between words).
Usage: python3 build_sync.py narration.wav
"""
import json
import re
import sys

import numpy as np
from scipy.io import wavfile

sr, x = wavfile.read(sys.argv[1] if len(sys.argv) > 1 else 'narration.wav')
x = x.astype(float) / 32768
if x.ndim > 1:
    x = x.mean(1)
hop = int(sr * .01)
n = len(x) // hop
db = 20 * np.log10(np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-6)
dbs = np.convolve(db, np.ones(5) / 5, 'same')
speech = db > -38
END = float(np.nonzero(speech)[0][-1] * .01 + .05)

SPOKEN = {'۲۰۲۴': 'دوهزاروبیستوچهار', '۱۵۴': 'صدوپنجاهوچهار'}


def weight(txt):
    for a, b in SPOKEN.items():
        txt = txt.replace(a, b)
    return len(re.sub(r'[^\w]', '', txt))


# One block per narration sentence: (speech start, speech end, cues).
# A cue may carry a known end time (a clear pause in the voice).
BLOCKS = [
    (0.00, 7.36, [('یک لحظه خَشمِ کنترل‌نشده،', 'می‌تواند چند روز یا حتی چند سال پشیمانی به جا بگذارد!')]),
    (8.03, 12.84, [('تصور کن در یک جمع، کسی بی‌مورد', 'به تو توهین می‌کند یا تحقیرت می‌سازد...')]),
    (13.27, 24.18, [('در کسری از ثانیه، قلبت به شدت می‌کوبد،', 'صورتت داغ می‌شود...'),
                    ('و تمامِ وجودت فریاد می‌زند که', 'همین حالا جوابِ دندان‌شکنی بدهی!')]),
    (24.95, 29.82, [('اما در همان چند ثانیه،', 'در داخلِ مَغزت چه جنگی اتفاق می‌افتد؟')]),
    (30.58, 40.08, [('در عمقِ مَغز، یک آژیرِ خطرِ باستانی', 'به نام «آمیگدالا» فعال می‌شود...'),
                    ('که توهینِ کلامی را دقیقاً', 'مثلِ یک حمله فیزیکی پردازش می‌کند.')]),
    (40.72, 53.12, [('آمیگدالا بلافاصله خون را', 'پر از آدرنالین و کورتیزول می‌سازد...'),
                    ('و پدیده‌ای به نام', '«ربودگیِ هیجانی» رخ می‌دهد...', 48.13),
                    ('یعنی منطقِ تو موقتاً خاموش می‌شود', 'تا فقط حمله کنی!')]),
    (53.98, 67.76, [('اما داستان اینجا', 'تمام نمی‌شود...', 56.10),
                    ('درست پشتِ پیشانیِ تو، مرکزِ فرماندهی و منطق،', 'یعنی «قشرِ پیش‌پیشانی» قرار دارد...'),
                    ('که وظیفه‌اش سنجیدنِ عواقبِ رفتار', 'و مهارِ این طوفان است.')]),
    (69.70, 81.13, [('نکته جالب اینجاست که در سالِ ۲۰۲۴،', 'بررسیِ بزرگِ ۱۵۴ پژوهشِ علمی'),
                    ('روی بیش از ده هزار نفر،', 'یک رازِ مهم را فاش کرد:')]),
    (81.79, 96.34, [('«تخلیه خَشم با داد زدن یا کوبیدن،', 'آتشِ عصبانیت را بیشتر می‌کند؛', 87.76),
                    ('اما فعالیت‌های آرام‌کننده', 'که ضربانِ قلب را پایین می‌آورند،'),
                    ('خَشم و پرخاشگری را', 'واقعاً خنثی می‌سازند.»')]),
    (96.84, 108.11, [('پس دفعه بعد که کسی', 'تو را عصبانی ساخت،', 101.92),
                     ('فقط شش ثانیه مکث کن', 'و یک نفسِ عمیق و آرام بکش'),
                     ('تا خون دوباره', 'به بخشِ منطقیِ مَغزت برسد.')]),
    (109.28, 120.37, [('بعد از خودت بپرس:', 'آیا برداشتِ من از این حرف کاملاً درست است؟', 113.84),
                      ('یا طرفِ مقابل فقط', 'درگیرِ ضعفِ درونیِ خودش است؟', 117.89),
                      ('و موقعیت را', 'از بالا ببین!')]),
    (121.20, 131.40, [('به یاد داشته باش: قدرتِ واقعی این نیست', 'که هرگز عصبانی نشوی...', 125.85),
                      ('قدرتِ واقعی این است که اجازه ندهی', 'خَشم به جای تو تصمیم بگیرد!')]),
    (132.38, END, [('تو معمولاً موقعِ عصبانیت سکوت می‌کنی', 'یا فوراً واکنش نشان می‌دهی؟', 136.38),
                   ('در کامنت بگو و این راز را', 'با دوستانت شریک بساز، تشکر!')]),
]


def snap(tt, win=.45):
    i0, i1 = max(0, int((tt - win) * 100)), min(n - 1, int((tt + win) * 100))
    return (i0 + int(np.argmin(dbs[i0:i1]))) * .01


def resume(tt):
    i = int(tt * 100) + 5
    while i < n - 1 and not speech[i]:
        i += 1
    return i * .01


TOTAL = round(END + 1.6, 2)
cues = []
for bs, be, cl in BLOCKS:
    # fixed anchors split the block into runs; inside a run use character share
    anchors = [bs] + [c[2] if len(c) > 2 else None for c in cl[:-1]] + [be]
    starts = [bs]
    i = 0
    while i < len(cl):
        j = i
        while anchors[j + 1] is None:
            j += 1
        a, b = starts[-1], anchors[j + 1]
        ws = [weight(c[0] + c[1]) for c in cl[i:j + 1]]
        acc = 0
        for k in range(i, j):
            acc += ws[k - i]
            starts.append(snap(a + (b - a) * acc / sum(ws)))
        if j + 1 < len(cl):
            starts.append(resume(b))  # speech resumes after the pause
        i = j + 1
    for k, c in enumerate(cl):
        cues.append([round(starts[k], 2), c[0], c[1]])

out = []
for k, (st, l1, l2) in enumerate(cues):
    en = cues[k + 1][0] if k + 1 < len(cues) else TOTAL
    out.append([max(0, round(st - .05, 2)), round(en - .05, 2) if k + 1 < len(cues) else TOTAL, l1, l2])

# shots follow narration sentences (pause midpoints)
B = lambda k: round((BLOCKS[k][1] + BLOCKS[k + 1][0]) / 2, 2)
cuts = [0, B(1), B(2), B(4), B(5), B(6), B(7), B(8), B(9), B(10), B(11), TOTAL]
shots = [[cuts[i], cuts[i + 1]] for i in range(11)]
L = lambda i: round(shots[i][1] - shots[i][0], 2)
pause6 = round(101.92 + .45 - shots[7][0], 2)  # "شش ثانیه مکث" starts here
warps = {
    0: [[0, 0], [4, 1], [L(0), 6]],
    2: [[0, 0], [round(30.58 - shots[2][0], 2), .6], [round(33.6 - shots[2][0], 2), 1.25], [L(2), 6]],
    3: [[0, 0], [9.5, 3.4], [L(3), 7]],
    4: [[0, 0], [3.5, .4], [7.5, 1.5], [13, 6.5], [L(4), 8]],
    7: [[0, 0], [pause6, .8], [L(7), .8 + L(7) - pause6]],
}
labels = [
    [0, 'تو', 300, 610, '#00F0FF'], [0, 'توهین', 790, 610, '#FF2A2A'],
    [1, 'فشار عصبی', 540, 330, '#FF2A2A'], [2, 'آمیگدالا - آژیر خطر', 540, 330, '#FF2A2A'],
    [3, 'ربودگی هیجانی', 540, 330, '#FF2A2A'], [4, 'قشر پیش‌پیشانی - منطق', 540, 330, '#00F0FF'],
    [5, '۲۰۲۴ | ۱۵۴ پژوهش | +۱۰,۰۰۰ نفر', 540, 330, '#FFC857'],
    [6, 'داد زدن = تشدید', 270, 330, '#FF2A2A'], [6, 'آرام‌سازی = مهار', 810, 330, '#00F0FF'],
    [7, 'مکث ۶ ثانیه‌ای', 540, 330, '#00F0FF'], [8, 'تغییر زاویه دید', 540, 330, '#00F0FF'],
    [9, 'فرمانروایی بر ذهن', 540, 330, '#FFC857'],
]
J = lambda v: json.dumps(v, ensure_ascii=False)
js = f"""// GENERATED by build_sync.py from the narration: timings follow the voice.
var TOTAL = {TOTAL};
var SHOTS = {J(shots)};
var ORIG = [6, 6, 6, 7, 8, 7, 9, 8, 9, 8, 6]; // animation length each shot was designed for
var WARPS = {J({str(k): v for k, v in warps.items()})};
var SIX_SEC_START = {round(shots[7][0] + pause6, 2)}; // absolute time the 6s timer starts
var TITLE = 'عصب‌شناسی خشم و راز کنترل مغز در ۶ ثانیه';
// [start, end, line1 (white), line2 (gold)]
var CUES = [
{',\n'.join('  ' + J(c) for c in out)}
];
// [shotIndex, text, x, y, color]
var LABELS = {J(labels)};
if (typeof module !== 'undefined') module.exports = {{ TOTAL, SHOTS, ORIG, WARPS, SIX_SEC_START, TITLE, CUES, LABELS }};
"""
open('data.js', 'w').write(js)
json.dump({'TOTAL': TOTAL, 'SHOTS': shots, 'SIX_SEC_START': round(shots[7][0] + pause6, 2)}, open('timing.json', 'w'))
for c in out:
    print(f'{c[0]:7.2f}-{c[1]:7.2f}  {c[2]} | {c[3]}')
print('shots', shots, 'TOTAL', TOTAL)
