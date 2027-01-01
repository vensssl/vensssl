"""Synthesised effects shared by the series."""
import subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; rs = np.random.RandomState(7)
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
