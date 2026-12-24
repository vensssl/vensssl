"""Voice timing + full mix.  python audio/mix.py -> audio/mix.wav, audio/words.json"""
import json, os, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 48000; D = 48.3; N = int(SR * D)
def load(f, gain=None, peak=None):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"raw/{f}.mp3", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    if peak: a *= peak / np.abs(a).max()
    return a
def seg(a, s=0, d=None, fi=.005, fo=.03):
    b = a[int(s * SR): None if d is None else int((s + d) * SR)].copy(); n = len(b); i, o = int(fi * SR), int(fo * SR)
    if i: b[:i] *= np.linspace(0, 1, i)[:, None]
    if o: b[-o:] *= np.linspace(1, 0, o)[:, None]
    return b
def put(bus, a, t, g=1.):
    t = t - .7 if t >= 22.6 else t   # the pause after the captain gag was tightened
    i = int(t * SR); a = a[: max(0, N - i)]; bus[i:i + len(a)] += a * g
# (source start, source end, film start)
RAW = """200 0 .48|years .56 .80|ago .92 1.04|this 1.12 1.28|Christmas, 1.36 2.08|America's 2.32 2.64|army 2.72 2.96|school 3.04 3.44|had 3.52 3.68|a 3.72 3.76|riot. 3.84 4.40@.30
Over 4.82 5.12|eggnog. 5.28 6.00@5.05
The 6.40 6.48|boss 6.56 6.80|had 6.92 7.04|banned 7.08 7.36|alcohol. 7.48 8.08@6.85
So 8.48 8.56|the 8.64 8.68|students 8.72 9.20|smuggled 9.28 9.60|in 9.76 9.92|four 10.04 10.16|gallons 10.32 10.64|of 10.72 10.80|whiskey. 10.88 11.36@9.0
One 11.84 11.92|officer 12.00 12.40|heard 12.52 12.64|the 12.72 12.76|noise 12.80 13.12|and 13.16 13.20|went 13.28 13.36|to 13.44 13.52|check. 13.60 14.00@12.3
A 14.32 14.48|student 14.68 14.88|ran 14.96 15.12|into 15.20 15.36|the 15.40 15.44|room 15.52 15.68|and 15.76 15.84|shouted: 15.88 16.36@14.95
The 18.05 18.08|captain 18.16 18.56|was 18.64 18.72|already 18.92 19.12|in 19.16 19.20|the 19.28 19.32|room. 19.36 20.00@19.15
Then 20.24 20.56|it 20.72 20.80|got 20.88 21.12|worse. 21.20 21.76@22.8
They 21.92 22.08|smashed 22.16 22.48|windows 22.56 22.96|and 23.08 23.20|almost 23.40 23.60|destroyed 23.84 24.16|the 24.20 24.24|building. 24.32 25.12@24.7
In 25.16 25.20|the 25.28 25.36|morning, 25.44 25.97|they 26.03 26.08|stumbled 26.16 26.48|outside. 26.56 27.52@29.25
Barefoot. 27.60 28.40@31.85
Still 28.42 28.80|drunk. 28.96 29.76@33.05
Nineteen 29.84 30.24|students 30.32 30.72|were 30.80 30.96|found 31.08 31.20|guilty. 31.28 32.00@35.05
And 32.04 32.08|the 32.12 32.16|one 32.24 32.32|who 32.40 32.48|shouted? 32.56 33.28@37.95
He 33.36 33.44|was 33.52 33.60|sent 33.68 33.76|to 33.84 33.92|bed, 34.00 34.48|and 34.56 34.64|that 34.76 34.88|saved 35.04 35.20|him. 35.28 35.76@39.55
Later, 35.96 36.32|he 36.40 36.48|became 36.52 36.72|a 36.76 36.80|president. 36.88 37.76@42.75
Of 37.78 37.90|the 37.92 38.00|side 38.08 38.32|that 38.40 38.48|lost 38.56 38.80|the 38.84 38.88|Civil 39.04 39.20|War. 39.36 40.00@45.35"""
vo = load("vo"); lines = []; words = []; V = np.zeros((N, 2), np.float32)
for i, l in enumerate(RAW.split("\n")):
    w, at = l.split("@"); lines.append(([(a, float(b), float(c)) for a, b, c in (x.split() for x in w.split("|"))], float(at)))
for i, (w, at) in enumerate(lines):
    s = max(0, w[0][1] - .04); e = min(w[-1][2] + .10, (lines[i + 1][0][0][1] - .03) if i + 1 < len(lines) and lines[i + 1][0][0][1] > w[-1][2] else 1e9)
    if i == 5: e = w[-1][2] + .05
    put(V, seg(vo, s, e - s, .008, .04), at - (w[0][1] - s)); of = -.7 if at >= 22.6 else 0; words += [dict(t=a, s=round(b - w[0][1] + at + of, 3), e=round(c - w[0][1] + at + of, 3), l=i) for a, b, c in w]
SH = 17.05; sh = load("shout"); g = np.sqrt((V[V[:, 0] != 0] ** 2).mean()) / np.sqrt((sh[2000:-9000] ** 2).mean()); put(V, seg(sh, 0, None), SH, g * 1.35)
words += [dict(t="“The", s=SH + .06, e=SH + .24, l=90), dict(t="captain's", s=SH + .32, e=SH + .80, l=90), dict(t="coming!”", s=SH + .88, e=SH + 1.5, l=90)]; words.sort(key=lambda x: x["s"]); json.dump(words, open("words.json", "w"), indent=0)
M, X = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32); mu = load("pirate")
put(M, seg(mu, 0, 17.0, .0, .06), .05, .30); put(M, seg(mu, 21.99, 6.6, .01, .5), 22.72, .30); put(M, seg(load("pirate_hung"), 0, 8.75, .05, .5), 28.95, .46); put(M, seg(load("lullaby"), 0, 5.0, .1, .7), 37.75, .42); put(M, seg(load("fanfare"), 0, 6.55, .0, .4), 42.45, .44)
gl, dr, pa, rt, wi = load("glass", peak=.8), load("door", peak=.8), load("party", peak=.6), load("riot", peak=.6), load("wind", peak=.5); sd, gv, sn, co, hi, ms = load("snowdrunk", peak=.6), load("gavel", peak=.8), load("snore", peak=.6), load("column", peak=.8), load("hiccup", peak=.7), load("mugslide", peak=.7)
for t, v in ((.27, .55), (4.10, .45), (24.82, .45), (25.70, .40), (26.02, .3), (26.32, .3), (26.58, .3), (26.80, .28), (27.02, .28), (27.22, .28), (27.46, .28), (27.70, .28), (27.90, .25)): put(X, seg(gl, 0, 2.2, .0, .6), t, v)
put(X, seg(wi, 0, 4.9, .1, .3), 0, .35); put(X, seg(pa, .8, 4.0, .2, .3), .7, .18); put(X, seg(ms, 0, 1.8, .0, .3), 4.88, .55); put(X, seg(dr, 0, .5), 7.32, .22); put(X, seg(wi, 2, 3.3, .1, .2), 8.85, .35); put(X, seg(sn, 2.6, 2.2, .1, .3), 9.6, .20)
put(X, seg(pa, .8, 2.7, .3, .02), 12.15, .30); put(X, seg(pa, .9, .72, .0, .08), 14.78, .75); put(X, seg(dr, 0, 1.2, .0, .3), 15.42, .75); put(X, seg(rt, .2, 5.9, .05, .5), 22.7, .50); put(X, seg(co, 0, 2.4, .1, .6), 26.5, .35)
put(X, seg(wi, 1, 5.9, .2, .4), 29.0, .38); put(X, seg(sd, 3.0, 5.6, .1, .2), 29.0, .40); put(X, hi, 33.98, .75)
for t in (36.45, 36.83): put(X, seg(gv, 0, .45, .0, .1), t, .85)
put(X, seg(sn, 0, 1.6, .1, .3), 41.15, .55); put(X, seg(pa, 1.0, 2.8, .1, .5), 42.55, .55); put(X, seg(co, 0, 2.8, .02, .6), 47.42, .60); put(X, seg(ms, .6, .5, .0, .2), 48.85, .25)
# duck music and effects under the voice
e = np.abs(V).max(1); k = int(.02 * SR); e = np.convolve((e > .02).astype(np.float32), np.ones(int(.16 * SR)) / int(.16 * SR), "same"); duck = 1 - .45 * np.clip(e * 2, 0, 1)
mix = V * 1.0 + M * duck[:, None] * 1.2 + X * (1 - .35 * (1 - duck[:, None]) / .45) * .8
mix[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), "mix.wav"], input=mix.astype(np.float32).tobytes(), check=True)
r = subprocess.run(["ffmpeg", "-i", "mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; print(r[r.rindex("Summary"):])
rm = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
for w, at in lines: i = int((at - .7 * (at >= 22.6)) * SR); j = i + int((w[-1][2] - w[0][1]) * SR); print(w[0][0], "voice", round(rm(V[i:j])), "music", round(rm((M * duck[:, None] * 1.2)[i:j])), "fx", round(rm(X[i:j] * .52)))
