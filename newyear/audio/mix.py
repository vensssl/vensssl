"""Everything you hear except the voice is synthesised here.  Music: "Jingle Bells" (James Pierpont, 1857, public domain) in an original arrangement; it stops dead when the spark reaches the whale and comes back in full on the boom.
python mix.py -> mix.wav"""
import json, os, re, ast, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 48000; rs = np.random.RandomState(7); CUT = ast.literal_eval(re.search(r"^CUT = (\[.*\])", open("../film/shots.py").read(), re.M).group(1)); C = {n: a for n, a, _ in CUT}; D = CUT[-1][2]; N = int(SR * D); SPARK = C["whale"] + .02; BOOM = C["boom"]
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a / SR * 2, b / SR * 2], "band", output="sos"), x, axis=0); lp = lambda x, a: sosfilt(butter(2, a / SR * 2, output="sos"), x, axis=0); hp = lambda x, a: sosfilt(butter(2, a / SR * 2, "high", output="sos"), x, axis=0)
T = lambda d: np.arange(int(d * SR)) / SR; wn = lambda t: rs.normal(0, 1, len(t))
def put(bus, a, t, g=1., pan=0.):
    if t < 0: a = a[int(-t * SR):]; t = 0
    if a.ndim == 1: a = np.stack([a * np.cos((pan + 1) * np.pi / 4), a * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    i = int(t * SR); a = a[:max(0, len(bus) - i)]; bus[i:i + len(a)] += a * g
def fade(b, i=.004, o=.03): b = b.copy(); i, o = int(i * SR), min(len(b), int(o * SR)); b[:i] *= np.linspace(0, 1, i); b[len(b) - o:] *= np.linspace(1, 0, o); return b
F = lambda m: 440 * 2 ** ((m - 69) / 12)
# ---------------- instruments
def bell(m, d=.9, v=1.): t = T(d); f = F(m); return v * sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * q) for k, a, q in ((1, 1, 5), (2.0, .5, 7), (3.01, .34, 9), (5.4, .20, 14), (8.2, .10, 22))) * .30
def pluck(m, d=.35, v=1.): t = T(d); f = F(m); x = sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.5 * np.exp(-t * (7 + 3 * k)) for k in range(1, 9)); return fade(x * v * .33)
def brass(m, d, v=1.): t = T(d); f = F(m) * (1 + .004 * np.sin(2 * np.pi * 5.3 * t) * np.clip(t * 3, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; b = np.clip(t / .05, 0, 1) * np.exp(-t * .5); x = sum(np.sin(k * ph) / k ** (1.1 + .5 * (1 - b)) for k in range(1, 12)); return fade(x * v * .20, .012, .06)
def strings(m, d, v=1.): t = T(d); return fade(lp(sum(np.sin(2 * np.pi * F(m) * dt * k * t + dt * 90 + k) / k for dt in (.997, 1., 1.0035) for k in range(1, 9)), 3800) * v * .09, .06, .12)
def bass(m, d=.32, v=1.): t = T(d); f = F(m); return fade((np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) + .22 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 5) * v * .5)
def sleigh(v=1.): t = T(.26); x = sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((4210, 5130, 6080, 7340, 8620, 9870))) / 6; return (x * (.55 + .45 * np.sin(2 * np.pi * 62 * t)) * .6 + bp(wn(t), 5200, 12000) * .35) * np.exp(-t * 17) * v
def kick(): t = T(.3); return np.sin(2 * np.pi * (46 * t + 5 * (1 - np.exp(-t * 34)))) * np.exp(-t * 11)
def snare(): t = T(.2); return bp(wn(t), 900, 8500) * np.exp(-t * 24) * .8 + np.sin(2 * np.pi * 196 * t) * np.exp(-t * 30) * .5
def crash(d=2.2): t = T(d); return hp(wn(t), 3500) * np.exp(-t * 2.2) * .5
# ---------------- the tune.  (note, beats)
CH = [(76, 1), (76, 1), (76, 2), (76, 1), (76, 1), (76, 2), (76, 1), (79, 1), (72, 1.5), (74, .5), (76, 4), (77, 1), (77, 1), (77, 1.5), (77, .5), (77, 1), (76, 1), (76, 1), (76, .5), (76, .5), (76, 1), (74, 1), (74, 1), (76, 1), (74, 2), (79, 2)]
CR = [(48, (60, 64, 67), 4), (48, (60, 64, 67), 4), (48, (60, 64, 67), 4), (48, (60, 64, 67), 4), (53, (60, 65, 69), 4), (48, (60, 64, 67), 4), (50, (62, 66, 69), 4), (43, (59, 62, 67), 4)]
FINC = [(79, 1), (79, 1), (77, 1), (74, 1), (72, 3)]
def band(bus, t0, beats, bpm, full, tr=0, start=0):
    b = 60 / bpm; p = 0.
    for m, l in CH:
        if start <= p < start + beats:
            t = t0 + (p - start) * b; put(bus, bell(m + 12 + tr, .9), t, .62, .15); put(bus, pluck(m + tr, .4), t, .50, -.2)
            if full: put(bus, brass(m + tr, l * b * .92), t, .62, -.1); put(bus, brass(m - 12 + tr, l * b * .92), t, .34, .2); put(bus, strings(m + 12 + tr, l * b), t, .8, .3)
        p += l
    p = 0.
    for r, ch, l in CR:
        for k in range(l):
            q = p + k
            if not start <= q < start + beats: continue
            t = t0 + (q - start) * b; put(bus, bass((r if k % 2 == 0 else r + (7 if r < 50 else -5)) - 0 + tr, .30), t, .62 if full else .45)
            for m in ch: put(bus, pluck(m + tr, .22, .8), t + b / 2, .26, (m % 5 - 2) * .2)
            if full: put(bus, kick(), t, .75 if k % 2 == 0 else .35); put(bus, snare(), t, .34 if k % 2 else 0); [put(bus, strings(m + tr, b), t, .55, (m % 3 - 1) * .5) for m in ch]
            elif k % 2: put(bus, snare(), t, .09)
            for h in (0, .5): put(bus, sleigh(1. if h == 0 else .6), t + h * b, .30 if full else .24, .35)
            put(bus, sleigh(.4), t + .75 * b, .16, -.35)
        p += l
mus = np.zeros((N, 2)); BPM = 16 / (SPARK - 0) * 60 * 1.0; BPM = 16 * 60 / SPARK if 16 * 60 / SPARK > 150 else 32 * 60 / SPARK; nb = round(SPARK * BPM / 60); band(mus, 0., nb, BPM, False)
k = int(SPARK * SR); mus[k:] = 0; r_ = int(.012 * SR); mus[k - r_:k] *= np.linspace(1, 0, r_)[:, None]
b5 = 60 / 200.; nf = int((D - BOOM - .95) / b5); band(mus, BOOM, nf, 200., True, 2); te = BOOM + nf * b5; [put(mus, brass(m, 1.5), te, .5, p) for m, p in ((74, -.2), (78, .1), (81, .3), (62, 0))]; [put(mus, bell(m, 1.6), te, .7, .2) for m in (86, 90, 93)]; put(mus, bass(38, 1.2), te, .8); put(mus, kick(), te, 1.); put(mus, crash(2.), te, .35); put(mus, crash(2.6), BOOM, .45)
# ---------------- effects
fx = np.zeros((N, 2)); P, L_, W_ = C["plane"], C["lever"], C["whale"]
t = T(1.05); e = np.interp(t, (0, .1, .6, .92, 1.05), (.75, .8, .7, .55, 0)); x = bp(wn(t), 220, 1500) * .7 + bp(wn(t), 1500, 5200) * .35; put(fx, x * e * (1 + .25 * np.sin(2 * np.pi * 27 * t)), P, .50); t = T(.95); eng = np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(t, (0, .95), (66, 24))) / SR)); put(fx, lp(eng, 420) * np.interp(t, (0, .7, .95), (.9, .5, 0)), P, .36)
t = T(.5); put(fx, np.sin(2 * np.pi * np.interp(t, (0, .5), (1450, 1120)) * t) * np.exp(-((t - .2) / .12) ** 2) * .5 + bp(wn(t), 900, 2600) * np.exp(-((t - .2) / .14) ** 2), P + .55, .10); t = T(.45); put(fx, np.sin(2 * np.pi * 64 * t) * np.exp(-t * 11) + bp(wn(t), 150, 900) * np.exp(-t * 20) * .5, P + .92, .55)
t = T(.10); put(fx, np.sin(2 * np.pi * 900 * t * (1 + t * 4)) * np.exp(-t * 45), P + 1.62, .35)   # the hat's elastic
def crunch(d=.16, g=1.): t = T(d); e = np.interp(t, np.linspace(0, d, 14), rs.uniform(.2, 1, 14)) * np.exp(-t * 15); return (bp(wn(t), 700, 3600) * .8 + bp(wn(t), 200, 700) * .7) * e * g
K = C["ken"]; [put(fx, crunch(.2), K + q, g, p) for q, g, p in ((.05, .45, -.1), (.42, .35, .1), (.72, .5, 0), (.98, .55, .1), (1.30, .8, 0))]; t = T(.4); put(fx, np.sin(2 * np.pi * 58 * t) * np.exp(-t * 12), K + 1.30, .5)
[put(fx, crunch(.09), C["cake"] + .15 + i * .29, .30, (-1) ** i * .4) for i in range(7)]; put(fx, bell(100, .5), C["cake"] + 1.28, .30)
def clank(): t = T(.7); return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t * q) for i, (f, q) in enumerate(((310, 9), (742, 11), (1190, 14), (1830, 18), (2710, 24)))) * .25 + bp(wn(t), 400, 5000) * np.exp(-t * 60) * 1.2
t = T(.34); put(fx, bp(wn(t), 300, 1200) * (.4 + .6 * (np.sin(2 * np.pi * 38 * t) > .5)) * .5, L_ + .22, .30); put(fx, clank(), L_ + .56, .85, -.2)
[put(fx, bell(72 + n, .7), L_ + .60 + i * .045, .26, -.6 + i * .08) for i, n in enumerate((0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26, 28, 31, 36))]   # the lights climb the tree
a, b = L_ + .98, SPARK; t = T(b - a); h = hp(wn(t), 2600) * .55 + bp(wn(t), 1200, 4000) * .3; cr = (rs.uniform(0, 1, len(t)) > .9985) * rs.uniform(-1, 1, len(t)); h = h * np.interp(t, (0, .1, b - a), (.2, .7, 1.)) + bp(cr, 1500, 8000) * 7; pan = np.interp(t, (0, b - a), (-.5, .5)); put(fx, np.stack([h * np.cos((pan + 1) * np.pi / 4), h * np.sin((pan + 1) * np.pi / 4)], 1), a, .30)
t = T(.16); put(fx, hp(wn(t), 2500) * np.exp(-t * 34), SPARK, .18)   # the spark goes out
[put(fx, crunch(.07), W_ + q, .10, p) for q, p in ((.22, -.5), (.36, .5))]; t = T(.26); put(fx, (np.sin(2 * np.pi * np.cumsum(np.interp(t, (0, .26), (190, 330))) / SR) * .6) * np.sin(np.pi * t / .26), W_ + .66, .16)   # the whale smiles
def boom(d=2.4, f=44): t = T(d); return np.sin(2 * np.pi * (f * t + 6 * (1 - np.exp(-t * 18)))) * np.exp(-t * 3.1) * 1.1 + lp(wn(t), 260) * np.exp(-t * 3.6) * 1.6 + bp(wn(t), 300, 2600) * np.exp(-t * 15) * .7
def crackle(d=1.1): t = T(d); return bp((rs.uniform(0, 1, len(t)) > .9988) * rs.uniform(-1, 1, len(t)), 1800, 9000) * 6 * np.interp(t, (0, .15, d), (0, 1, 0))
def whistle(d=.32): t = T(d); return np.sin(2 * np.pi * np.cumsum(np.interp(t, (0, d), (900, 2300))) / SR) * np.sin(np.pi * t / d) * .5 + bp(wn(t), 1500, 6000) * .2 * np.sin(np.pi * t / d)
B = ast.literal_eval("[" + ", ".join(re.findall(r"\((\d?\.\d+), (-?\d*\.?\d+), \d+", re.search(r"^BURST = (\[.*\])", open("../film/shots.py").read(), re.M).group(1)).__iter__().__next__() and ["(%s, %s)" % q for q in re.findall(r"\((\d?\.\d+), (-?\d*\.?\d+), \d+", re.search(r"^BURST = (\[.*\])", open("../film/shots.py").read(), re.M).group(1))]) + "]")
B += [(q + 2.85 * k, x) for k in (1, 2, 3) for q, x in B if q + 2.85 * k < D - BOOM - .3]
put(fx, boom(2.8, 38), BOOM, 1.15)
for i, (q, x) in enumerate(B): put(fx, boom(1.5, 46 + (i * 7) % 22), BOOM + q, (.50 if i else .3) * (1 if q < 2.6 else .45), x / 14); put(fx, crackle(), BOOM + q + .22, .22, x / 12); q > .5 and put(fx, whistle(), BOOM + q - .30, .07, x / 12)
def cheer(d):
    """A crowd of invented voices: many detuned vowel sources, each with its own swell, plus clapping."""
    t = T(d); y = np.zeros((len(t), 2))
    for i in range(34): f0 = rs.choice((rs.uniform(120, 210), rs.uniform(230, 420))); dl = rs.uniform(0, .25); gl = f0 * (1 + .28 * np.exp(-((t - dl - .25) / .3) ** 2) + .02 * np.sin(2 * np.pi * rs.uniform(4, 7) * t + i)); ph = 2 * np.pi * np.cumsum(gl) / SR; s = sum(np.sin(k * ph) / k for k in range(1, 14)); s = bp(s, 620, 1250, 1) + .5 * bp(s, 2200, 3200, 1); e = np.clip((t - dl) / .12, 0, 1) * (.55 + .45 * np.sin(2 * np.pi * rs.uniform(.5, 1.3) * t + rs.uniform(0, 6)) ** 2); p = rs.uniform(-.9, .9); y += np.stack([s * e * np.cos((p + 1) * np.pi / 4), s * e * np.sin((p + 1) * np.pi / 4)], 1)
    n = bp(wn(t), 700, 3200)[:, None] * .8 * np.clip(t / .15, 0, 1)[:, None]; cl = np.zeros((len(t), 2)); [put(cl, bp(wn(T(.03)), 900, 4500) * np.exp(-T(.03) * 190), rs.uniform(.1, d - .1), rs.uniform(.3, .9), rs.uniform(-.9, .9)) for _ in range(int(d * 95))]; return y / 9 + n * .5 + cl * .8
ch_ = cheer(D - BOOM - .06); ch_ *= np.interp(T(D - BOOM - .06)[:len(ch_)], (0, 2.3, 2.9, 8.6, 9.0), (1, 1, .38, .38, 1.))[:, None]; put(fx, ch_, BOOM + .06, .34)
# ---------------- mix
imp = T(1.1); room = np.stack([wn(imp) * np.exp(-imp * 6.5), wn(imp) * np.exp(-imp * 6.5)], 1); room = lp(hp(room, 250), 6500); room /= np.sqrt((room ** 2).sum(0)); wet = lambda b, g: b + g * np.stack([fftconvolve(b[:, i], room[:, i])[:N] for i in (0, 1)], 1)
q0, q1 = int((SPARK + .03) * SR), int(BOOM * SR); m2, f2 = wet(mus, .16), wet(fx, .20); s_ = np.ones(N); s_[q0:q1] = np.linspace(1, .0, q1 - q0) ** 6; m2 *= s_[:, None]   # total silence: even the echo of the music dies
_, v = wavfile.read("voice.wav"); v = v.astype(float) / 32768; v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = hp(v, 75); v = v + .22 * bp(v, 2400, 6000); env = np.abs(v); w_ = int(.03 * SR); env = np.convolve(env, np.ones(w_) / w_, "same"); v = v / np.maximum(1, (env / .16) ** .45); v /= abs(v).max()
duck = np.convolve((env > .012).astype(float), np.ones(int(.14 * SR)) / int(.14 * SR), "same"); late = np.arange(N) > BOOM * SR; dk = 1 - np.clip(duck, 0, 1) * np.where(late, .58, .60); out = m2 * .30 * dk[:, None] + f2 * .42 * (1 - np.clip(duck, 0, 1) * np.where(late, .55, .28))[:, None] + v[:, None] * .80
def lufs(x): y = hp(x, 60); y = y + .55 * hp(y, 1700); B_ = int(.4 * SR); p = np.array([(y[i:i + B_] ** 2).mean(0).sum() for i in range(0, len(y) - B_, B_ // 4)]); g = p[p > 1e-7]; g = g[g > g.mean() * .1]; return -.691 + 10 * np.log10(g.mean())
g = 10 ** ((-14.5 - lufs(out)) / 20); out = out * g; out = np.tanh(out * 1.02) * .97 if abs(out).max() > .9 else out; fo = int(.18 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
wavfile.write("mix.wav", SR, (np.clip(out, -1, 1) * 32767).astype(np.int16)); print("beats", nb, "bpm", round(BPM, 1), "peak", round(abs(out).max(), 3), "lufs~", round(lufs(out), 1)); 
for n, a, b in [("before", SPARK - .5, SPARK - .05), ("silence", SPARK + .25, W_ + .6), ("boom", BOOM, BOOM + .5)]: print(n, round(20 * np.log10(np.sqrt((out[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9), 1), "dB")
