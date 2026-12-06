"""Пишет партитуру (score.js) и синтезирует music.wav для видео."""
import json, wave, numpy as np

NOTE = {'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def f(name, octv): return 440 * 2 ** ((NOTE[name] + 12 * (octv + 1) - 69) / 12)

CH = {'Am':['A','C','E'], 'F':['F','A','C'], 'C':['C','E','G'], 'G':['G','B','D'],
      'Dm':['D','F','A'], 'E':['E','G#','B']}
BARS = ['Am','F','C','G','Dm','E','Am','F','C','G','C','G','F','C']
BAR = 3.0
score = []
for i, ch in enumerate(BARS):
    t0 = i * BAR
    root = CH[ch][0]
    score.append([t0, f(root, 2), 3.2, .9])               # бас
    if i == 13:                                           # финальный аккорд
        for k, n in enumerate(CH[ch] + [CH[ch][0]]):
            score.append([t0 + k * .08, f(n, 4 if k < 3 else 5), 3.0, .55])
        continue
    if i < 4:   step, octs = .75, [3, 4]
    elif i < 10: step, octs = .5, [3, 4]
    else:       step, octs = .375, [4, 5]
    seq = [(n, o) for o in octs for n in CH[ch]]
    patt = seq + seq[-2:0:-1]
    n = int(BAR / step)
    for k in range(n):
        name, o = patt[k % len(patt)]
        vol = .45 if i < 10 else .5
        score.append([round(t0 + k * step, 3), round(f(name, o), 2), 1.6, vol])

with open('score.js', 'w') as fh:
    fh.write('// сгенерировано make_music.py: [время, частота, длительность, громкость]\n')
    fh.write('const SCORE = ' + json.dumps(score) + ';\n')

SR = 44100
out = np.zeros(int(SR * 42.5))
for t, fr, dur, vol in score:
    n = int(SR * (dur + .4)); tt = np.arange(n) / SR
    env = np.minimum(1, tt / .008) * np.exp(-tt * 3.2 / dur)
    tone = sum(np.sin(2 * np.pi * fr * h * tt) / h ** 1.6 for h in range(1, 6))
    s = int(SR * t); seg = out[s:s + n]
    seg += (tone * env * vol)[:len(seg)]
# мягкая реверберация
rev = np.zeros_like(out)
for d, g in [(.11, .35), (.23, .25), (.37, .18), (.53, .12)]:
    k = int(SR * d); rev[k:] += out[:-k] * g
out = out + rev
fade = np.ones_like(out); fl = int(SR * 1.2); fade[-fl:] = np.linspace(1, 0, fl)
out *= fade
out = out / np.abs(out).max() * .8
with wave.open('music.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print(len(score), 'notes')
