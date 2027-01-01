"""Voice, train and music of the baboon film; every effect and every note is synthesised here.
python mix.py -> mix.wav (full film), mix_yt.wav (short cut)"""
import json, os, re, ast, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); from fx import *
src = open("../film/shots.py").read(); TEMPO = 1.08; SRC = ast.literal_eval(re.search(r"^SRC = (\[.*\])", src, re.M).group(1)); f_ = [round(x / TEMPO * 24) / 24 for _, x in SRC]; C = {n: a for (n, _), a in zip(SRC, f_)}; E_ = {n: b for (n, _), b in zip(SRC, f_[1:])}; D = f_[-1]; N = int(SR * D); YT = [(0, E_["hook"]), (C["lady"], E_["stamp"])]
V = np.zeros((N, 2), np.float32); v = load("voice.wav"); V[:min(N, len(v))] = v[:N]; X = np.zeros((N, 2), np.float32); M = np.zeros((N, 2), np.float32)
def clank(k=1.): return room(ring([410 * k, 960 * k, 1710 * k, 2930 * k], [9, 11, 15, 22], .7, .55) + np.pad(thud(95 * k, .3, 1.1), (0, int(.7 * SR) - int(.3 * SR))), .25, .7, 6)
def hiss(d, a=.05, r=.3): t = T(d); return fade(bp(wn(t), 1500, 9500) * np.interp(t, [0, a, d - r, d], [0, 1, .7, 0]), .005, .05)
def whistle_(d): t = T(d); e = np.interp(t, [0, .05, .12, d - .22, d], [0, .8, 1, .92, 0]); g = 1 - .06 * np.exp(-t * 16) - .05 * np.clip((t - d + .2) / .2, 0, 1); return room((sum(sw(q * g * (1 + .002 * np.sin(2 * np.pi * 6 * t))) / (1 + .25 * i) for i, q in enumerate((494, 622, 740, 988))) * .8 + bp(wn(t), 700, 6000) * .55) * e, .35, 1.3, 3.2)
def chuffs(t0, t1, V0, V1=None, g0=.5, g1=.5, p0=0., p1=0.):
    """Four exhaust beats per turn of the 1.16 m drivers, with the clatter of wheels over joints."""
    V1 = V1 or V0; t = t0; k = 0
    while t < t1:
        q = (t - t0) / (t1 - t0); v_ = V0 + (V1 - V0) * q; g = g0 + (g1 - g0) * q; put(X, chuff(.17) + np.pad(thud(62, .16, .3), (0, int(.17 * SR) - int(.16 * SR))) * .7, t, g * (1. if k % 4 == 0 else .68), p0 + (p1 - p0) * q); t += 3.64 / v_ / 4; k += 1
    d = t1 - t0; r = fade(lp(rs.normal(0, 1, (int(d * SR), 2)), 190), .03, .08) * np.interp(T(d), [0, d], [g0, g1])[: int(d * SR), None]; put(X, r, t0, .85)
    for i in range(int(d * 5.2)): a = t0 + i / 5.2; [put(X, thud(118, .12, .9), a + o, .26 * (g0 + (g1 - g0) * (a - t0) / d), p1) for o in (0, .085)]
def birds(a, b, g=.05): [put(X, bird(int(a * 10) + i), a + .2 + i * 1.1, g, (-.6, .5)[i % 2]) for i in range(int((b - a) / 1.1))]
def steps(a, n, dt, f=90, g=.35, pan=0.): [put(X, room(step(f, 1700), .2, .4, 8), a + i * dt, g, pan) for i in range(n)]
W = json.load(open("words.json")); on = lambda w, k=0: [x["s"] for x in W if x["t"].strip(".,?:") == w][k]
# 1 the charge, the whip, the pull, the wall of iron
chuffs(0, 1.2, 7.6, 7.6, .8, 1.35); put(X, whistle_(.95), .02, .20, .1); put(X, whoosh(.34), 1.02, 1.5); put(X, creak(.2, 70, 150), 1.62, .5); put(X, clank(1.), 1.84, 1.0, -.2); put(X, clank(1.5), 1.95, .42, .5); chuffs(1.98, 4.0, 8.4, 8.4, .75, 1.25, -.6, .5); put(X, whoosh(1.0), 1.95, 1.1); put(X, hiss(1.8), 2.1, .16, .4)
# 2 morning
a = C["station"]; put(X, air(E_["station"] - a, 3), a, 1.1); birds(a, E_["station"], .07); put(X, creak(.7, 60, 90), a + 2.6, .22, .2); put(X, creak(.5, 80, 120), a + 4.1, .25, .2); [put(X, chuff(.3), a + .4 + i * .52, .10, -.5) for i in range(9)]; put(X, squeak(.5, 300, .5), a + 1.2, .05, -.3)
# 3 market
a = C["market"]; d = E_["market"] - a; [put(X, mutter(d, f, i), a, .13, p) for i, (f, p) in enumerate(((120, -.6), (170, .5), (210, -.2), (145, .8)))]; steps(a + .1, 5, .40, 70, .30); [put(X, squeak(.10, 900 + 90 * i, .6), a + .15 + i * .33, .07, .6) for i in range(4)]; [put(X, creak(.3, 50, 70), a + .3 + i * .7, .16, .1) for i in range(2)]
# 4 whistle, ear, lever, points, wheels
a = C["whis"]; put(X, whistle_(1.0), a + .10, .34); chuffs(a, E_["whis"], 7., 7., .7, 1.0, .5, -.3); put(X, hiss(.9), a + .1, .22); a = C["ear"]; birds(a, a + 1.2, .05); put(X, rustle(.08), a + .12, .22); a = C["pull"]; put(X, rustle(.2), a + .05, .22); put(X, creak(.18, 70, 150), a + .42, .55); put(X, clank(1.), a + .61, 1.1, -.1); a = C["roll"]; put(X, clank(1.6), a + .08, .9); chuffs(a + .05, E_["roll"], 6.4, 6.4, 1.0, 1.1); [put(X, clank(1.9), a + .25 + i * .17, .22, .3) for i in range(5)]
# 5-6 the compartment, the glasses, nothing at all
a = C["lady"]; d = E_["lady"] - a; r = fade(lp(rs.normal(0, 1, (int(d * SR), 2)), 240), .02, .02); put(X, r, a, .32); [put(X, lp(thud(105, .12, .8), 700), a + i * .36 + o, .20) for i in range(4) for o in (0, .09)]; put(X, click(.8), a + .80, .35); a = C["glass"]; put(X, rustle(.12), a, .15); put(X, air(1.8, 6), a, .7); put(X, creak(.6, 40, 60), a + .55, .16); a = C["moan"]; put(X, bp(wn(T(.28)), 700, 2600) * np.sin(np.pi * T(.28) / .28) ** 2, a + .03, .20); put(X, clink(2.2, .5), a + 1.02, .04)
# 7 showdown
a = C["boss"]; [put(X, room(step(66, 1200, .22), .45, .9, 4), a + .10 + i * .40, .75, (-.2, .2)[i % 2]) for i in range(4)]; put(X, hiss(1.7, .3, .6), a, .24, -.4); put(X, rustle(.12), C["capfix"] + .22, .3)
# 8 whistle, lever, whistle, lever, peach
[(put(X, whistle_(.56), C[n] + .02, .34), put(X, hiss(.5), C[n], .2)) for n in ("w1", "w2")]; [(put(X, creak(.14, 80, 150), C[n] + t0, .4), put(X, clank(1. + .06 * i), C[n] + t0 + .15, 1.15)) for i, (n, t0) in enumerate((("l1", .16), ("l2", .12), ("peach", .42)))]; put(X, squish(.22), C["peach"] + .32, .55, .1); [put(X, squish(.10), C["peach"] + .62 + i * .21, .24, .1) for i in range(4)]
# 9 silence, a handshake
birds(C["stare"], C["stare"] + 1.4, .05); put(X, crickets(1.25), C["stare"], .03); put(X, thud(150, .12, .8), C["shake"] + .12, .5); [put(X, rustle(.10), C["shake"] + .14 + i * .21, .28) for i in range(4)]
# 10 pay
a = C["coins"]; [(put(X, scrape(.34), a + s, .16, -.1), put(X, clink(1.5, .5), a + s + .30, .22, -.1)) for s in (.10, .50)]; a = C["beer"]; put(X, scrape(.22), a + .0, .20); put(X, clink(.8, .5), a + .22, .22); put(X, squish(.3), a + .75, .20); put(X, drip(700), a + .95, .12); a = C["stamp"]; put(X, thud(130, .16, .9), a + .19, 1.0); put(X, rustle(.1), a + .36, .2)
# 11 nine years, zero
a = C["years"]; chuffs(a, a + 1.5, 13, 13, .55, .75, -.7, .6); chuffs(a + 1.95, E_["years"], 13, 13, .5, .6, -.7, .4); [put(X, clank(1. + .05 * i), a + .34 + i * .78, .42) for i in range(4)]; put(X, fade(bp(rs.normal(0, 1, (int(1.1 * SR), 2)), 300, 900), .3, .3), a + 1.0, .10); put(X, clank(.9), C["zero"] + .37, .16)
# 12 water
a = C["octo"]; d = E_["octo"] - a; put(X, fade(lp(rs.normal(0, 1, (int(d * SR), 2)), 140), .05, .05), a, .55); [put(X, room(drip(f), .8, 1.4, 3), a + t, .16, p) for t, f, p in ((.1, 1150, -.4), (1.05, 940, .4), (2.6, 1250, -.2))]; [put(X, squish(.20 + .1 * (i % 3)), a + .15 + i * .27, .30 + .05 * (i % 2), .3 - i * .03) for i in range(12)]; put(X, sw(cv(T(.7), (0, 150), (.25, 420), (.5, 180), (.7, 90))) * np.sin(np.pi * T(.7) / .7) ** .8 * .6 + bp(wn(T(.7)), 200, 900) * np.sin(np.pi * T(.7) / .7) * .5, a + 3.25, .30)
# ---------------- music: a small station band - tuba, banjo-like plucks, wood block, a reed tune that takes itself seriously
B = 60 / 116.; note = lambda m: 440 * 2 ** ((m - 69) / 12)
def tuba(m, d=.34): t = T(d); f = note(m); return fade(np.tanh(sum(np.sin(2 * np.pi * f * h * t) / h ** 1.5 for h in range(1, 7)) * 1.3) * np.interp(t, [0, .03, d * .6, d], [0, 1, .7, 0]), .004, .03)
def pluck(m, d=.22): t = T(d); f = note(m); return fade(sum(np.sin(2 * np.pi * f * h * t * (1 + .0003 * h * h)) * np.exp(-t * (13 + 5 * h)) / h ** .7 for h in range(1, 9)), .001, .02)
def reed(m, d, g=1.): t = T(d); f = note(m) * (1 + .004 * np.sin(2 * np.pi * 5.3 * t) * np.clip((t - .12) / .1, 0, 1)); return fade(sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h ** 1.1 for h in (1, 3, 5, 7)) * np.interp(t, [0, .03, d - .05, d], [0, 1, .8, 0]), .004, .02) * g
def block(f=900): t = T(.07); return np.sin(2 * np.pi * f * t) * np.exp(-t * 70) + bp(wn(t), 700, 2600) * np.exp(-t * 130) * .4
CH = [(36, (60, 64, 67)), (36, (60, 64, 67)), (43, (59, 62, 67)), (43, (59, 65, 67)), (41, (60, 65, 69)), (42, (60, 66, 69)), (43, (60, 64, 67)), (36, (60, 64, 70))]
TUNE = [(0, .5, 72), (.5, .25, 71), (.75, .25, 72), (1, .5, 76), (1.5, .5, 72), (2, .5, 74), (2.5, .5, 71), (3, .9, 67), (4, .5, 69), (4.5, .25, 68), (4.75, .25, 69), (5, .5, 72), (5.5, .5, 75), (6, .5, 76), (6.5, .5, 74), (7, .8, 72)]
def band(t0, t1, at=0., g=1., tune=1., tr=0):
    q0 = int(at // 8) * 8 - at
    while t0 + q0 * B < t1:
        for b in range(8):
            u = t0 + (q0 + b) * B; r_, c = CH[b]
            if t0 - .01 <= u < t1 - .06: put(M, tuba(r_ + tr if b % 2 == 0 else r_ + tr - 5), u, .30 * g, -.1); put(M, block(860 if b % 2 else 640), u, .10 * g, .5)
            if t0 - .01 <= u + B / 2 < t1 - .06: [put(M, pluck(m + tr), u + B / 2 + i * .008, .15 * g, .35) for i, m in enumerate(c)]
        for o, d, m in TUNE:
            u = t0 + (q0 + o) * B
            if tune and t0 - .01 <= u < t1 - .08: put(M, reed(m + tr, min(d * B * .92, t1 - u)), u, .085 * g * tune, -.35)
        q0 += 8
def twang(m, d=1.1): t = T(d); f = note(m); return room(fade(np.tanh(sum(np.sin(2 * np.pi * f * h * (t + .0009 * np.sin(2 * np.pi * 4.8 * t))) * np.exp(-t * (1.8 + 1.1 * h)) / h ** .8 for h in range(1, 10)) * 1.2), .002, .05), .35, 1.2, 3)
def lonely(m, d): t = T(d); return room(np.sin(2 * np.pi * np.cumsum(note(m) * (1 + .010 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t / .2, 0, 1))) / SR) * np.interp(t, [0, .06, d - .1, d], [0, 1, .8, 0]), .4, 1.4, 2.6)
band(1.98, C["moan"], 0., 1., 1.); a = C["boss"]; [put(M, twang(m), a + o, .24) for o, m in ((0, 40), (.42, 47), (.84, 40), (1.26, 46))]; [put(M, lonely(m, d_), a + o, .11, .3) for o, d_, m in ((.15, .16, 76), (.32, .16, 81), (.49, .75, 76), (1.35, .55, 71))]
a = C["w1"]; [(put(M, tuba(40 + i, .2), a + i * .75 / 2, .30), put(M, block(700 + 60 * i), a + i * .75 / 2, .14, .4)) for i in range(8)]; [put(M, pluck(64 + i % 3), a + .19 + i * .375, .16) for i in range(8)]
a = C["stare"]; [put(M, pluck(m, .4), a + o, .20) for o, m in ((.1, 60), (.55, 59), (1.0, 58))]; band(C["shake"], C["zero"] - .02, 0., 1.05, 1., 2); a = C["octo"]; [put(M, room(pluck(m, .5), .6, 1.4, 3), a + i * .259, .17, (-.4, .4)[i % 2]) for i, m in enumerate((50, 57, 62, 65, 61, 57, 50, 56, 62, 65, 61, 56, 49, 55, 61, 64)) if i * .259 < 3.9]; [put(M, tuba(m, .5), a + o, .22) for o, m in ((0, 38), (1.04, 37), (2.08, 36), (3.1, 35))]
def build(name, seg):
    g = lambda Z: np.concatenate([fade(Z[int(a * SR):int(b * SR)], .006 if a else 0, .010) for a, b in seg]); v, x, m = g(V), g(X), g(M); k = int(.18 * SR); e = np.convolve((np.abs(v).max(1) > .02).astype(np.float32), np.ones(k) / k, "same"); du = np.clip(e * 2, 0, 1)[:, None]; ref = np.sqrt((V[np.abs(V[:, 0]) > .01] ** 2).mean()); vb, xb, mb = v / ref * .13, x * .23 * (1 - .42 * du), m * .27 * (1 - .50 * du); mix = vb + xb + mb; mix[-int(.04 * SR):] *= np.linspace(1, 0, int(.04 * SR))[:, None]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), name], input=mix.astype(np.float32).tobytes(), check=True); rm = lambda a: round(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9), 1); print(name, round(len(v) / SR, 2), "s | voice", rm(vb), "fx", rm(xb), "music", rm(mb))
    if len(seg) == 1:
        for n in C:
            if n != "end": s = slice(int(C[n] * SR), int(E_[n] * SR)); print(f"  {n:8s}{C[n]:6.2f}  voice {rm(vb[s]):6} fx {rm(xb[s]):6} music {rm(mb[s]):6}")
build("mix.wav", [(0, D)]); build("mix_yt.wav", YT)
