"""Саундтрек «Ростка»: фортепиано, струнные, дождь, гром, удар ботинка → music.wav (48 кГц, стерео)."""
import wave, numpy as np

SR, DUR = 48000, 45.0
N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)            # «сухая» музыка
FXL = np.zeros(N); FXR = np.zeros(N)        # эффекты/эмбиент (меньше реверберации)

NOTE = {'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def hz(n):  # 'A4', 'C#5'
    name, octv = n[:-1], int(n[-1]); return 440 * 2 ** ((NOTE[name] + 12 * (octv + 1) - 69) / 12)

def add(bufL, bufR, t, sig, pan=0.0):
    s = int(t * SR); e = min(N, s + len(sig)); sig = sig[:e - s]
    bufL[s:e] += sig * np.sqrt((1 - pan) / 2); bufR[s:e] += sig * np.sqrt((1 + pan) / 2)

def piano(f, dur=2.5, vel=.5):
    n = int(SR * (dur + .5)); t = np.arange(n) / SR
    sig = np.zeros(n); B = .00035
    for k in range(1, 9):
        fk = k * f * np.sqrt(1 + B * k * k)
        if fk > 16000: break
        dec = (1.0 + k * .55) * (2.2 / dur)
        det = 1 + (rng.random() - .5) * .0008
        sig += (np.sin(2 * np.pi * fk * t) + .5 * np.sin(2 * np.pi * fk * det * t)) / k ** 1.25 * np.exp(-t * dec)
    att = np.minimum(1, t / .004)
    rel = np.clip((dur + .5 - t) / .5, 0, 1)
    hammer = rng.standard_normal(n) * np.exp(-t * 180) * .08
    return (sig * att * rel + hammer) * vel * (220 / f) ** .15

def pad(freqs, dur, vol, attack=1.5, release=2.0):
    n = int(SR * dur); t = np.arange(n) / SR
    sig = np.zeros(n)
    for f in freqs:
        for det in (-.004, 0, .004):
            for k in range(1, 7):
                sig += np.sin(2 * np.pi * f * (1 + det) * k * t + rng.random() * 6) / k ** 2.2
    env = np.minimum(1, t / attack) * np.clip((dur - t) / release, 0, 1)
    vib = 1 + .08 * np.sin(2 * np.pi * 4.8 * t)
    return sig * env * vib * vol / len(freqs)

def band(sig, lo, hi):
    S = np.fft.rfft(sig); f = np.fft.rfftfreq(len(sig), 1 / SR)
    S[(f < lo) | (f > hi)] = 0; return np.fft.irfft(S, len(sig))

def env_curve(points):
    t = np.arange(N) / SR; xs, ys = zip(*points); return np.interp(t, xs, ys)

CH = {'Am': ['A', 'C', 'E'], 'F': ['F', 'A', 'C'], 'C': ['C', 'E', 'G'], 'G': ['G', 'B', 'D'], 'Dm': ['D', 'F', 'A']}

# ---------- музыка ----------
sections = [  # (начало, аккорд, длина, шаг арпеджио, октавы, громкость)
    (0.6, 'Am', 3, .75, (3, 4), .22), (3.6, 'F', 3, .75, (3, 4), .22), (6.6, 'C', 3, .75, (3, 4), .25), (9.6, 'G', 3, .75, (3, 4), .25),
    (18.6, 'Am', 3, .75, (3, 4), .22), (21.6, 'F', 3, .75, (3, 4), .24), (24.6, 'C', 3, .5, (3, 4), .27), (27.6, 'G', 2.7, .375, (3, 4), .3),
    (30.3, 'C', 3, .375, (4, 5), .3), (33.3, 'G', 3, .375, (4, 5), .3), (36.3, 'Am', 3, .375, (4, 5), .28), (39.3, 'F', 3, .5, (4, 5), .26),
]
for t0, ch, ln, step, octs, vol in sections:
    root = CH[ch][0]
    add(L, R, t0, piano(hz(f'{root}2'), ln + .8, vol * 1.6), -.2)
    seq = [f'{n}{o}' for o in octs for n in CH[ch]]; patt = seq + seq[-2:0:-1]
    for k in range(int(ln / step)):
        n = patt[k % len(patt)]; f = hz(n)
        add(L, R, t0 + k * step, piano(f, 1.6, vol * (.85 if k % 2 else 1)), np.clip((np.log2(f / 260)) * .35, -.6, .6))

melody = [
    (18.6, 'E5'), (19.6, 'C5'), (20.6, 'A4'), (21.6, 'A4'), (22.6, 'C5'), (23.6, 'F5'),
    (24.6, 'E5'), (25.6, 'G5'), (26.6, 'E5'), (27.6, 'D5'), (28.6, 'G5'), (29.1, 'B5'), (29.6, 'D6'),
    (30.3, 'C6'), (31.05, 'G5'), (31.8, 'E5'), (32.55, 'G5'), (33.3, 'B5'), (34.3, 'D6'), (35.3, 'G5'),
    (36.3, 'C6'), (37.05, 'B5'), (37.8, 'A5'), (38.55, 'E5'), (39.3, 'A5'), (40.3, 'C6'), (41.3, 'F5'),
]
for t0, n in melody:
    add(L, R, t0, piano(hz(n), 2.6, .5 if t0 > 30 else .42), .15)
for k, n in enumerate(['C3', 'G3', 'E4', 'G4', 'C5', 'E5', 'G5', 'C6']):   # финальный аккорд
    add(L, R, 42.3 + k * .07, piano(hz(n), 3.2, .38), (k - 3.5) * .12)

# струнные
for t0, ch, ln, vol in [(24.6, 'C', 3.4, .05), (27.6, 'G', 3.0, .08), (30.3, 'C', 3.4, .14), (33.3, 'G', 3.4, .14),
                        (36.3, 'Am', 3.4, .13), (39.3, 'F', 3.4, .12), (42.3, 'C', 2.7, .12), (0.6, 'Am', 12, .035), (14.4, 'Am', 5, .03)]:
    fr = [hz(f'{n}{3 if i == 0 else 4}') for i, n in enumerate(CH[ch])]
    p = pad(fr, ln, vol, attack=1.2 if t0 > 20 else 3, release=1.6)
    add(L, R, t0, p, -.35); add(L, R, t0 + .02, p, .35)

# ---------- звуковой дизайн ----------
white = rng.standard_normal(N)
# городской ветер/гул в серой части
wind = band(white, 80, 700) * env_curve([(0, 0), (1.5, .05), (12, .05), (14, .08), (17, .02), (30, .02), (32, 0)])
FXL += wind; FXR += np.roll(wind, 2000)
# дождь
rain = band(rng.standard_normal(N), 1500, 9000) * env_curve([(16.5, 0), (17.8, .17), (23.8, .17), (25.8, 0)])
rainR = band(rng.standard_normal(N), 1500, 9000) * env_curve([(16.5, 0), (17.8, .17), (23.8, .17), (25.8, 0)])
FXL += rain; FXR += rainR
# гром после вспышки молнии
n = int(SR * 4); t = np.arange(n) / SR
brown = np.cumsum(rng.standard_normal(n)); brown -= np.convolve(brown, np.ones(4000) / 4000, 'same')
thunder = brown / np.abs(brown).max() * np.minimum(1, t / .08) * np.exp(-t * 1.1) * (1 + .5 * np.sin(t * 9))
add(FXL, FXR, 18.75, thunder * .7)
# шаги прохожих
for k, ts in enumerate(np.arange(11.45, 13.35, .24)):
    n = int(SR * .12); t = np.arange(n) / SR
    thump = (np.sin(2 * np.pi * 70 * t) * .7 + band(rng.standard_normal(n), 100, 1800) * .4) * np.exp(-t * 45)
    add(FXL, FXR, ts, thump * .35, (k % 2 - .5) * .6)
# нарастающий низкий гул перед ударом
n = int(SR * 2.0); t = np.arange(n) / SR
drone = (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.4 * t) + .3 * np.sin(2 * np.pi * 110 * t * (1 + t * .01))) * (t / 2) ** 2 * .35
add(FXL, FXR, 12.5, drone)
# удар ботинка
n = int(SR * 1.6); t = np.arange(n) / SR
boom = np.sin(2 * np.pi * (35 * t + 55 / 8 * (1 - np.exp(-t * 8)))) * np.exp(-t * 4.5)
crunch = band(rng.standard_normal(n), 60, 3000) * np.exp(-t * 14)
add(FXL, FXR, 14.5, boom * .9 + crunch * .5)
# семечко касается земли
n = int(SR * 1.2); t = np.arange(n) / SR
tink = (np.sin(2 * np.pi * 2093 * t) + .4 * np.sin(2 * np.pi * 3136 * t)) * np.exp(-t * 5) * .08
add(L, R, 5.55, tink, .1)
# «вдох» перед цветением и колокольчики
n = int(SR * 1.3); t = np.arange(n) / SR
swell = band(rng.standard_normal(n), 2000, 12000) * (t / 1.3) ** 3 * .25
add(FXL, FXR, 29.0, swell)
for k, nn in enumerate(['C6', 'E6', 'G6', 'C7', 'E7']):
    n = int(SR * 2.5); t = np.arange(n) / SR; f = hz(nn)
    bell = (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3)) * np.exp(-t * 1.6) * .07
    add(L, R, 30.3 + k * .09, bell, (k - 2) * .3)
n = int(SR * 2.5); t = np.arange(n) / SR
add(L, R, 30.3, np.sin(2 * np.pi * 45 * t) * np.exp(-t * 2) * .35)
# сердечко
n = int(SR * .25); t = np.arange(n) / SR
add(L, R, 37.55, np.sin(2 * np.pi * (700 * t + 900 * t * t)) * np.exp(-t * 18) * .1, .2)

# ---------- реверберация и сведение ----------
def reverb(x, seconds, seed):
    r = np.random.default_rng(seed); n = int(SR * seconds); t = np.arange(n) / SR
    ir = r.standard_normal(n) * np.exp(-t * 6.9 / seconds); ir[:int(SR * .012)] = 0; ir /= np.sqrt((ir ** 2).sum())
    m = len(x) + n; size = 1 << (m - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:len(x)]
    return y
wetL, wetR = reverb(L, 2.6, 1), reverb(R, 2.6, 2)
fxwL, fxwR = reverb(FXL, 1.2, 3), reverb(FXR, 1.2, 4)
outL = L + .45 * wetL + FXL + .25 * fxwL
outR = R + .45 * wetR + FXR + .25 * fxwR
t = np.arange(N) / SR
fade = np.clip((DUR - t) / 1.2, 0, 1) * np.clip(t / .3, 0, 1)
st = np.stack([outL, outR], 1) * fade[:, None]
st /= np.abs(st).max(); st = np.tanh(st * 1.6) / np.tanh(1.6) * .89
with wave.open('music.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print('music.wav готов')
