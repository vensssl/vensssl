"""Narration, effects and music of the lemon film; every effect and every note is synthesised here.
python mix.py -> mix.wav (full film), mix_yt.wav (short cut: same voice and effects re-cut in the silences, music played straight through)"""
import json, os, re, ast, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 48000; rs = np.random.RandomState(7); CUT = ast.literal_eval(re.search(r"^CUT = (\[.*\])", open("../film/shots.py").read(), re.M).group(1)); C = {n: a for n, a, _ in CUT}; E_ = {n: b for n, _, b in CUT}; D = CUT[-1][2]; N = int(SR * D); fr = lambda t: np.ceil(t * 24 - 1e-6) / 24
YT = [(0, fr(E_["glass"])), (fr(C["rub"]), fr(E_["cctv"])), (fr(C["show"]), fr(E_["juice"]))]
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def fade(b, i=.005, o=.03):
    b = b.copy(); i, o = int(i * SR), min(len(b), int(o * SR)); r = (slice(None), None) if b.ndim == 2 else slice(None)
    if i: b[:i] *= np.linspace(0, 1, i)[r]
    if o: b[len(b) - o:] *= np.linspace(1, 0, o)[r]
    return b
def put(bus, a, t, g=1., pan=0.):
    if a.ndim == 1: a = np.stack([a * np.cos((pan + 1) * np.pi / 4), a * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    i = int(t * SR); a = a[: max(0, len(bus) - i)]; bus[i:i + len(a)] += a * g
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a / SR * 2, b / SR * 2], "band", output="sos"), x, axis=0); lp = lambda x, a: sosfilt(butter(2, a / SR * 2, output="sos"), x, axis=0); hp = lambda x, a: sosfilt(butter(2, a / SR * 2, "high", output="sos"), x, axis=0)
T = lambda d: np.arange(int(d * SR)) / SR; cv = lambda t, *k: np.interp(t, [a for a, _ in k], [b for _, b in k]); wn = lambda t: rs.normal(0, 1, len(t)); sw = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)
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

def squish(d=.24, g=1.): t = T(d); w = np.interp(t, np.linspace(0, d, int(d * 60) + 2), rs.uniform(0, 1, int(d * 60) + 2)); return (bp(wn(t), 300, 1400) * (.4 + w) + sw(300 + 500 * w) * w * .25) * np.sin(np.pi * t / d) ** .8 * g
def drip(f=1150, g=1.): t = T(.22); return sw(f * (1 + 1.1 * np.exp(-t * 60) * -.45 + .55 * np.clip(t / .05, 0, 1))) * np.exp(-t * 34) * np.clip(t / .002, 0, 1) * g
def yelp(d=.20): t = T(d); f = cv(t, (0, 420), (.05, 760), (d, 520)); s = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h for h in range(1, 9)); return fade(bp(s, 500, 1500) + .5 * bp(s, 2200, 3200), .008, .06) * np.sin(np.pi * t / d) ** .5
def brass(ms, d, g=1.):
    """Heroic brass, no samples: detuned saws whose filter opens with the breath."""
    t = T(d); out = np.zeros((len(t), 2)); e = np.interp(t, [0, .05, .16, d - .10, d], [0, 1, .78, .72, 0])
    for m in ms:
        for k in range(4):
            f = 440 * 2 ** ((m - 69) / 12) * (1 + (k - 1.5) * .0028) * (1 + .004 * np.sin(2 * np.pi * 5.2 * t + k) * np.clip((t - .25) / .3, 0, 1)); s = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR + k * h) / h * np.clip(e * 9 - h * .55, 0, 1) for h in range(1, 13)); q = (k - 1.5) * .4; out += np.stack([s * np.cos((q + 1) * np.pi / 4), s * np.sin((q + 1) * np.pi / 4)], 1)
    return room(out * e[:, None], .30, 1.4, 3.2) * g / len(ms) ** .6
def timp(m, d=.9): t = T(d); f = 440 * 2 ** ((m - 69) / 12); return (np.sin(2 * np.pi * f * t * (1 + .02 * np.exp(-t * 20))) * np.exp(-t * 4.5) + .4 * np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-t * 7) + bp(wn(t), 80, 500) * np.exp(-t * 40) * .5)
def siren(d): t = T(d); f = 620 + 480 * (np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7); s = sw(f) + .4 * sw(f * 2) + .2 * sw(f * 3); return fade(np.tanh(s * 1.4), .01, .08)
def knock(): t = T(.20); return (np.sin(2 * np.pi * 165 * t) * np.exp(-t * 38) + bp(wn(t), 300, 1800) * np.exp(-t * 90) * .9)
def chuff(d=.20): t = T(d); return bp(wn(t), 180, 2600) * np.exp(-t * 15) * np.clip(t / .008, 0, 1)
def steamwhistle(d): t = T(d); e = np.interp(t, [0, .06, d - .2, d], [0, 1, .9, 0]); f = 1 + .012 * np.exp(-t * 9) * -1; return (sum(np.sin(2 * np.pi * q * f * t + i) / (1 + i * .4) for i, q in enumerate((587, 698, 880, 1175))) + bp(wn(t), 900, 5000) * .8) * e
V = np.zeros((N, 2), np.float32); v = load("voice.wav"); V[:min(N, len(v))] = v[:N]; words = json.load(open("words.json")); X = np.zeros((N, 2), np.float32); ON = lambda w, k=0: [x["s"] for x in words if x["t"].strip(".,?:") == w][k]
# 1 drip, squeaky wave, whoosh back, and then nothing at all
w = C["hook"]; put(X, air(2.0, 1), 0, .9); put(X, room(drip(1250), .5, .7, 6), .06, .55, -.1); put(X, room(drip(1050), .5, .7, 6), 1.02, .45, .1)
for i in range(8): put(X, squeak(.15, (1150, 930)[i % 2] * (1 + .03 * (i % 3)), 1.), .33 + i * .213, .30, (-.25, .1)[i % 2])
put(X, whoosh(.80), 1.86, 1.0); put(X, step(90, 1800), 2.60, .25); put(X, room(drip(980), .9, 1.4, 3.5), 3.30, .42, .2)
# 2 squeeze, spray, yelp
w = C["squirt"]; put(X, whoosh(.24), w - .03, .9); [put(X, squish(.26), w + .26 + i * .385, .95, -.2) for i in range(3)]
for i in range(22): put(X, bp(wn(T(.03)), 1200, 6000) * np.exp(-T(.03) * 160), w + .34 + i * .046 + rs.uniform(0, .02), .20 * rs.uniform(.5, 1.2), rs.uniform(-.5, .2))
put(X, squeak(.10, 1700, 1.), w + .52, .12, .3); put(X, splat()[: int(.2 * SR)], w + .69, .35, .4); put(X, yelp(), w + .75, .55, .4); w = C["glass"]; put(X, squeak(.38, 520, .7), w + .10, .10, -.1); put(X, clink(1.7, .25), w + .56, .07); put(X, air(.72, 5), w, .7)
# 3 snow at the window, bristles, the writing fades, the bulb
w = C["ink"]; put(X, fade(lp(rs.normal(0, 1, (int(4.2 * SR), 2)), 420) * (.6 + .4 * np.sin(2 * np.pi * .23 * T(4.2)))[:, None], .3, .4), w, .24); [put(X, bp(wn(T(d_)), 1500, 5200) * np.sin(np.pi * T(d_) / d_) ** .7, w + 1.62 + s_, .30, -.2 + s_ * .3) for s_, d_ in ((.0, .13), (.15, .09), (.26, .14), (.43, .13), (.70, .34), (1.08, .22), (1.30, .20))]; put(X, clink(2.4, .3), w + 3.30, .05, .5)
for i in range(16): put(X, np.sin(2 * np.pi * (2200 + 130 * i) * T(.16)) * np.exp(-T(.16) * 26), w + 2.30 + i * .105, .020, -.4 + i * .05)
w = C["bulb"]; put(X, rustle(.35), w + .05, .5, .2); put(X, squish(.10), w + .85, .3, -.3); put(X, rustle(.2), w + 1.0, .25, .2); w = C["toast"]; put(X, ring([1320, 2650, 4100], [5, 8, 12], .9, .5), w + .48, .16, .3); w = C["lamp"] + .10; put(X, click(1.6), w, 1.0); put(X, ring([1760, 2640, 3520], [4, 5, 7], 1., .5), w + .02, .20); t = T(.80); put(X, fade(np.sin(2 * np.pi * 120 * t) + .4 * np.sin(2 * np.pi * 240 * t), .02, .1), w, .035)
# 4 squish, clunk, flash
w = C["rub"]; [put(X, squish(.30), w + .20 + i * .286, .50 if not 5 <= i <= 6 else .85, -.2) for i in range(7)]; w = C["pola"]; put(X, whoosh(.26), w + .02, .5, .2); put(X, thud(150, .22, .8), w + .28, .55, .3); put(X, click(1.4), w + .30, .9, .3); put(X, clink(.62, .2), w + .31, .20, .3); w = C["flash"] + .09; put(X, click(2.), w - .02, 1., .2); put(X, bp(wn(T(.28)), 500, 9000) * np.exp(-T(.28) * 22), w, 1.0); put(X, thud(85, .3, .4), w, .5); put(X, sw(cv(T(.62), (0, 1800), (.62, 7200))) * np.exp(-T(.62) * 2.2), w + .06, .022); t = T(.42); put(X, fade(bp(np.sign(sw(cv(t, (0, 88), (.42, 104)))) + .4 * wn(t), 200, 2600), .02, .04), w + .36, .20, .2)
# 5 the photograph: no music, one bead of juice
w = C["photo"]; put(X, rustle(.16), w + .05, .18); put(X, air(1.46, 8), w, .35); put(X, room(drip(1350), .7, 1.1, 4), w + 1.40, .16, -.2)
# 6 doors, slow boots; a slip of paper; the hum of the camera
w = C["walk"]; put(X, creak(.45, 46, 80), w + .02, .40, .1); put(X, room(thud(58, .8, .9), .5, 1.2, 4), w + .03, .85); put(X, fade(lp(rs.normal(0, 1, (int(1.48 * SR), 2)), 520), .02, .25), w, .34); [put(X, room(step(60, 1000, .25), .6, 1.0, 4), w + .20 + i * .55, .70, (-.2, .2)[i % 2]) for i in range(3)]; w = C["note"]; put(X, scrape(.22), w + .03, .16, -.2); put(X, rustle(.18), w + .08, .35); put(X, squeak(.07, 420, .5), w + .66, .10); w = C["cctv"]; d = E_["cctv"] - w; t = T(d); put(X, fade((np.sin(2 * np.pi * 60 * t) + .5 * np.sin(2 * np.pi * 120 * t) + .3 * np.sin(2 * np.pi * 180 * t)) * .13 + bp(wn(t), 2500, 7000) * .045, .005, .02), w, .70); put(X, crackle(.10), w, .8); put(X, fade(bp(np.sign(np.sin(2 * np.pi * 210 * T(.5))) * .5 + wn(T(.5)) * .3, 300, 1800), .05, .1), w + .1, .05); [put(X, bp(wn(T(.14)), 1400, 5200) * np.sin(np.pi * T(.14) / .14) ** 2, w + .56 + i * .263, .22, -.3) for i in range(3)]; put(X, squeak(.09, 1500, .8), w + 1.24, .12)
# 7 chewing, torch, siren, hand
w = C["sand"]; put(X, fade(lp(rs.normal(0, 1, (int(2.24 * SR), 2)), 380), .02, .02), w, .26); [put(X, (bp(wn(T(.10)), 900, 5200) * np.exp(-T(.10) * 30) * np.interp(T(.10), np.linspace(0, .1, 12), rs.uniform(0, 1, 12))), w + .03 + i * .385, .55, -.1) for i in range(2)]; put(X, click(1.3), w + .76, .9, -.6); put(X, room(siren(.42), .4, 1.0, 4), w + 1.02, .22, .6); put(X, room(siren(.36), .4, 1.0, 4), w + 1.70, .13, .6); put(X, whoosh(.22), w + 1.10, .35, .5); put(X, thud(72, .4, .6), w + 1.33, 1.1, .2); put(X, rustle(.15), w + 1.33, .3, .2)
# 8 calendar, lemons
w = C["sofa"]; put(X, air(2.2, 4), w, .6)
for i in range(8): a_ = w + .10 + i * .245; [put(X, bp(wn(T(.05)), 900, 5200) * np.exp(-T(.05) * 60), a_ + j * .052, .34 - .05 * j, .6 - .2 * j) for j in range(5)]
for i in range(16): put(X, thud(150 + 20 * (i % 4), .10, .5), w + .10 + i * .115, .16, rs.uniform(-.7, .7))
[put(X, squish(.22), w + .05 + i * .25, .20) for i in range(8)]
# 9 the jingle in a tiny loudspeaker, a siren coming closer, three knocks
w = C["tv"]; J = np.zeros((int(2.2 * SR), 2)); tone = lambda m, d: fade(np.sign(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * T(d))) * .35 + np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * T(d)), .004, .05) * np.exp(-T(d) * 2.4)
for o_, m, d_ in ((0, 67, .16), (.14, 67, .10), (.24, 72, .22), (.44, 74, .16), (.58, 79, .62), (.58, 71, .62), (1.16, 74, .12), (1.27, 76, .12), (1.38, 79, .60), (1.38, 72, .60)): put(J, tone(m, d_), o_, .5)
for i in range(18): put(J, bp(wn(T(.03)), 2500, 5000) * np.exp(-T(.03) * 150), i * .115, .35)
put(X, fade(np.tanh(bp(J, 450, 3300) * 1.5), .005, .3), w + .02, .42, 0); put(X, crackle(.12), w, .3); t = T(2.2); f = 700 + 260 * np.sin(2 * np.pi * .62 * t - 1.2); put(X, lp((sw(f) + .3 * sw(2 * f)) * np.interp(t, [0, .8, 1.7, 2.2], [0, .3, 1, .9]), 1300), w + 1.90, .085, .5); [put(X, room(knock(), .5, .7, 6), w + 3.52 + i * .155, 1.15, .6) for i in range(3)]
# 10 the interview room
w = C["show"]; d = E_["show"] - w; t = T(d); put(X, fade((np.sin(2 * np.pi * 60 * t) + .5 * np.sin(2 * np.pi * 120 * t)) * .10 + bp(wn(t), 2800, 7000) * .030, .01, .4), w, .50); put(X, click(1.1), w + .03, .5, -.5); put(X, clink(2.1, .25), w + 1.05, .10, .5); [put(X, bp(wn(T(.05)), 2200, 6500) * np.exp(-T(.05) * 50), w + .30 + i * .085, .07, -.5) for i in range(11)]; put(X, squeak(.34, 260, 1.)[::-1], w + 1.44, .20); put(X, lp(sw(cv(T(.55), (0, 300), (.55, 95))) * np.exp(-T(.55) * 3), 900), w + 1.42, .30)
# 11 silence, one drip
put(X, room(drip(1080), 1.0, 1.6, 3.2), C["juice"] + 1.86, .85)
# 12 steam, lever, points, bottle
w = C["train"]; put(X, steamwhistle(.62), w + .02, .10, .4); t0 = 0.
for i in range(34):
    a_ = i * .128; k = np.interp(a_, [0, 2.6, 3.4, 4.4], [.16, .75, 1.0, .75]); put(X, chuff(), w + a_, k * (1. if i % 4 == 0 else .62) * .62, np.interp(a_, [0, 3, 4.4], [.2, .45, .95]))
t = T(4.38); put(X, fade(lp(rs.normal(0, 1, (len(t), 2)), 170) * np.interp(t, [0, 2.4, 3.5, 4.38], [.15, .8, 1.2, 1.])[:, None], .02, .05), w, .55, 0); put(X, creak(.24, 60, 130), w + 1.02, .45, .1); put(X, thud(95, .35, 1.1), w + 1.29, .95, .1); put(X, clink(.55, .6), w + 1.30, .42, .1); put(X, clink(.42, .5), w + 1.44, .28, .5); [put(X, thud(110, .14, .9), w + 2.55 + i * .155 + (i // 2) * .16, .34, .6) for i in range(8)]; put(X, clink(1.35, .5), w + 2.96, .34, -.5); put(X, clink(1.6, .3), w + 3.05, .16, -.5); [put(X, bird(i + 3), w + .5 + i * 1.7, .05, -.6) for i in range(2)]
# ---------------- music: plucked bass, brushes, muted vibes, tiptoeing in a minor key
BPM = 118.; B = 60 / BPM; note = lambda m: 440 * 2 ** ((m - 69) / 12)
def bass(m, d=.42, g=1.): t = T(d + .1); f = note(m); y = sum(np.sin(2 * np.pi * f * h * t * (1 + .0004 * h * h)) * np.exp(-t * (3.2 + 2.1 * h)) / h ** .9 for h in range(1, 9)); return fade((lp(y, 1500) + bp(wn(t), 700, 2500) * np.exp(-t * 130) * .30) * np.clip((d + .1 - t) / .08, 0, 1), .002, .02) * g
def vibe(m, d=.7, g=1.): t = T(d); f = note(m); return fade((np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 14)) * (1 + .2 * np.sin(2 * np.pi * 5.5 * t)), .003, .05) * g
def snap(): t = T(.16); return (bp(wn(t), 1400, 3000) * np.exp(-t * 60) + np.roll(bp(wn(t), 1700, 2600) * np.exp(-t * 90), 260) * .8)
def brush(): t = T(.09); return hp(wn(t), 5000) * np.exp(-t * 48) * .5
def pizz(m, d=.3): t = T(d); f = note(m); return fade(sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (9 + 5 * h)) / h for h in range(1, 7)), .002, .02)
LINE = [(0, 38), (1, 41), (1.5, 43), (2, 44), (2.5, 45), (3.5, 36), (4, 38), (5, 41), (5.5, 40), (6, 39), (6.5, 38), (7.5, 37)]; TOP = [(2.75, 65), (3, 68), (6.75, 64), (7, 62)]; TOP2 = [(.75, 74), (1.0, 77), (2.75, 69), (3, 68), (4.75, 74), (5, 73), (6.75, 65), (7, 62)]
def groove(M, t0, t1, g=1., full=1, at=0., top=TOP):
    """at: where in the eight-beat phrase this stretch begins, so the tune never restarts."""
    q0 = int(at // 8) * 8 - at
    while t0 + q0 * B < t1:
        for o, m in LINE:
            u = t0 + (q0 + o) * B
            if t0 - .01 <= u < t1 - .05: put(M, bass(m), u, .50 * g)
        for b_ in range(8):
            u = t0 + (q0 + b_) * B
            if b_ % 2 and t0 - .01 <= u < t1 - .05: put(M, room(snap(), .4, .4), u, .20 * g, .3)
            if full: [put(M, brush(), u + h * B, .10 * g, -.4) for h in (0, .66) if t0 - .01 <= u + h * B < t1 - .05]
        if full: [(put(M, vibe(m), t0 + (q0 + o) * B, .10 * g, .4), put(M, pizz(m - 12), t0 + (q0 + o) * B, .14 * g, -.3)) for o, m in top if t0 - .01 <= t0 + (q0 + o) * B < t1 - .1]
        q0 += 8
def fanfare(M, t0, t1, g=1.):
    """Slow-motion heroes: an original brass call over timpani, cut dead when the camera takes over."""
    for o, d, ms in ((0, .26, (50, 57, 62)), (.27, .14, (50, 57, 62)), (.42, .62, (50, 62, 66, 69)), (1.06, .30, (55, 62, 67, 71)), (1.38, 1.10, (57, 64, 69, 73, 76))):
        if t0 + o < t1: put(M, fade(brass(ms, min(d, t1 - t0 - o)), 0, .02), t0 + o, .34 * g)
    [put(M, timp(m), t0 + o, .42 * g) for o, m in ((0, 38), (.42, 38), (1.06, 43), (1.38, 45), (1.62, 45), (1.86, 45)) if t0 + o < t1 - .1]
def music(L, S):
    """S: {shot: (start, end)} on the output timeline."""
    M = np.zeros((int(L * SR), 2), np.float32); a = lambda n: S[n][0]; b = lambda n: S[n][1]; groove(M, 0, 1.95, .85); p = 1.95 / B
    if "ink" in S: groove(M, a("squirt"), b("flash") - .72, .80, 1, 0, TOP2); [put(M, vibe(m, 1.1), a("lamp") + .12 + i * .05, .22, .3) for i, m in enumerate((74, 78, 81, 86))]
    else: groove(M, a("squirt"), b("flash") - .72, .80, 1, 0, TOP2)
    fanfare(M, a("walk") + .02, a("cctv"), 1.)
    if "sand" in S: groove(M, a("sand"), a("sand") + .74, .7, 0); groove(M, a("sofa") + .02, b("sofa") - .02, 1.0, 1, 0, TOP2); [put(M, bass(m, .9), a("tv") + 1.90 + i * 2 * B, .42) for i, m in enumerate((38, 37))]
    [put(M, bass(m, .8), a("show") + .02 + i * B, .50 - .06 * i) for i, m in enumerate((38, 37, 36))]; [put(M, pizz(m, .4), a("show") + 1.46 + i * .11, .22) for i, m in enumerate((65, 62, 58, 53))]
    if "train" in S: groove(M, a("train") + .02, b("train") - .40, .85, 1, 0, TOP2); [put(M, vibe(m, .5), b("train") - .24, .22) for m in (62, 65, 69)]; put(M, bass(38, .3), b("train") - .24, .6)
    return M
def build(name, seg):
    P = [slice(int(a * SR), int(b * SR)) for a, b in seg]; g = lambda Z: np.concatenate([fade(Z[s], .006 if s.start else 0, .010) for s in P]); v, x = g(V), g(X); L = len(v) / SR; S = {}; o = 0
    for a, b in seg:
        for n, c, d in CUT:
            if a - .05 <= c < b - .05: S[n] = (c - a + o, min(d, b) - a + o)
        o += b - a
    m = music(L, S)[: len(v)]; m = np.pad(m, ((0, len(v) - len(m)), (0, 0)))
    for q in ("photo", "juice"): s0, s1 = int(S[q][0] * SR), int(S[q][1] * SR); k = int(.05 * SR); m[max(0, s0 - k):s0] *= np.linspace(1, 0, min(k, s0))[:, None]; m[s0:s1] = 0
    s0, s1 = int(2.62 * SR), int(S["squirt"][0] * SR); m[s0:s1] = 0
    e = np.abs(v).max(1); k = int(.18 * SR); e = np.convolve((e > .02).astype(np.float32), np.ones(k) / k, "same"); du = np.clip(e * 2, 0, 1)[:, None]; ref = np.sqrt((V[np.abs(V[:, 0]) > .01] ** 2).mean()); vb, xb, mb = v / ref * .13, x * .30 * (1 - .40 * du), m * .19 * (1 - .52 * du); mix = vb + xb + mb; mix[-int(.04 * SR):] *= np.linspace(1, 0, int(.04 * SR))[:, None]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), name], input=mix.astype(np.float32).tobytes(), check=True); r = subprocess.run(["ffmpeg", "-i", name, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; print(name, round(L, 2), "s", " ".join(x.strip() for x in r[r.rindex("Summary"):].split("\n") if "I:" in x or "Peak:" in x)); rm = lambda a: round(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9), 1)
    for n, (a, b) in S.items(): s = slice(int(a * SR), int(b * SR)); print(f"  {n:7s} {a:6.2f}  voice {rm(vb[s]):6} fx {rm(xb[s]):6} music {rm(mb[s]):6}")
if __name__ == "__main__": build("mix.wav", [(0, D)]); build("mix_yt.wav", YT)
