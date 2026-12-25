"""Synthesizes the intro sound design -> public/intro/intro.wav. Beats match src/intro/timing.ts."""
import numpy as np, wave
from scipy.signal import butter, sosfilt
SR, FPS = 48000, 30; N = int(96/FPS*SR); rng = np.random.default_rng(3)
LAND, BEAVER, PIGEON, PENGUIN, STAMP = [f/FPS for f in (11, 19, 24, 28, 43)]
mix = np.zeros(N)
filt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
T = lambda d: np.arange(int(d*SR))/SR
nz = lambda d: rng.standard_normal(int(d*SR))
def put(at, x, g): i = max(0, int(at*SR)); x = x[:N-i]; mix[i:i+len(x)] += x*g
def whoosh(d, lo, hi, peak=.7):
    t = T(d)/d; e = np.where(t < peak, (t/peak)**2, ((1-t)/(1-peak))**1.5); return filt(nz(d), [lo, hi], 'band')*e
def boom(d=.6, f0=130, f1=45, dec=.16):
    t = T(d); f = f1+(f0-f1)*np.exp(-t/.04); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/dec)*np.minimum(1, t/.002)
def pop(f):
    t = T(.22); fr = f*(1+1.3*np.minimum(1, t/.09)); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/.05)*np.minimum(1, t/.003)
def rustle(d):
    x = filt(nz(d), 2200, 'high'); g = np.repeat(rng.random(int(d*45)+1), SR//45)[:len(x)]**2; return x*np.convolve(g, np.ones(200)/200, 'same')*np.exp(-T(d)/(d*.45))
put(0, whoosh(LAND+.03, 250, 2600, .9), 1.1)
put(LAND, boom(), .9); put(LAND, filt(nz(.12), 1800, 'low')*np.exp(-T(.12)/.025), .8)
for k in range(7): put(LAND+.09+k*.026, boom(.07, 190, 130, .018), .18+.03*k)          # rattle
for at, f in ((BEAVER, 230), (PIGEON, 390), (PENGUIN, 310)): put(at, pop(f), .5); put(at, whoosh(.2, 600, 4000, .3), .35)
put(BEAVER, rustle(1.5), .22); put(BEAVER, boom(.4, 100, 55, .1), .4)
put(STAMP-.2, whoosh(.2, 400, 5000, .95), .6)
put(STAMP, boom(.8, 170, 42, .2), 1.15); put(STAMP, filt(nz(.09), [500, 5000], 'band')*np.exp(-T(.09)/.014), 1.5); put(STAMP, rustle(.6), .15)
for i, (f, dl) in enumerate(((98, 0), (196, 0), (246.9, 0), (293.7, 0), (392, .0))):    # mock-solemn newsroom brass sting
    t = T(1.65); vib = 1+.003*np.sin(2*np.pi*5.2*t)*np.minimum(1, t/.6)
    x = sum(np.sin(2*np.pi*f*h*np.cumsum(vib)/SR)/h**1.25 for h in range(1, 9)); put(STAMP+.03, x*np.minimum(1, t/.02)*np.exp(-t/.55)*np.minimum(1, (1.65-t)/.15), .085)
ech = mix.copy()
for d, g in ((.043, .16), (.071, .12), (.113, .09), (.167, .06)): k = int(d*SR); ech[k:] += filt(mix, 3500, 'low')[:-k]*g
y = np.tanh(ech*1.1); y *= .89/np.abs(y).max(); y[-2400:] *= np.linspace(1, 0, 2400)
with wave.open('public/intro/intro.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes())
