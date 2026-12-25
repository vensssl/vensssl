"""Voice on the picture's timing, effects synthesised in code, full mix.  python mix.py [--music file]"""
import json, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 48000; D = 50.0; N = int(SR * D); rs = np.random.RandomState(7); MUS = sys.argv[sys.argv.index("--music") + 1] if "--music" in sys.argv else None
def load(f, peak=None):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy(); return a * (peak / np.abs(a).max()) if peak else a
def seg(a, s=0, d=None, fi=.005, fo=.03):
    b = a[int(s * SR): None if d is None else int((s + d) * SR)].copy(); i, o = int(fi * SR), min(len(b), int(fo * SR)); b[:i] *= np.linspace(0, 1, i)[:, None] if i else 1; b[len(b) - o:] *= np.linspace(1, 0, o)[:, None]; return b
def put(bus, a, t, g=1., pan=0.):
    if a.ndim == 1: a = np.stack([a * np.cos((pan + 1) * np.pi / 4), a * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    i = int(t * SR); s = max(0, -i); i = max(0, i); a = a[s: s + max(0, N - i)]; bus[i:i + len(a)] += a * g
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a / SR * 2, b / SR * 2], "band", output="sos"), x, axis=0); lp = lambda x, a: sosfilt(butter(2, a / SR * 2, output="sos"), x, axis=0); T = lambda d: np.arange(int(d * SR)) / SR; cv = lambda t, *k: np.interp(t, [a for a, _ in k], [b for _, b in k])
RAW = """This 0 .24|man .32 .56|parked .64 .88|a .96 1.04|plane 1.12 1.60|outside 1.68 2.00|a 2.04 2.08|bar. 2.16 2.64@.35
To 3.173 3.20|win 3.28 3.36|a 3.40 3.44|bet. 3.52 4.08@5.80
It's 4.32 4.52|1956. 4.56 6.04@7.75
He 6.24 6.32|says 6.40 6.56|he 6.60 6.64|can 6.72 6.80|get 6.88 6.96|from 7.04 7.12|New 7.20 7.28|Jersey 7.36 7.76|to 7.84 7.92|New 8.00 8.08|York 8.16 8.48|in 8.56 8.72|15 8.80 9.20|minutes. 9.28 9.76@9.60
The 10.16 10.24|other 10.32 10.40|guy 10.48 10.64|doesn't 10.72 10.88|believe 10.96 11.20|him. 11.32 11.52@13.68
So 11.92 12.00|he 12.08 12.16|steals 12.24 12.48|a 12.52 12.56|plane. 12.64 13.28@15.75
3 13.52 13.68|a.m. 13.76 14.16@17.60
No 14.56 14.64|lights. 14.72 15.32@18.62
No 15.44 15.52|radio. 15.60 16.24@19.66
And 16.48 16.72|he's 16.80 17.12|drunk. 17.24 17.84@21.00
He 18.08 18.16|lands 18.24 18.48|between 18.56 18.88|the 18.96 19.04|parked 19.16 19.36|cars. 19.44 20.08@23.00
Right 20.24 20.48|at 20.56 20.64|the 20.72 20.80|bar. 21.00 21.40@25.35
His 21.60 21.76|punishment? 21.84 22.44@27.10
A 22.773 22.80|100 22.88 23.28|dollar 23.36 23.60|fine. 23.68 24.64@28.70
Two 24.72 24.80|years 24.88 25.12|later, 25.32 25.56|he's 25.60 25.72|in 25.76 25.84|a 25.88 25.92|bar 26.04 26.16|again. 26.40 26.76@31.10
Telling 26.88 27.12|the 27.16 27.20|story. 27.60 28.08@33.32
A 28.16 28.20|man 28.24 28.48|says: 28.64 29.04@34.92
that 29.12 29.36|never 29.48 29.60|happened. 29.68 30.52@35.95
So 30.64 30.72|he 30.80 30.88|steals 30.96 31.20|another 31.40 31.60|plane. 31.92 32.293@39.40
And 32.347 32.40|does 32.48 32.56|it 32.60 32.64|again. 32.72 33.56@42.25
This 33.60 33.76|time, 34.04 34.347@44.70
he 34.373 34.40|goes 34.48 34.64|to 34.72 34.80|jail. 34.88 35.39@45.62"""
vo = load("raw/vo.mp3"); LN = []; words = []; V = np.zeros((N, 2), np.float32)
for l in RAW.split("\n"): w, at = l.split("@"); LN.append(([(a, float(b), float(c)) for a, b, c in (x.split() for x in w.split("|"))], float(at)))
for i, (w, at) in enumerate(LN):
    s = max(0, w[0][1] - .035); nx = LN[i + 1][0][0][1] if i + 1 < len(LN) else 99; e = min(w[-1][2] + .10, max(w[-1][2], nx - .03)); put(V, seg(vo, s, e - s, .006, .035), at - (w[0][1] - s)); words += [dict(t=a, s=round(b - w[0][1] + at, 3), e=round(c - w[0][1] + at, 3), l=i) for a, b, c in w]
json.dump(words, open("words.json", "w"), indent=0)
# ---- synthesised effects
def engine(d, rpm, vol, seed=0):
    t = T(d); f = cv(t, *rpm) * (1 + .012 * np.interp(t, np.linspace(0, d, int(d * 14) + 2), np.random.RandomState(seed).normal(0, 1, int(d * 14) + 2))); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(h * ph + h * h) / h ** .75 for h in range(1, 14)); y *= .72 + .28 * np.sin(ph / 2) + .14 * np.sin(ph / 4 + 1); n = bp(np.random.RandomState(seed + 1).normal(0, 1, len(t)), 220, 2600) * (.55 + .45 * np.clip(np.sin(ph), 0, 1)); y = np.tanh((lp(y, 1500) * .33 + n * .75) * .9); return y * cv(t, *vol)
def screech(d, vol, seed=0, f0=1020):
    r = np.random.RandomState(seed); t = T(d); j = np.interp(t, np.linspace(0, d, int(d * 40) + 2), r.normal(0, 1, int(d * 40) + 2)); y = np.zeros(len(t))
    for k, a in ((1, 1), (1.32, .6), (2.03, .45), (2.7, .25)): y += a * np.sin(2 * np.pi * np.cumsum(f0 * k * (1 + .018 * j) * cv(t, (0, 1.12), (d, .80))) / SR + 2.2 * j)
    y = y * .24 + bp(r.normal(0, 1, len(t)), 700, 3600) * .75; return np.tanh(y) * cv(t, *vol) * (.8 + .2 * np.interp(t, np.linspace(0, d, int(d * 24) + 2), r.uniform(0, 1, int(d * 24) + 2)))
def thump(f=62, d=.5, g=1.): t = T(d); return (np.sin(2 * np.pi * (f * t + 18 * (1 - np.exp(-t * 22)) / 22)) * np.exp(-t * 11) + bp(rs.normal(0, 1, len(t)), 90, 900) * np.exp(-t * 34) * .7) * g
def step(hard=1.): t = T(.16); return bp(rs.normal(0, 1, len(t)), 180, 2400 * hard) * np.exp(-t * 48) * .9 + np.sin(2 * np.pi * 96 * t) * np.exp(-t * 42) * .55
def whoosh(d, f0, f1, g=1.): t = T(d); x = rs.normal(0, 1, len(t)); k = t / d; a, b = bp(x, 200, 900), bp(x, 900, 4800); return (a * (1 - k) + b * k) * np.sin(np.pi * k) ** 2.2 * g
def rustle(d, g=1.): t = T(d); x = bp(rs.normal(0, 1, len(t)), 1800, 9000); e = np.interp(t, np.linspace(0, d, int(d * 30) + 2), rs.uniform(0, 1, int(d * 30) + 2) ** 3); return x * e * np.sin(np.pi * t / d) * g
def tick(f=2600, g=1.): t = T(.07); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 90) + bp(rs.normal(0, 1, len(t)), 1500, 8000) * np.exp(-t * 160)) * g
def chirp(): t = T(.42); return np.sin(2 * np.pi * np.cumsum(cv(t, (0, 330), (.12, 420), (.2, 380), (.42, 300))) / SR) * (.6 + .4 * np.sin(2 * np.pi * 26 * t)) * np.sin(np.pi * t / .42)
def city(d, g=1.): x = rs.normal(0, 1, (int(d * SR), 2)); return seg((lp(x, 180) * 3.2 + bp(x, 300, 900) * .28) * .12 * g, 0, None, .15, .25)
def bark(): t = T(.16); return np.tanh(sum(np.sin(2 * np.pi * h * np.cumsum(cv(t, (0, 520), (.05, 640), (.16, 380))) / SR) / h for h in range(1, 9))) * np.exp(-t * 15) * np.minimum(1, t / .006)
def room(x, w=.22, d=.7): ir = rs.normal(0, 1, (int(d * SR), 2)) * np.exp(-np.arange(int(d * SR)) / SR * 7)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); x = np.stack([x, x], 1) if x.ndim == 1 else x; return x + np.stack([fftconvolve(x[:, i], ir[:, i])[: len(x)] for i in (0, 1)], 1) * w
X = np.zeros((N, 2), np.float32); gl, dr, pa, gv, sn, wi = load("raw/glass.mp3", .8), load("raw/door.mp3", .8), load("raw/party.mp3", .6), load("raw/gavel.mp3", .8), load("raw/snore.mp3", .6), load("raw/wind.mp3", .5)
put(X, city(7.6), 0, .5); put(X, engine(3.1, ((0, 92), (1.6, 84), (2.4, 46), (3.1, 20)), ((0, .55), (1.6, .95), (2.35, .55), (3.0, 0), (3.1, 0)), 1), 0, .50); put(X, screech(1.72, ((0, 0), (.05, .9), (1.3, 1), (1.62, .5), (1.72, 0)), 2), .78, .46); put(X, thump(70, .5), .80, .5); put(X, thump(52, .7), 3.07, .8); [put(X, tick(1400 + 300 * i, .5), 2.62 + .13 * i ** 1.25, .22) for i in range(4)]; put(X, tick(3900, .8), 3.02, .20, .4)
[put(X, step(.9), 3.24 + i * .20, .34 + .06 * i, .2) for i in range(6)]; put(X, rustle(.45), 4.42, .30, .35); [put(X, step(.9), 5.30 + i * .245, .40 - i * .022, .45) for i in range(8)]; put(X, seg(dr, 0, .9, 0, .3), 6.60, .20); put(X, lp(seg(pa, .8, 1.0, .25, .1), 1500), 6.75, .30)
def barroom(a, b, g): L_ = b - a; put(X, seg(np.concatenate([pa, pa])[int(.5 * SR):], 0, L_, .06, .06), a, g)
barroom(7.6, 13.6, .13); put(X, seg(sn, 0, 2.0, .1, .3), 11.0, .10); put(X, city(6), 7.6, .22); [put(X, tick(3300 + 200 * (i % 2), .7), q, .10) for i, q in enumerate((8.3, 10.2, 12.4))]; barroom(13.6, 15.25, .11); [put(X, rustle(.14), 13.72 + i * .30, .10) for i in range(4)]; put(X, whoosh(.62, 0, 0), 14.86, .95)
put(X, city(2.2), 15.25, .4); put(X, bp(rs.normal(0, 1, int(2.2 * SR)), 4200, 5200) * (.5 + .5 * np.sin(2 * np.pi * 21 * T(2.2))) * .05, 15.25, .5); put(X, tick(1200, 1.), 15.95, .4); put(X, engine(1.45, ((0, 14), (.5, 22), (.8, 58), (1.45, 82)), ((0, .2), (.5, .5), (.8, .9), (1.45, .8)), 4), 16.0, .36)
put(X, engine(5.35, ((0, 80), (1, 86), (2, 78), (3.2, 88), (4.2, 80), (5.35, 84)), ((0, .7), (5.35, .7)), 5), 17.45, .24); put(X, seg(wi, 0, 5.3, .15, .2), 17.45, .34); put(X, chirp(), 20.55, .20, .3); put(X, chirp(), 21.45, .12, .5); t = T(.13); put(X, np.sin(2 * np.pi * np.cumsum(cv(t, (0, 260), (.05, 520), (.13, 300))) / SR) * np.sin(np.pi * t / .13), 21.20, .30)
put(X, city(4.2), 22.8, .5); put(X, engine(3.3, ((0, 90), (1.9, 84), (2.7, 44), (3.3, 18)), ((0, .8), (1.9, .85), (2.7, .45), (3.2, 0), (3.3, 0)), 6), 22.8, .40); put(X, screech(2.0, ((0, 0), (.05, .85), (1.5, 1), (1.85, .5), (2.0, 0)), 7, 940), 23.62, .34); [put(X, whoosh(.26, 0, 0), 22.95 + i * .30, .22, (-.6, .6)[i % 2]) for i in range(7)]; put(X, thump(54, .6), 26.05, .6); put(X, seg(gl, 0, 1.0, 0, .4), 26.02, .60)
put(X, bp(rs.normal(0, 1, int(3.95 * SR)), 300, 2400) * (.4 + .6 * np.abs(np.sin(2 * np.pi * 3.1 * T(3.95)) * np.sin(2 * np.pi * 1.7 * T(3.95)))) * .05, 27.0, .9); put(X, seg(gv, 0, .45, 0, .1), 27.0, .75); put(X, rustle(.85), 28.75, .42, .1); put(X, tick(1800, .5), 29.62, .2)
barroom(30.95, 34.75, .14); barroom(34.75, 36.30, .16); t = T(1.35); put(X, seg(sn, 0, 1.6, .1, .3), 37.6, .09); put(X, thump(120, .16, .7), 37.50, .5); put(X, tick(2100, 1.), 37.50, .30); t = T(.22); put(X, np.sin(2 * np.pi * np.cumsum(cv(t, (0, 700), (.06, 1500), (.22, 1350))) / SR) * np.exp(-t * 26), 38.02, .30)
put(X, city(2.75), 39.1, .35); put(X, bp(rs.normal(0, 1, int(2.75 * SR)), 4200, 5200) * (.5 + .5 * np.sin(2 * np.pi * 21 * T(2.75))) * .05, 39.1, .7); put(X, lp(engine(2.75, ((0, 40), (2.75, 66)), ((0, .5), (2.75, .9)), 8), 900), 39.1, .40, .3); put(X, bark(), 40.75, .06, .2)
put(X, city(2.55), 41.85, .6); put(X, lp(engine(2.3, ((0, 88), (1.5, 78), (2.3, 26)), ((0, .7), (1.5, .8), (2.2, 0), (2.3, 0)), 9), 1400), 41.85, .36); put(X, lp(screech(1.5, ((0, 0), (.05, .8), (1.1, .9), (1.5, 0)), 10, 1100), 2600), 42.32, .30); [put(X, seg(rustle(.25), 0) if 0 else rustle(.25), 41.95 + i * .4, .10, -.5) for i in range(5)]
put(X, room(thump(90, .5, .8)[: int(.5 * SR)]), 44.42, .5); t = T(1.2); put(X, room(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * q) for f, q in ((612, 6), (1377, 8), (2210, 11), (3470, 16)))) * .3, 44.42, .34); put(X, city(5.6), 44.4, .14); [put(X, rustle(.16), 44.65 + i * .27, .22) for i in range(4)]; put(X, chirp()[::2] * .5, 46.3, .05, .5)
t = T(1.5); put(X, engine(1.5, ((0, 12), (.4, 20), (.7, 52), (1.5, 92)), ((0, .15), (.4, .4), (.7, .7), (1.5, 1.)), 1), 48.5, .55)
M = np.zeros((N, 2), np.float32)
if MUS: # silence right after the plane stops, and when the bar freezes
    m = load(MUS, .8); [put(M, seg(m, s, d, fi, fo), at, g) for at, d, s, fi, fo, g in ((0, 2.95, 0, .02, .35, .16), (6.2, 7.55, 5.7, .5, .05, .22), (13.75, 1.4, 13.2, .05, .1, .22), (15.6, 11.35, 15.2, .3, .1, .18), (27.0, 9.27, 26.6, .1, .012, .20), (39.1, 7.6, 1.9, .2, .1, .18), (46.7, 2.6, 9.5, .1, 1.2, .14))]
e = np.abs(V).max(1); k = int(.18 * SR); e = np.convolve((e > .02).astype(np.float32), np.ones(k) / k, "same"); du = 1 - .52 * np.clip(e * 2, 0, 1); ref = np.sqrt((V[np.abs(V[:, 0]) > .01] ** 2).mean()); mix = V / ref * .13 + (M * 1.0 + X * .42) * du[:, None]; mix[:int(.01 * SR)] *= np.linspace(0, 1, int(.01 * SR))[:, None]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), "mix.wav"], input=mix.astype(np.float32).tobytes(), check=True); r = subprocess.run(["ffmpeg", "-i", "mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; print("\n".join(x for x in r[r.rindex("Summary"):].split("\n") if "I:" in x or "Peak" in x)); rm = lambda a: round(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9), 1)
for w, at in LN: i = int(at * SR); j = i + int((w[-1][2] - w[0][1]) * SR); print(w[0][0], w[-1][0], at, "voice", rm(V[i:j] / ref * .13), "fx", rm(X[i:j] * .42 * du[i:j, None]))
