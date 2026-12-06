"""Саундтрек «Искорки». Читает events.json (из сцены) → music.wav, 48 кГц стерео.
Челеста и фортепиано, струнные, хор; ветер, хруст снега на каждом прыжке, звон при передаче света, вспышка."""
import json, wave, numpy as np

SR, DUR = 48000, 50.0
N = int(SR * DUR)
rng = np.random.default_rng(11)
MU = np.zeros((2, N)); FX = np.zeros((2, N))
NOTE = {'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'Bb':10,'B':11}
def hz(n): return 440 * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)

def add(buf, t, sig, pan=0.0, gain=1.0):
    s = int(t * SR)
    if s >= N: return
    e = min(N, s + len(sig)); sig = sig[:e - s] * gain
    buf[0, s:e] += sig * np.sqrt((1 - pan) / 2); buf[1, s:e] += sig * np.sqrt((1 + pan) / 2)

def piano(f, dur=2.5, vel=.5):
    n = int(SR * (dur + .4)); t = np.arange(n) / SR; sig = np.zeros(n)
    for k in range(1, 9):
        fk = k * f * np.sqrt(1 + .00035 * k * k)
        if fk > 15000: break
        sig += (np.sin(2*np.pi*fk*t) + .5*np.sin(2*np.pi*fk*1.0006*t)) / k**1.3 * np.exp(-t * (1 + k*.55) * 2.2 / dur)
    return (sig * np.minimum(1, t/.004) * np.clip((dur + .4 - t)/.4, 0, 1) + rng.standard_normal(n)*np.exp(-t*200)*.05) * vel

def celesta(f, dur=2.2, vel=.4):
    n = int(SR * dur); t = np.arange(n) / SR
    sig = np.sin(2*np.pi*f*t) * np.exp(-t*2.2) + .35*np.sin(2*np.pi*f*4*t) * np.exp(-t*9) + .15*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*4)
    return sig * np.minimum(1, t/.002) * vel

def pad(freqs, dur, vol, attack=1.5, release=2.0, bright=6, vib=4.8):
    n = int(SR * dur); t = np.arange(n) / SR; sig = np.zeros(n)
    for f in freqs:
        for det in (-.005, 0, .005):
            ph = rng.random() * 6
            for k in range(1, bright + 1):
                sig += np.sin(2*np.pi*f*(1+det)*k*t + ph*k) / k**2.1
    env = np.minimum(1, t/attack) * np.clip((dur - t)/release, 0, 1)
    return sig * env * (1 + .06*np.sin(2*np.pi*vib*t)) * vol / len(freqs)

def choir(freqs, dur, vol):   # «аа»: форманты через гармоники с весами
    n = int(SR * dur); t = np.arange(n) / SR; sig = np.zeros(n)
    for f in freqs:
        for det in (-.006, .0, .006):
            for k in range(1, 14):
                fk = f * k * (1 + det); w = np.exp(-((fk - 750) / 300) ** 2) + .6*np.exp(-((fk - 1150) / 250) ** 2) + .3/k
                sig += np.sin(2*np.pi*fk*t + rng.random()*6 + .002*np.sin(2*np.pi*5*t)*k) * w
    env = np.minimum(1, t/1.8) * np.clip((dur - t)/2.5, 0, 1)
    return sig * env * vol / len(freqs) / 3

def band(sig, lo, hi):
    S = np.fft.rfft(sig); f = np.fft.rfftfreq(len(sig), 1/SR); S[(f < lo) | (f > hi)] = 0; return np.fft.irfft(S, len(sig))
def envc(points): return np.interp(np.arange(N)/SR, *zip(*points))

CH = {'Dm':['D','F','A'], 'Bb':['Bb','D','F'], 'F':['F','A','C'], 'C':['C','E','G'], 'Gm':['G','Bb','D'], 'A':['A','C#','E'],
      'D':['D','F#','A'], 'Bm':['B','D','F#'], 'G':['G','B','D'], 'Em':['E','G','B']}

# ---------- 1. Одиночество и доброта (0–19): ре минор, челеста ----------
for i, ch in enumerate(['Dm', 'Bb', 'F', 'C', 'Dm', 'Bb', 'Gm', 'A']):
    t0 = 1.0 + i * 2.25
    root = CH[ch][0]
    add(MU, t0, piano(hz(root + '2'), 2.6, .3), -.2)
    add(MU, t0, pad([hz(f'{n}{3 if j == 0 else 4}') for j, n in enumerate(CH[ch])], 2.9, .045 + i * .004, attack=.8, release=1.2), 0)
    seq = [f'{n}4' for n in CH[ch]] + [f'{CH[ch][0]}5']
    for k in range(4):
        add(MU, t0 + k * .5625, celesta(hz(seq[[0, 2, 1, 3][k]]), 1.8, .16 + .03 * (k == 0)), .3)
mel1 = [(1.0,'A5'),(2.1,'F5'),(3.25,'D6'),(4.4,'C6'),(5.5,'A5'),(6.6,'G5'),(7.75,'E5'),(8.9,'F5'),
        (10.0,'A5'),(11.1,'D6'),(12.25,'F6'),(13.4,'D6'),(14.5,'Bb5'),(15.6,'D6'),(16.75,'C#6'),(17.9,'E6')]
for t0, n in mel1: add(MU, t0, piano(hz(n), 2.4, .2), .1)

# ---------- 2. Угасание (19–28): редкие ноты, замедление ----------
for t0, n, v in [(19.4,'D5',.22),(20.6,'A4',.2),(21.9,'F4',.18),(23.4,'D4',.16),(25.2,'A3',.13)]:
    add(MU, t0, piano(hz(n), 3.2, v), 0)
add(MU, 19.2, pad([hz('D3'), hz('A3'), hz('F4')], 9, .05, attack=2, release=4, bright=4))
for k, t0 in enumerate([25.6, 26.5, 27.6, 29.0]):      # тихое «сердцебиение»
    n = int(SR*.35); t = np.arange(n)/SR
    hb = np.sin(2*np.pi*48*t) * np.exp(-t*14) + .6*np.sin(2*np.pi*44*(t-.16).clip(0)) * np.exp(-(t-.16).clip(0)*14) * (t > .16)
    add(FX, t0, hb, 0, .35 * (1 - k*.18))

# ---------- 3. Возвращение (28.5–36.2): надежда, нарастание ----------
for i, ch in enumerate(['F', 'C', 'Dm', 'Bb']):
    t0 = 29.0 + i * 1.8
    add(MU, t0, pad([hz(f'{n}{3 if j == 0 else 4}') for j, n in enumerate(CH[ch])], 2.4, .06 + i*.03, attack=.6, release=.8), (i % 2 - .5) * .4)
    for k in range(6):
        add(MU, t0 + k * .3, celesta(hz(f'{CH[ch][k % 3]}{5 if k < 3 else 6}'), 1.4, .08 + i*.02), (k % 3 - 1) * .4)
add(MU, 33.6, pad([hz('A2'), hz('E3'), hz('A3'), hz('C#4'), hz('E4')], 2.7, .25, attack=2.2, release=.3, bright=8))   # доминанта перед вспышкой
n = int(SR*1.4); t = np.arange(n)/SR
add(FX, 34.8, band(rng.standard_normal(n), 1500, 14000) * (t/1.4)**3 * .35)          # «вдох»

# ---------- 4. Вспышка и радость (36.2–50): ре мажор ----------
B = 36.2
n = int(SR*3); t = np.arange(n)/SR
add(MU, B, np.sin(2*np.pi*(38*t + 40/6*(1-np.exp(-t*6)))) * np.exp(-t*1.6), 0, .5)        # саб-удар
add(FX, B, band(rng.standard_normal(n), 3000, 16000) * np.exp(-t*1.2), 0, .18)           # тарелка
for k, nn in enumerate(['D5','F#5','A5','D6','F#6','A6','D7']):
    add(MU, B + k*.06, celesta(hz(nn), 3.0, .14), (k - 3) * .25)
for k, nn in enumerate(['D2','D3','A3','D4','F#4','A4','D5']):
    add(MU, B + k*.03, piano(hz(nn), 3.5, .22), (k - 3) * .15)
prog2 = ['D', 'A', 'Bm', 'G', 'D', 'A', 'G', 'D']
for i, ch in enumerate(prog2):
    t0 = B + i * 1.65; last = i == len(prog2) - 1
    ln = 50 - t0 if last else 1.9
    fr = [hz(f'{n}{3 if j == 0 else 4}') for j, n in enumerate(CH[ch])]
    add(MU, t0, pad(fr, ln, .14, attack=.4 if i else .05, release=1.2 if not last else 4.5), -.3)
    add(MU, t0, pad([f*2 for f in fr], ln, .06, attack=.5, release=1.2 if not last else 4.5), .3)
    add(MU, t0, choir([hz(f'{CH[ch][0]}3'), hz(f'{CH[ch][2]}4'), hz(f'{CH[ch][1]}4')], ln, .09 + .02*(i > 3)), 0)
    add(MU, t0, piano(hz(CH[ch][0] + '2'), ln if last else 2.2, .3), -.2)
    if not last:
        seq = [f'{CH[ch][j % 3]}{5 + j // 3}' for j in range(6)]
        for k in range(6):
            add(MU, t0 + k * .275, celesta(hz(seq[[0,1,2,3,2,1][k]]), 1.4, .11), (k % 3 - 1) * .5)
mel2 = [(B+.0,'F#5'),(B+.8,'A5'),(B+1.65,'E5'),(B+2.45,'A5'),(B+3.3,'F#5'),(B+4.1,'B5'),(B+4.95,'D6'),(B+5.75,'B5'),
        (B+6.6,'A5'),(B+7.4,'D6'),(B+8.25,'C#6'),(B+9.05,'E6'),(B+9.9,'D6'),(B+10.7,'B5'),(B+11.55,'F#6')]
for t0, nn in mel2: add(MU, t0, piano(hz(nn), 2.6, .26), .15)

# ---------- 5. звуковой дизайн по событиям сцены ----------
ev = json.load(open('events.json'))
for t0, kind, who, x in ev:
    pan = float(np.clip((x - 2) / 14, -.7, .7))
    if kind == 'hop':
        n = int(SR*.09); t = np.arange(n)/SR
        crunch = band(rng.standard_normal(n), 900, 7000) * np.exp(-t*55) + np.sin(2*np.pi*95*t)*np.exp(-t*40)*.5
        far = who in ('D', 'E', 'F') or (who in ('A', 'B', 'C') and 20 < t0 < 30)
        add(FX, t0, crunch, pan, .05 if far else (.1 if who == 'hero' else .08))
    elif kind == 'give':
        root = 'D' if t0 < 30 else 'A'
        notes = ['A5','D6','F6','A6'] if t0 < 30 else ['E6','A6','C#7']
        for k, nn in enumerate(notes): add(MU, t0 + k*.18, celesta(hz(nn), 1.6, .06 if t0 > 30 else .09), pan)
    elif kind == 'lit':
        for k, nn in enumerate(['D6','F#6','A6','D7']): add(MU, t0 + .4 + k*.05, celesta(hz(nn), 2.2, .07), .2)
        n = int(SR*1.2); t = np.arange(n)/SR
        add(FX, t0 + .3, band(rng.standard_normal(n), 4000, 15000) * np.exp(-t*3) * np.minimum(1, t/.08), .2, .06)
    elif kind == 'far':
        nn = ['D','E','F#','A','B'][int(abs(x * 7)) % 5] + str(6 + int(abs(x * 3)) % 2)
        add(MU, t0, celesta(hz(nn), 1.2, .03), float(np.clip(x / 60, -.8, .8)))

# ветер: сильнее в одиночестве, стихает в конце
wind = np.stack([band(rng.standard_normal(N), 150, 1400), band(rng.standard_normal(N), 150, 1400)])
wenv = envc([(0, 0), (1.5, .06), (18, .05), (22, .09), (27, .1), (31, .05), (36, .02), (50, .015)])
gust = 1 + .5*np.sin(np.arange(N)/SR*.7) * np.sin(np.arange(N)/SR*.23 + 1)
FX += wind * wenv * gust

# ---------- реверберация и сведение ----------
def reverb(x, sec, seed):
    r = np.random.default_rng(seed); n = int(SR*sec); t = np.arange(n)/SR
    ir = r.standard_normal(n) * np.exp(-t*6.9/sec); ir[:int(SR*.015)] = 0; ir /= np.sqrt((ir**2).sum())
    size = 1 << (len(x) + n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:len(x)]
out = np.zeros((2, N))
for ch in range(2):
    out[ch] = MU[ch] + .55*reverb(MU[ch], 3.2, ch + 1) + FX[ch] + .3*reverb(FX[ch], 1.5, ch + 5)
t = np.arange(N)/SR
out *= np.clip((DUR - t)/2, 0, 1) * np.clip(t/.5, 0, 1)
out /= np.abs(out).max(); out = np.tanh(out*1.5)/np.tanh(1.5)*.89
with wave.open('music.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out.T*32767).astype(np.int16).tobytes())
print('music.wav готов')
