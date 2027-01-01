"""Voice, effects and a sneaky little tune for the hangover film; every effect and note is synthesised here.  python mix.py -> mix.wav"""
import json, os, re, sys; os.chdir(os.path.dirname(os.path.abspath(__file__))); from fx import *
src = open("../film/shots.py").read(); _c = eval(re.search(r"^_c = (\[.*?\])", src, re.M).group(1)); f_ = [round(x * 24) / 24 for x in _c]; N_ = ("wake", "egg", "forum", "nest", "plop", "eel", "home", "again"); C = dict(zip(N_, f_)); E = dict(zip(N_, f_[1:])); D = f_[-1]; N = int(SR * D); V = np.zeros((N, 2), np.float32); v = load("voice.wav"); V[:min(N, len(v))] = v[:N]; X = np.zeros((N, 2), np.float32); M = np.zeros((N, 2), np.float32)
note = lambda m: 440 * 2 ** ((m - 69) / 12)
def alarm(d, g=1.):
    """Phone: a cheerful marimba figure nobody wants to hear, and the buzz on the table."""
    t = T(d); o = np.zeros(len(t))
    for i in range(int(d / .8) + 1):
        for k, m in enumerate((84, 88, 91, 88)):
            a = int((i * .8 + k * .125) * SR); q = T(.20); y = (np.sin(2 * np.pi * note(m) * q) + .5 * np.sin(2 * np.pi * note(m) * 3.9 * q) * np.exp(-q * 40)) * np.exp(-q * 16) * np.clip(q / .002, 0, 1); n = min(len(y), len(o) - a)
            if n > 0: o[a:a + n] += y[:n]
        a = int(i * .8 * SR); q = T(.50); b = np.tanh(2.5 * np.sin(2 * np.pi * 172 * q)) * .30 * np.interp(q, [0, .02, .46, .5], [0, 1, 1, 0]) + bp(wn(q), 300, 1500) * .05; n = min(len(b), len(o) - a)
        if n > 0: o[a:a + n] += b[:n]
    return o * g
def hoot(k=1., g=1.):
    """Short-tempered owl: hoo, hoo-HOO."""
    o = np.zeros(int(1.25 * SR))
    for a, d, f, v_ in ((0, .20, 345, .7), (.34, .14, 350, .6), (.52, .46, 365, 1.)):
        t = T(d); fr = f * k * (1 + .06 * np.sin(np.pi * np.clip(t / d, 0, 1)) - .05 * (t / d) ** 3); y = (sw(fr) + .28 * sw(fr * 2) + .10 * sw(fr * 3) + bp(wn(t), 300, 900) * .10) * np.sin(np.pi * t / d) ** .55 * v_; i = int(a * SR); o[i:i + len(y)] += y
    return room(o * g, .30, 1.1, 4)
def plop(): t = T(.34); y = sw(cv(t, (0, 210), (.035, 160), (.10, 520), (.16, 700), (.34, 760))) * np.exp(-np.abs(t - .09) * 17) + bp(wn(t), 300, 2200) * np.exp(-t * 30) * .7; return room(y, .25, .7, 6)
def bubbles(d, n=12):
    o = np.zeros(int(d * SR))
    for i in range(n): a = rs.uniform(0, d - .15); y = drip(rs.uniform(500, 1100)) * rs.uniform(.2, .7); i0 = int(a * SR); m = min(len(y), len(o) - i0); o[i0:i0 + m] += y[:m]
    return o
def scream(d):
    t = T(d); f = cv(t, (0, 330), (.10, 640), (.5, 700), (d * .8, 660), (d, 480)) * (1 + .035 * np.sin(2 * np.pi * 7.5 * t) * np.clip(t / .3, 0, 1)); s = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR + h) / h ** .8 for h in range(1, 14)) * (1 + .25 * np.sin(2 * np.pi * 62 * t)); return room((bp(s, 650, 1300) + .8 * bp(s, 1100, 1900) + .5 * bp(s, 2500, 3600) + bp(wn(t), 1500, 5000) * .25) * np.interp(t, [0, .05, d * .75, d], [0, 1, .85, 0]), .25, .8, 5)
def splash(d=.7): t = T(d); return room(bp(wn(t), 500, 5500) * np.exp(-t * 7) * np.clip(t / .01, 0, 1) + lp(wn(t), 300) * np.exp(-t * 14) * 2, .3, .8, 5)
def gulp(): t = T(.20); return sw(cv(t, (0, 150), (.06, 90), (.10, 240), (.20, 130))) * np.sin(np.pi * t / .2) ** .8
def sigh(d=.9): t = T(d); return bp(wn(t), 500, 2600) * np.sin(np.pi * np.clip(t / d, 0, 1) ** .5) ** 2
def groan(d=.6): t = T(d); f = cv(t, (0, 118), (.15, 132), (d, 92)); s = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h for h in range(1, 16)); return bp(s, 250, 900) * np.sin(np.pi * t / d) ** .7
def leaves(d): t = T(d); return bp(wn(t), 2200, 8000) * (.5 + .5 * np.interp(t, np.linspace(0, d, int(d * 7) + 2), rs.uniform(0, 1, int(d * 7) + 2))) * np.interp(t, [0, .2, d - .2, d], [0, 1, 1, 0])
def paper(d): t = T(d); return bp(wn(t), 900, 7000) * np.interp(t, np.linspace(0, d, int(d * 40) + 2), rs.uniform(0, 1, int(d * 40) + 2) ** 2) * np.sin(np.pi * t / d) ** .5
def boing(): t = T(.5); return sw(190 * (1 + .55 * np.exp(-t * 5) * np.sin(2 * np.pi * 13 * t))) * np.exp(-t * 6)
# 1 alarm
put(X, room(alarm(1.95), .15, .5, 8), 0., .30, -.35); put(X, room(alarm(E["wake"] - 2.0), .15, .5, 8), 2.0, .13, -.35); put(X, groan(.7), 2.55, .22, -.1); put(X, groan(.9), 4.45, .16, -.1); put(X, rustle(.25), 2.5, .10); put(X, air(E["egg"], 2), 0., .5)
# 2 egg
a = C["egg"]; put(X, rustle(.5), a + .70, .18, .5); put(X, step(80, 1400), a + .78, .35, .5); put(X, step(80, 1400), a + 1.10, .35, .4); put(X, boing(), a + 1.32, .14); put(X, rustle(.15), a + 2.35, .18); put(X, hoot(1., 1.), a + 3.30, .16, .15); put(X, whoosh(.62), a + 4.38, 1.5)
# 3 forum
a = C["forum"]; d = E["forum"] - a; [put(X, mutter(d, f, i), a, .10, p) for i, (f, p) in enumerate(((120, -.6), (170, .5), (210, -.2), (145, .8), (190, .1)))]; put(X, paper(1.3), a + .5, .30, .3); put(X, brass((60, 64, 67), .55), a + .12, .10); put(X, brass((65, 69, 72), .7), a + .48, .10); [put(X, bird(i + 4), a + .8 + i * 1.3, .04, (-.6, .6)[i % 2]) for i in range(3)]; put(X, air(d, 5), a, .8)
# 4 nest
a = C["nest"]; d = E["nest"] - a; put(X, leaves(d), a, .035); put(X, creak(.5, 60, 95), a + .15, .30, -.3); put(X, creak(.3, 80, 60), a + .9, .22, -.3); put(X, hoot(.94, 1.), a + 1.50, .34, .35); [put(X, bird(i + 9), a + .3 + i * 1.5, .035, (.7, -.5)[i % 2]) for i in range(2)]; put(X, gulp(), a + 2.25, .35, -.2); put(X, rustle(.35), a + 3.1, .22, .4)
# 5 plop, and nothing at all
a = C["plop"]; put(X, air(E["eel"] - a, 7), a, .45); put(X, whoosh(.30), a + 3.34, .5); put(X, plop(), a + 3.60, .95); put(X, splash(.35), a + 3.62, .16); put(X, bubbles(2.6, 8), a + 5.4, .14)
# 6 eel
a = C["eel"]; put(X, bubbles(2.4, 16), a + .2, .18, .35); put(X, splash(.9), a + 2.60, .75, .3); put(X, squish(.4), a + 2.62, .7, .3); put(X, scream(1.25), a + 2.72, .17, -.15); [put(X, squish(.22), a + 3.3 + i * .42, .20, .3) for i in range(4)]; put(X, splash(.5), a + 5.35, .35, .3); put(X, plop(), a + 5.45, .45, .3); put(X, scrape(.75), a + 6.25, .30, .35)
# 7 home
a = C["home"]; put(X, air(D - a, 9), a, .5); [put(X, gulp(), a + 1.30 + i * .38, .28) for i in range(4)]; put(X, sigh(.8), a + 3.45, .14); put(X, hoot(.88, 1.), a + 5.25, .30, .3); b = C["again"]; put(X, room(alarm(D - b), .15, .5, 8), b, .24, -.35)
# ---------------- the tune: pizzicato bass on tiptoe, clarinet with an eyebrow raised, finger snaps
B = 60 / 104.
def pizz(m, d=.32): t = T(d); f = note(m); return fade(sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (8 + 4 * h)) / h for h in range(1, 7)), .002, .03)
def clar(m, d): t = T(d); f = note(m) * (1 + .005 * np.sin(2 * np.pi * 5 * t) * np.clip((t - .15) / .15, 0, 1)); return fade(sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h ** 1.25 for h in (1, 3, 5, 7)) * np.interp(t, [0, .025, d - .05, d], [0, 1, .75, 0]), .004, .02)
def snap(): t = T(.09); return bp(wn(t), 1600, 5200) * np.exp(-t * 70)
BASS = [45, None, 52, None, 44, None, 52, None, 43, None, 50, None, 42, 41, 40, None]; TUNE = [(0, .5, 69), (.5, .25, 72), (.75, .5, 71), (1.5, .5, 68), (2, .9, 69), (4, .5, 67), (4.5, .25, 70), (4.75, .5, 69), (5.5, .5, 66), (6, .25, 65), (6.25, .25, 64), (6.5, .9, 64)]
def tune(t0, t1, g=1., at=0, mel=1., tr=0):
    k = at
    while t0 + (k - at) * B / 2 < t1 - .1:
        u = t0 + (k - at) * B / 2; m = BASS[k % 16]
        if m: put(M, pizz(m + tr), u, .34 * g, -.1)
        if k % 4 == 2: put(M, snap(), u, .10 * g, .4)
        for o, d, q in TUNE:
            if 0 <= o * 2 - k % 16 < 1 and mel:
                x = u + (o * 2 - k % 16) * B / 2
                if x < t1 - .12: put(M, clar(q + tr, min(d * B * .95, t1 - x)), x, .085 * g * mel, .25)
        k += 1
tune(2.0, C["egg"] + 4.3, .9, 0, .5); tune(C["forum"] + .9, C["nest"] - .05, 1., 0, 1., 3); tune(C["nest"], C["plop"] - .05, .85, 0, .8); tune(C["plop"], C["plop"] + 3.35, .8, 8, .7); tune(C["plop"] + 5.15, C["eel"] + 2.5, .9, 0, 1.); tune(C["eel"] + 5.7, C["home"] - .05, .7, 8, .6); tune(C["home"] + .1, D - 1.05, .9, 0, 1.)
# ---------------- duck under the voice, master
e = np.abs(V).max(1); w = int(.06 * SR); cs = np.cumsum(np.r_[0., e]); box = lambda x, n: (lambda c: np.r_[np.full(n // 2, 0.), (c[n:] - c[:-n]) / n, np.full(len(x) - (len(c) - n) - n // 2, 0.)])(np.cumsum(np.r_[0., x])); en = box(e, w); g = box(1 - .60 * np.clip(en / .05, 0, 1), int(.12 * SR))[:, None]; gx = box(1 - .35 * np.clip(en / .05, 0, 1), w)[:, None]; gx[:w] = 1; vn = V / (np.abs(V).max() + 1e-9) * .82
Y = vn + X * gx * .95 + M * g * .62; Y = np.tanh(Y * 1.05) / np.tanh(1.05) * .94; i = int(.01 * SR); Y[-i:] *= np.linspace(1, 0, i)[:, None]; os.makedirs("../out", exist_ok=True)
Y.astype(np.float32).tofile("../out/m.raw"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "../out/m.raw", "-af", "loudnorm=I=-14.5:TP=-1.2:LRA=11", "-ar", str(SR), "-c:a", "pcm_s16le", "mix.wav"], check=True); print("mix", round(D, 2), "s", "rms voice/fx/music", *[round(float(np.sqrt((q ** 2).mean())), 4) for q in (vn, X, M)])
