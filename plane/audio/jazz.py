"""Quiet comic jazz made in code (upright bass, brushes, piano, muted trumpet).  python jazz.py -> ../output/jazz-demo.mp3 + jazz.wav"""
import numpy as np, subprocess, os
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 48000; BPM = 126; B = 60 / BPM; BARS = 26; N = int((BARS * 4 * B + 3) * SR); rs = np.random.RandomState(4); L = lambda: np.zeros(N)
hz = lambda m: 440 * 2 ** ((m - 69) / 12); bp = lambda x, a, b, o=2: sosfilt(butter(o, [a / SR * 2, b / SR * 2], "band", output="sos"), x)
def put(bus, x, t, g=1.): i = max(0, int(t * SR)); x = x[: max(0, N - i)]; bus[i:i + len(x)] += x * g
def swing(b): k = np.floor(b); f = b - k; return (k + (f * 4 / 3 if f <= .5 else 2 / 3 + (f - .5) * 2 / 3)) * B
def bass(m, d=.5, v=1.):
    f = hz(m); P = SR / f; n = int(SR * (d + .35)); e = np.zeros(n); k = int(P); e[:k] = lfilter([.35], [1, -.65], rs.uniform(-1, 1, k)); a = np.zeros(k + 2); a[0] = 1; a[k] = -.996 * .5; a[k + 1] = -.996 * .5; y = lfilter([1], a, e); y = lfilter([.12], [1, -.88], y); t = np.arange(n) / SR; y = y / (np.abs(y).max() + 1e-9) + .35 * np.sin(2 * np.pi * f * t) * np.exp(-t * 4); y[: int(.004 * SR)] += .15 * rs.normal(0, 1, int(.004 * SR)); r = int(.05 * SR); k = int(d * SR); env = np.ones(n); env[k:k + r] = np.linspace(1, 0, r); env[k + r:] = 0; return y * env * v
def piano(ms, d=.35, v=1.):
    n = int(SR * (d + .5)); t = np.arange(n) / SR; y = np.zeros(n)
    for m in ms:
        f = hz(m); 
        for h in range(1, 9): fh = f * h * np.sqrt(1 + 3e-4 * h * h); y += np.sin(2 * np.pi * fh * t + rs.uniform(0, 6)) * np.exp(-t * (2.2 + 1.3 * h)) / h ** 1.35
    y += .02 * rs.normal(0, 1, n) * np.exp(-t * 180); env = np.where(t < d, 1, np.exp(-(t - d) * 22)); return y * env * v / len(ms)
def trumpet(m, d, v=1., wah=True, fall=0., scoop=.6):
    n = int(SR * (d + .06)); t = np.arange(n) / SR; vib = 1 + .010 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .16) / .2, 0, 1); p = 2 ** ((-scoop * np.exp(-t * 28) - fall * np.clip((t - d * .55) / (d * .45), 0, 1) ** 2) / 12); ph = 2 * np.pi * np.cumsum(hz(m) * vib * p) / SR; y = sum(np.sin(h * ph) * h ** -.55 for h in range(1, 15)); a, b = bp(y, 500, 1100), bp(y, 1300, 2700); o = np.clip(np.sin(np.clip(t / d, 0, 1) * np.pi) ** .7, 0, 1) if wah else .6 * np.ones(n); y = a * (1 - .6 * o) + b * o * 1.1; env = np.minimum(1, t / .022) * np.clip((d + .05 - t) / .05, 0, 1); return y * env * v * .22
ba, pn, tr, dr = L(), L(), L(), L()
# chords: Bb6 G7 Cm7 F7 | Dm7 G7 Cm7 F7 | Bb7 Eb6 Edim F7
CH = dict(Bb=(46, (62, 65, 67, 70)), G7=(43, (59, 65, 68, 71)), Cm=(48, (58, 63, 67, 70)), F7=(41, (57, 63, 67, 69)), Dm=(50, (60, 65, 69, 72)), Bb7=(46, (56, 62, 65, 72)), Eb=(51, (58, 60, 63, 67)), Ed=(52, (58, 61, 64, 67)))
SEQ = ["Bb G7", "Cm F7", "Dm G7", "Cm F7", "Bb7 Bb7", "Eb Ed", "Bb G7", "Cm F7"]
MEL = {0: [(0, 70, .4), (.5, 74, .4), (1.5, 77, .9), (3, 76, .4), (3.5, 77, .4)], 1: [(0, 75, 1.2), (2.5, 72, .3), (3, 69, .7)], 2: [(.5, 72, .3), (1, 74, .3), (1.5, 77, .3), (2, 80, .4), (3, 79, .8)], 3: [(1, 75, .4), (1.5, 74, .4), (2, 72, .4), (2.5, 69, 1.1)], 4: [(0, 70, .3), (.5, 70, .3), (1, 74, .3), (1.5, 70, .3), (2.5, 80, 1.2)], 5: [(0, 79, .8), (1.5, 76, .4), (2, 73, .4), (2.5, 70, .4), (3, 67, .5)], 6: [(0, 65, .3), (.5, 67, .3), (1, 70, .9), (2.5, 71, .3), (3, 74, .8)], 7: [(.5, 75, .3), (1, 72, .3), (1.5, 69, .3), (2, 65, 1.6)]}
for bar in range(BARS):
    c = SEQ[bar % 8].split(); t0 = bar * 4
    for h in (0, 1):
        r, v = CH[c[h]]; nx = CH[(SEQ[bar % 8] + " " + SEQ[(bar + 1) % 8]).split()[h + 1]][0]; put(ba, bass(r - (12 if r > 47 else 0), B * .92, 1.), swing(t0 + h * 2) + rs.normal(0, .004)); w = nx - (12 if nx > 47 else 0); put(ba, bass(w + (1 if rs.rand() < .5 else -1) if rs.rand() < .75 else r + 7 - 12, B * .85, .88), swing(t0 + h * 2 + 1) + rs.normal(0, .004))
        if bar >= 1 and rs.rand() < .85: q = t0 + h * 2 + rs.choice([.5, 1., 1.5]); put(pn, piano(v, .13 if rs.rand() < .7 else .5, rs.uniform(.6, 1.)), swing(q) + rs.normal(0, .006))
    for b in range(4):
        x = rs.normal(0, 1, int(.42 * SR)); t = np.arange(len(x)) / SR; put(dr, bp(x, 2500, 7500) * np.sin(np.clip(t / .42, 0, 1) * np.pi) ** 1.5 * .10, swing(t0 + b))
        if b % 2: x = rs.normal(0, 1, int(.12 * SR)); t = np.arange(len(x)) / SR; put(dr, bp(x, 6000, 12000) * np.exp(-t * 60) * .30, swing(t0 + b)); x = rs.normal(0, 1, int(.14 * SR)); t = np.arange(len(x)) / SR; put(dr, bp(x, 900, 5000) * np.exp(-t * 38) * .17, swing(t0 + b))
        for q in ((0,) if b % 2 == 0 else (0, .5)): n = int(.5 * SR); t = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * f * t + f) for f in (3127, 4211, 5333, 6789, 8111)) * .12 + bp(rs.normal(0, 1, n), 5000, 11000) * .5; put(dr, x * np.exp(-t * 9) * .055, swing(t0 + b + q))
    if bar >= 2 and (bar // 8) % 2 == 0 or bar >= 18:
        for q, m, d in MEL[bar % 8]: put(tr, trumpet(m, d * B, rs.uniform(.8, 1.), True, 4. if d > 1 else 0), swing(t0 + q) + rs.normal(0, .006))
    elif bar >= 10:  # piano answers with a tiptoe line
        for q, m, d in MEL[(bar + 2) % 8]: put(pn, piano((m, m + 12), .16, .62), swing(t0 + q) + rs.normal(0, .006))
ir = rs.normal(0, 1, (int(.9 * SR), 2)) * np.exp(-np.arange(int(.9 * SR)) / SR * 6.5)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); P = lambda x, p: np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1); dry = P(ba, 0) * .62 + P(pn, -.35) * .55 + P(tr, .30) * .50 + P(dr, .12) * .85; wet = np.stack([fftconvolve(dry[:, i], ir[:, i])[:N] for i in (0, 1)], 1); m = dry + wet * .16; m = np.tanh(m / np.abs(m).max() * 1.3); e = np.ones(N); f = int(2.5 * SR); e[-f:] = np.linspace(1, 0, f) ** 1.5; m *= e[:, None]
os.makedirs("../../output", exist_ok=True)
for o in (["-ar", "48000", "jazz.wav"], ["-b:a", "192k", "../../output/jazz-demo.mp3"]): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-17:TP=-1.5", *o], input=m.astype(np.float32).tobytes(), check=True)
print("jazz", N / SR)
