"""Builds timeline.json: maps scene time (original 58s animation) to video time so every
narration line (Gemini TTS, voice Charon) lands on its scene, plus subtitle cards in video time."""
import json
import numpy as np

# name, scene-time anchor, clip duration (s)  — durations measured from the generated clips
L = [('L1', .5, 2.37), ('L2', 3.0, 1.64), ('L3', 4.6, 1.66), ('L4', 8.2, 3.96), ('L5', 12.6, 5.24),
     ('L6', 15.3, 3.25), ('L7', 17.8, 2.90), ('L8', 23.3, 1.98), ('L9', 25.3, 1.98), ('L10', 27.6, 5.71),
     ('L11', 33.6, 2.92), ('L12', 35.2, 8.64), ('L13', 40.2, 5.60), ('L14', 45.2, 8.85), ('L15', 50.6, 4.45)]
GAP = .4
S, V = [0.], [0.]
v_prev = s_prev = d_prev = None
for n, s, d in L:
    v = s if v_prev is None else max(v_prev + d_prev + GAP, v_prev + (s - s_prev))
    S.append(s); V.append(round(v, 3)); v_prev, s_prev, d_prev = v, s, d
v_end = max(v_prev + d_prev + 2.6, v_prev + (58 - s_prev))
S.append(58.); V.append(round(v_end, 3))
start = {n: V[i + 1] for i, (n, s, d) in enumerate(L)}
dur = {n: d for n, s, d in L}

# subtitle cards: (line, rel start, rel end, [[segments line1], [segments line2]])
w, c, p, y = 'w', 'c', 'p', 'y'
cards = [
 ('L1', 0, None, [[['پیام را فرستادی. ', w], ['خوانده شد.', c]]]),
 ('L2', 0, None, [[['و بعد... ', w], ['سکوت.', p]]]),
 ('L3', 0, None, [[['تو الان داری به ', w], ['چی', y], [' فکر می‌کنی؟', w]]]),
 ('L4', 0, None, [[['ناراحت شد؟ قهر کرد؟', p]], [['دیگر دوستم ندارد؟', p]]]),
 ('L5', 0, 2.7, [[['مغزت در ده ثانیه،', w]], [['ده داستان', p], [' می‌سازد،', w]]]),
 ('L5', 2.7, None, [[['و ', w], ['بدترینش', p], [' را', w]], [['باور می‌کند.', w]]]),
 ('L6', 0, None, [[['مغزت از ', w], ['سکوت', p], [' متنفر است.', w]]]),
 ('L7', 0, None, [[['وقتی جواب نیست،', w]], [['خودش ', w], ['جواب می‌سازد.', p]]]),
 ('L8', 0, None, [[['به این می‌گویند ', w], ['«خواندن ذهن»', c]]]),
 ('L9', 0, None, [[['یک ', w], ['خطای فکری', p], [' است، ', w], ['نه واقعیت.', c]]]),
 ('L10', 0, 2.75, [[['خیلی وقت‌ها، طرف مقابل', w]], [['فقط ', w], ['مشغول', c], [' است،', w]]]),
 ('L10', 2.75, None, [[['خسته', c], [' است،', w]], [['یا پیام را ', w], ['فراموش', c], [' کرده.', w]]]),
 ('L11', 0, None, [[['پس دفعه بعد، ', w], ['این سه کار', y], [' را بکن.', w]]]),
 ('L12', 0, 5.1, [[['یک: ', y], ['مکث کن', y], [' و از خودت بپرس،', w]], [['چه شواهدی دارم؟', w]]]),
 ('L12', 5.1, None, [[['فقط یک سین خوردن،', w]], [['دلیل قهر نیست.', w]]]),
 ('L13', 0, None, [[['دو: یک پیام ', w], ['کوتاه و آرام', y], [' بفرست،', w]], [['نه ده پیام پشت سر هم.', w]]]),
 ('L14', 0, 4.9, [[['سه: اگر جواب نداد،', w]], [['به کار خودت برگرد.', y]]]),
 ('L14', 4.9, None, [[['ارزش تو به سرعت جواب', w]], [['یک نفر نیست.', w]]]),
 ('L15', 0, None, [[['تو وقتی جواب نمی‌گیری،', w]], [['بیشتر ', w], ['چه فکری', y], [' می‌کنی؟', w]]]),
]
subs = []
for n, a, b, lines in cards:
    st = start[n] + a
    en = start[n] + (b if b is not None else dur[n] + .3)
    subs.append([round(st, 3), round(en, 3), lines])
json.dump({'S': S, 'V': V, 'end': round(v_end, 3), 'voice': [[n, start[n]] for n, _, _ in L], 'subs': subs},
          open('timeline.json', 'w'), ensure_ascii=False, indent=1)
print('video length', round(v_end, 2))
for n, s, d in L: print(n, s, '->', start[n], 'ends', round(start[n] + d, 2))
