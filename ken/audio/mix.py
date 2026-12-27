"""Narration on the picture's timing; every effect and the music are synthesised here.  python mix.py -> mix.wav, words.json"""
import json, os, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 48000; D = 39.5; N = int(SR * D); rs = np.random.RandomState(7)
CUTS = [(23.72, 24.76, .62), (30.12, 31.10, 2.60)]  # first pause trimmed to about half a second; the second one opened up for the night walk.  No word is touched
def warp(t):
    o = t
    for a, b, k in CUTS: o -= max(0, min(t, b) - a) * (1 - k / (b - a))
    return o
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def fade(b, i=.005, o=.03):
    b = b.copy(); i, o = int(i * SR), min(len(b), int(o * SR)); r = (slice(None), None) if b.ndim == 2 else slice(None)
    if i: b[:i] *= np.linspace(0, 1, i)[r]
    if o: b[len(b) - o:] *= np.linspace(1, 0, o)[r]
    return b
def put(bus, a, t, g=1., pan=0.):
    if a.ndim == 1: a = np.stack([a * np.cos((pan + 1) * np.pi / 4), a * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    i = int(t * SR); a = a[: max(0, N - i)]; bus[i:i + len(a)] += a * g
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a / SR * 2, b / SR * 2], "band", output="sos"), x, axis=0); lp = lambda x, a: sosfilt(butter(2, a / SR * 2, output="sos"), x, axis=0); hp = lambda x, a: sosfilt(butter(2, a / SR * 2, "high", output="sos"), x, axis=0)
T = lambda d: np.arange(int(d * SR)) / SR; cv = lambda t, *k: np.interp(t, [a for a, _ in k], [b for _, b in k]); wn = lambda t: rs.normal(0, 1, len(t)); sw = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)
# ---------------- narration
RAW = "This 0 .24|zoo .32 .56|went .64 .8|undercover .96 1.6|to 1.68 1.84|spy 2.04 2.24|on 2.32 2.4|an 2.48 2.56|orangutan. 2.72 3.44/San 4 4.16|Diego, 4.24 4.96|1985. 5.04 6.56/Ken 6.68 6.8|Allen 6.88 7.28|climbs 7.36 7.68|out 7.76 7.84|of 7.88 7.92|his 8 8.08|enclosure. 8.2 8.8/He 9.12 9.2|doesn't 9.28 9.44|attack 9.64 9.84|anyone. 9.92 10.4/He 10.64 10.72|just 10.8 10.96|looks 11.04 11.28|at 11.32 11.36|the 11.4 11.44|other 11.52 11.68|animals. 11.76 12.32/They 12.72 12.8|put 12.88 12.96|him 13.04 13.12|back. 13.32 13.72/He 13.92 14.08|escapes 14.2 14.56|again. 14.64 15.28/Then 15.76 16|workers 16.16 16.56|forget 16.72 16.88|a 16.92 16.96|crowbar. 17.04 17.68/Ken 18 18.24|passes 18.32 18.72|it 18.76 18.8|to 18.88 18.96|Vicki. 19.04 19.44/Vicki 19.84 20.16|opens 20.24 20.48|a 20.56 20.6|window. 20.64 21.28/So 21.52 21.76|the 21.92 22|keepers 22.08 22.4|dress 22.48 22.72|up 22.8 22.88|as 22.92 22.96|tourists. 23.04 23.707/Ken 24.8 25.04|isn't 25.12 25.36|fooled. 25.48 26.16/And 26.24 26.32|as 26.36 26.4|a 26.48 26.56|kid? 26.64 27.28/He 27.4 27.52|unscrewed 27.6 28.08|his 28.16 28.24|cage 28.32 28.48|at 28.56 28.64|night, 28.72 29.2|went 29.32 29.44|for 29.48 29.52|a 29.6 29.68|walk, 29.76 30.1|and 31.168 31.2|put 31.24 31.28|it 31.36 31.44|back 31.52 31.6|together. 31.68 32.48/He 32.52 32.56|got 32.64 32.72|his 32.8 32.88|own 32.96 33.12|fan 33.24 33.36|club. 33.44 34.24/Tomorrow: 34.52 35.2/two 35.28 35.36|men 35.52 35.76|rob 35.84 36|a 36.08 36.16|bank. 36.36 36.8/They 36.92 37.04|think 37.12 37.36|they're 37.4 37.52|invisible. 37.84 38.48"
vo = load("ken.mp3"); parts = []; p = 0.
for a, b, k in CUTS: q = min(k, b - a) / 2; parts += [fade(vo[int(p * SR): int((a + q) * SR)], 0 if p == 0 else .01, .01), np.zeros((int(max(0, k - 2 * q) * SR), 2), np.float32)]; p = b - q
parts.append(fade(vo[int(p * SR):], .01, .02)); v = np.concatenate(parts); V = np.zeros((N, 2), np.float32); V[: min(N, len(v))] = v[:N]
words = [dict(t=w.split()[0], s=round(warp(float(w.split()[1])), 3), e=round(warp(float(w.split()[2])), 3), l=i) for i, l in enumerate(RAW.split("/")) for w in l.split("|")]; json.dump(words, open("words.json", "w"), indent=0)
# ---------------- effects
def crackle(d, g=1.): t = T(d); x = bp(wn(t), 700, 3400) * .5; pops = (rs.uniform(0, 1, len(t)) > .9994) * rs.uniform(-1, 1, len(t)); x = x * (.5 + .5 * np.interp(t, np.linspace(0, d, int(d * 34) + 2), rs.uniform(0, 1, int(d * 34) + 2))) + bp(pops, 900, 4500) * 9; return np.tanh(x * 1.6) * g
def beep(f=1900, d=.09): t = T(d); return fade(np.sin(2 * np.pi * f * t) * .5 + .15 * np.sin(4 * np.pi * f * t), .004, .012)
def mutter(d, f0=130, seed=0):  # whispered chatter through a tiny speaker, no words
    r = np.random.RandomState(seed); t = T(d); n = int(d * 7) + 2; e = np.interp(t, np.linspace(0, d, n * 2), np.where(np.arange(n * 2) % 2, r.uniform(.4, 1, n * 2), .05)); F = np.interp(t, np.linspace(0, d, n), r.uniform(500, 1500, n)); s = sw(np.interp(t, np.linspace(0, d, n), r.uniform(.8, 1.25, n)) * f0); src = np.sign(s) * .3 + r.normal(0, 1, len(t)) * .5; return bp(src * (1 + .8 * np.sin(2 * np.pi * np.cumsum(F) / SR)), 500, 2800) * e
def whoosh(d, g=1.): t = T(d); x = wn(t); k = t / d; return (bp(x, 200, 900) * (1 - k) + bp(x, 900, 4800) * k) * np.sin(np.pi * k) ** 2.2 * g
def scrape(d, g=1.): t = T(d); e = np.interp(t, np.linspace(0, d, int(d * 26) + 2), rs.uniform(.15, 1, int(d * 26) + 2)); return (bp(wn(t), 700, 3200) * .7 + bp(wn(t), 180, 600)) * e * np.sin(np.pi * t / d) ** .6 * g
def thud(f=70, d=.45, hard=.5): t = T(d); return np.sin(2 * np.pi * (f * t + 16 * (1 - np.exp(-t * 24)) / 24)) * np.exp(-t * 12) + bp(wn(t), 90, 800) * np.exp(-t * 36) * hard
def step(f=96, b=2400, d=.15): t = T(d); return bp(wn(t), 180, b) * np.exp(-t * 48) * .9 + np.sin(2 * np.pi * f * t) * np.exp(-t * 42) * .5
def rustle(d, g=1.): t = T(d); e = np.interp(t, np.linspace(0, d, int(d * 30) + 2), rs.uniform(0, 1, int(d * 30) + 2) ** 3); return bp(wn(t), 1800, 8000) * e * np.sin(np.pi * t / d) * g
def ring(fs, qs, d, g=1.): t = T(d); return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t * q) / (1 + .4 * i) for i, (f, q) in enumerate(zip(fs, qs))) * g
def clink(k=1., d=.7): return ring([2140 * k, 3410 * k, 5230 * k, 7100 * k], [9, 12, 17, 24], d) + np.pad(bp(wn(T(.03)), 2000, 9000) * np.exp(-T(.03) * 160), (0, int(d * SR) - int(.03 * SR)))
def bird(seed):
    r = np.random.RandomState(seed); out = np.zeros(int(1.1 * SR)); p = 0; f = r.uniform(2600, 4300)
    for i in range(r.randint(2, 6)): d = r.uniform(.05, .13); t = T(d); y = sw(cv(t, (0, f * r.uniform(.9, 1.2)), (d * .5, f * r.uniform(1.05, 1.4)), (d, f * r.uniform(.8, 1.1)))) * np.sin(np.pi * t / d) ** 1.4; a = int(p * SR); out[a:a + len(y)] += y[: len(out) - a]; p += d + r.uniform(.02, .09)
    return out
def splat(): t = T(.38); return bp(wn(t), 250, 1500) * np.exp(-t * 26) * 1.3 + sw(cv(t, (0, 420), (.06, 120), (.38, 70))) * np.exp(-t * 20) * .8 + np.roll(bp(wn(t), 900, 3800) * np.exp(-t * 30) * .5, int(.035 * SR))
def creak(d, f0, f1, g=1.): t = T(d); f = cv(t, (0, f0), (d, f1)) * (1 + .10 * np.interp(t, np.linspace(0, d, int(d * 22) + 2), rs.normal(0, 1, int(d * 22) + 2))); ph = np.cumsum(f) / SR; pulse = np.exp(-(ph % 1) * 9); return (bp(pulse - pulse.mean(), 300, 1300) * 1.3 + bp(pulse - pulse.mean(), 1800, 3600) * .8) * np.sin(np.pi * t / d) ** .5 * g
def squeak(d, f, g=1.): t = T(d); v = 1 + .03 * np.sin(2 * np.pi * 31 * t); return (sw(cv(t, (0, f), (d * .6, f * 1.32), (d, f * 1.12)) * v) + .4 * sw(cv(t, (0, 2 * f), (d * .6, 2.64 * f), (d, 2.24 * f)) * v)) * np.sin(np.pi * t / d) ** 1.2 * g
def click(g=1.): t = T(.09); return (np.sin(2 * np.pi * 1750 * t) * np.exp(-t * 95) + np.sin(2 * np.pi * 3900 * t) * np.exp(-t * 150) * .6 + bp(wn(t), 1500, 8000) * np.exp(-t * 260)) * g
def crowd(d, n=46):
    """A cheer: many voices gliding on open vowels, claps, whistles."""
    t = T(d); out = np.zeros((len(t), 2)); 
    for i in range(n):
        r = np.random.RandomState(100 + i); f0 = r.uniform(150, 420); g = np.interp(t, np.linspace(0, d, 7), f0 * r.uniform(.85, 1.35, 7)); s = sum(np.sin(2 * np.pi * np.cumsum(g * h) / SR + r.uniform(0, 6)) / h for h in range(1, 9)) + r.normal(0, .35, len(t)); F = r.choice([700, 850, 600]); y = bp(s, F * .7, F * 1.4) + .6 * bp(s, 1050, 1500) + .25 * bp(s, 2400, 3200); e = np.clip((t - r.uniform(0, .18)) / .16, 0, 1) * (.65 + .35 * np.sin(2 * np.pi * r.uniform(.8, 2.4) * t + r.uniform(0, 6))); q = r.uniform(-.9, .9); out += np.stack([y * e * np.cos((q + 1) * np.pi / 4), y * e * np.sin((q + 1) * np.pi / 4)], 1)
    for i in range(int(d * 60)): a = int(rs.uniform(.05, d - .05) * SR); c = bp(rs.normal(0, 1, 900), 900, 3600) * np.exp(-np.arange(900) / 130); q = rs.uniform(0, 1); m = min(900, len(t) - a); out[a:a + m] += np.stack([c * q, c * (1 - q)], 1)[:m] * 1.6
    w = squeak(.5, 1900, 1.2); a = int(.35 * SR); out[a:a + len(w)] += w[: len(t) - a, None] * .8; return out / np.abs(out).max()
def air(d, seed=0): x = np.random.RandomState(seed).normal(0, 1, (int(d * SR), 2)); return fade(lp(x, 260) * 1.6 + bp(x, 1800, 5200) * .10, .12, .12) * .10
def crickets(d): t = T(d); y = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 27 * t) > 0) * (np.sin(2 * np.pi * 1.55 * t) > .15) + .7 * np.sin(2 * np.pi * 4720 * t + 1) * (np.sin(2 * np.pi * 31 * t) > 0) * (np.sin(2 * np.pi * 1.2 * t + 2) > .3); return fade(lp(y, 7000), .2, .2)
def room(x, w=.25, d=.6, q=8): ir = rs.normal(0, 1, (int(d * SR), 2)) * np.exp(-np.arange(int(d * SR)) / SR * q)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); x = np.stack([x, x], 1) if x.ndim == 1 else x; return x + np.stack([fftconvolve(x[:, i], ir[:, i])[: len(x)] for i in (0, 1)], 1) * w
C = dict(hook=0, wall=3.65, stroll=8.95, door=12.5, bar=15.45, toss=17.75, pry=19.55, hero=21.25, fooled=23.9, night=25.75, wgir=28.45, wcart=29.27, wflam=30.09, wmap=30.91, back=31.7, club=33.6, bank=35.3); X = np.zeros((N, 2), np.float32)
# 1 radio
put(X, crackle(.42), 0, .50, -.2); put(X, beep(), .02, .16, -.2); put(X, whoosh(.85), .60, .75); put(X, mutter(.75, 125, 1), 1.38, .55, -.5); put(X, beep(2050), 2.12, .14, -.4); put(X, crackle(.20), 2.18, .40, .4); put(X, mutter(.70, 190, 2), 2.32, .50, .5); put(X, crackle(.30), 3.05, .40, .3); put(X, beep(1700), 3.32, .12, .3)
for a, b, s in ((0, 12.5, 1), (12.5, 25.75, 2), (33.6, 35.3, 3)): put(X, air(b - a, s), a, .9)
for i, t0 in enumerate((1.0, 4.1, 5.3, 6.9, 9.05, 9.7, 10.3, 11.6, 12.2, 15.6, 16.8, 18.2, 20.3, 24.6)): put(X, room(bird(i), .5, .8, 5), t0, .13 if not 8.9 < t0 < 12.5 else .20, (-.8, .6, -.3, .8)[i % 4])
# 2 wall
w = C["wall"]; put(X, step(120, 3000), w + .42, .75, -.3); put(X, scrape(.35), w + .44, .24, -.3); put(X, step(110, 3000), w + 1.10, .75, .3); put(X, scrape(1.15), w + 1.45, .46); put(X, rustle(1.0), w + 1.6, .35); put(X, scrape(.8), w + 3.15, .38, .1); [put(X, step(88, 1800), w + q, .6, s) for q, s in ((4.20, .3), (4.60, -.3))]; put(X, thud(62, .5, .35), w + 4.60, 1.05); [put(X, click()[::1] * .5, w + 4.72 + .09 * i ** 1.2, .12, .2) for i in range(5)]
# 3 stroll
w = C["stroll"]; [put(X, step(72, 1300), w + .13 + i * .335, .42, -.4 + i * .1) for i in range(6)]; put(X, whoosh(.35), w + 2.36, .18, .5); put(X, splat(), w + 2.76, 1.0, .45)
# 4 door
w = C["door"]; put(X, creak(.36, 60, 110), w, .40); put(X, room(thud(54, .8, 1.3) + ring([212, 341, 566, 893], [7, 9, 12, 16], .8, .42), .5, .9, 5), w + .34, 1.35); put(X, clink(.55, .4), w + .36, .16); [put(X, step(120, 2600), w + .62 + i * .16, .30, .3 - .15 * i) for i in range(4)]; [put(X, bp(wn(T(.05)), 900, 3800) * np.exp(-T(.05) * 90), w + 1.42 + i * .185, .55, -.4) for i in range(4)]; [put(X, step(70, 1100), w + 1.30 + i * .21, .34, .8 - i * .13) for i in range(7)]
# 5 crowbar
w = C["bar"]; put(X, clink(1., .9), w + .24, .62); put(X, clink(1.16, .5), w + .44, .34); put(X, clink(.93, .4), w + .56, .16); [put(X, step(100, 2000), w + .30 + i * .42, .20 - i * .03, .3) for i in range(4)]; [put(X, step(58, 900), w + .95 + i * .2, .5, -.5 + i * .1) for i in range(3)]; put(X, rustle(.4), w + 1.5, .4); put(X, clink(.8, .3), w + 1.90, .15)
w = C["toss"]; put(X, whoosh(.42), w + .72, .95, .3); [put(X, whoosh(.13), w + 1.0 + i * .13, .5 - i * .1, .5 + i * .1) for i in range(4)]
w = C["pry"]; put(X, whoosh(.16), w, .6, -.6); put(X, step(150, 3500), w + .155, 1.1, -.1); put(X, clink(.9, .5), w + .16, .42, -.1); put(X, clink(.7, .25), w + .60, .22, .2); put(X, creak(.58, 34, 92), w + .74, .95, .2); put(X, thud(120, .25, .8), w + 1.30, .5, .2)
# 6 slow boots
w = C["hero"]; [put(X, room(step(64, 1100, .22), .4, .5), w + .28 + i * .46, .55, (-.3, .3)[i % 2]) for i in range(5)]
# 7 silence, one blink
w = C["fooled"]; put(X, squeak(.05, 620, .5), w + 1.31, .10)
# 8 night
w = C["night"]; put(X, crickets(7.7), w + .05, .022); [put(X, squeak(.12, 900 + 60 * (i % 3), 1.), w + .05 + i * .165, .22, -.2) for i in range(7)]; put(X, creak(.28, 70, 130), w + 1.28, .30, .1)
for i in range(7): put(X, room(step(210, 4200, .07), .5, .4), w + 1.62 + i * .124, .34, -.2 + i * .07)
def tip(t0, n, dt, g=.30): [put(X, room(step(190 + 14 * (i % 2), 3600, .08), .25, .3), t0 + i * dt, g, (-.2, .2)[i % 2]) for i in range(n)]
def owl(t0): [put(X, room(fade(sw(cv(T(d_), (0, 370), (d_, 345))) * np.sin(np.pi * T(d_) / d_) ** .7, .02, .05), .7, 1.2, 4), t0 + o_, .16, .7) for o_, d_ in ((0, .16), (.24, .34))]
w = C["wgir"]; tip(w + .04, 7, .118); t = T(.55); put(X, bp(rs.normal(0, 1, len(t)), 120, 700) * np.sin(np.pi * t / .55) ** 2 * (1 + .6 * np.sin(2 * np.pi * 23 * t)), w + .12, .55, .4); put(X, squeak(.07, 700, .6), w + .52, .12, .4)
w = C["wcart"]; tip(w + .04, 7, .118); [put(X, bp(rs.normal(0, 1, int(.11 * SR)), 700, 2600) * np.sin(np.pi * T(.11) / .11) ** 2, w + .18 + i * .24, .55, .1) for i in range(3)]; t = T(.8); put(X, fade(np.sin(2 * np.pi * 120 * t) + .4 * np.sin(2 * np.pi * 240 * t), .02, .02), w, .035, .4); put(X, bp(wn(T(.05)), 1800, 6000) * np.exp(-T(.05) * 120), w + .40, .3)
w = C["wflam"]; tip(w + .03, 3, .12); [put(X, room(sw(cv(T(.12), (0, 480), (.12, 1250))) * np.exp(-T(.12) * 26), .6, .8, 5), w + o_, .22, p_) for o_, p_ in ((.16, .5), (.58, -.4))]; put(X, room(squeak(.13, 520, 1.) * (1 + .7 * np.sin(2 * np.pi * 40 * T(.13))), .5, .6), w + .44, .22, .5); owl(w - .30)
w = C["wmap"]; tip(w + .02, 2, .12, .22); put(X, squeak(.16, 300, 1.), w + .44, .22, -.1)
w = C["back"] - 3.95; put(X, creak(.22, 130, 70), w + 4.02, .28, .1); [put(X, squeak(.10, 1010 - 40 * (i % 3), 1.), w + 4.37 + i * .155, .20, -.2) for i in range(4)]; put(X, room(click(1.6), .5, .5), w + 5.04, .95, -.1); put(X, rustle(.3), w + 5.2, .30); t = T(.5); put(X, bp(wn(t), 300, 1100) * np.sin(np.pi * t / .5) ** 2, w + 5.42, .10)
# 9 cheer, 10 security tape
put(X, fade(crowd(1.75), .03, .012), C["club"] - .02, .95); w = C["bank"]; d = 39.5 - w; t = T(d); put(X, fade((np.sin(2 * np.pi * 60 * t) + .5 * np.sin(2 * np.pi * 120 * t) + .25 * np.sin(2 * np.pi * 180 * t)) * .12 + bp(wn(t), 2500, 7000) * .035, .005, .05), w, .55); put(X, crackle(.10), w, .7); t = T(3.6); put(X, fade(bp(rs.normal(0, 1, len(t)), 160, 620) * (.55 + .45 * np.sin(2 * np.pi * np.cumsum(cv(t, (0, 5.5), (3.6, 1.2))) / SR)) * cv(t, (0, .9), (3.2, .5), (3.6, 0)), .02, .1), w + .1, .30)
# ---------------- music: plucked upright bass, brushes, muted vibes, all minor and on tiptoe
M = np.zeros((N, 2), np.float32); BPM = 118.; B = 60 / BPM; note = lambda m: 440 * 2 ** ((m - 69) / 12)
def bass(m, d=.42, g=1.): t = T(d + .1); f = note(m); y = sum(np.sin(2 * np.pi * f * h * t * (1 + .0004 * h * h)) * np.exp(-t * (3.2 + 2.1 * h)) / h ** .9 for h in range(1, 9)); return fade((lp(y, 1500) + bp(wn(t), 700, 2500) * np.exp(-t * 130) * .30) * np.clip((d + .1 - t) / .08, 0, 1), .002, .02) * g
def vibe(m, d=.7, g=1.): t = T(d); f = note(m); return fade((np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 14)) * (1 + .2 * np.sin(2 * np.pi * 5.5 * t)), .003, .05) * g
def snap(): t = T(.16); return (bp(wn(t), 1400, 3000) * np.exp(-t * 60) + np.roll(bp(wn(t), 1700, 2600) * np.exp(-t * 90), 260) * .8)
def brush(): t = T(.09); return hp(wn(t), 5000) * np.exp(-t * 48) * .5
def pizz(m, d=.3): t = T(d); f = note(m); return fade(sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (9 + 5 * h)) / h for h in range(1, 7)), .002, .02)
LINE = [(0, 38), (1, 41), (1.5, 43), (2, 44), (2.5, 45), (3.5, 36), (4, 38), (5, 41), (5.5, 40), (6, 39), (6.5, 38), (7.5, 37)]; TOP = [(2.75, 65), (3, 68), (6.75, 64), (7, 62)]
def groove(t0, t1, g=1., full=1, start=0.):
    q = start
    while True:
        base = t0 + (q - start) * B
        if base >= t1: break
        for o, m in LINE:
            u = base + o * B
            if u < t1 - .05: put(M, bass(m + 12 * 0), u, .50 * g)
        for b_ in range(8):
            u = base + b_ * B
            if u < t1 - .05 and b_ % 2: put(M, room(snap(), .4, .4), u, .20 * g, .3)
            if full:
                for h in (0, .66): 
                    if u + h * B < t1 - .05: put(M, brush(), u + h * B, .10 * g, -.4)
        if full:
            for o, m in TOP:
                u = base + o * B
                if u < t1 - .1: put(M, vibe(m), u, .10 * g, .4); put(M, pizz(m - 12), u, .14 * g, -.3)
        q += 8
groove(0, 3.62, .85); groove(3.9, 12.45, .75); groove(15.45, 19.5, .8, 0); groove(19.55, 21.2, .7, 0); groove(21.25, 23.80, 1.75, 1)
for i, (o, m) in enumerate([(0, 74), (1, 77), (2, 81), (3, 80), (4, 77), (5, 74), (6, 73), (7, 74), (8, 74), (9, 77), (10, 81), (11, 80), (12, 77), (13, 74), (14, 73), (15, 81), (16, 86)]): put(M, room(vibe(m, 1.1), .6, 1.2, 3.5), C["night"] + .15 + i * .455, .17, .4 * (-1) ** i)
for o, m in ((0, 38), (.41, 45), (.82, 41), (1.23, 45), (1.64, 38), (2.05, 44), (2.46, 43), (2.87, 45)): put(M, bass(m, .34), C["wgir"] + o, .95); put(M, pizz(m + 24), C["wgir"] + o + .205, .30, .3); put(M, brush(), C["wgir"] + o + .205, .25, -.3)
for i, m in enumerate((62, 65, 69, 74)): (put(M, vibe(m, 1.2), C["club"] + i * .10, .20), put(M, pizz(m), C["club"] + i * .10, .20))
e = np.abs(V).max(1); k = int(.18 * SR); e = np.convolve((e > .02).astype(np.float32), np.ones(k) / k, "same"); du = 1 - .50 * np.clip(e * 2, 0, 1); ref = np.sqrt((V[np.abs(V[:, 0]) > .01] ** 2).mean()); vb = V / ref * .13; xb = X * .30 * (1 - .35 * np.clip(e * 2, 0, 1))[:, None]; mb = M * .20 * du[:, None]; mix = vb + xb + mb; mix[: int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR))[:, None]; mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), "mix.wav"], input=mix.astype(np.float32).tobytes(), check=True); r = subprocess.run(["ffmpeg", "-i", "mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; print("\n".join(x for x in r[r.rindex("Summary"):].split("\n") if "I:" in x or "Peak" in x)); rm = lambda a: round(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9), 1); L_ = list(C.items()) + [("end", D)]
for (n, a), (_, b) in zip(L_, L_[1:]): s = slice(int(a * SR), int(b * SR)); print(f"{n:7s} voice {rm(vb[s]):6} fx {rm(xb[s]):6} music {rm(mb[s]):6}")
print("last word ends", words[-1]["e"], "| voice ends", round(np.nonzero(np.abs(V[:, 0]) > .02)[0][-1] / SR, 2), "of", D)
