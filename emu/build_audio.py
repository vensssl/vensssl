"""Builds the Great Emu War soundtrack: ElevenLabs narration + synthesized
comedy SFX (music bed + end-card sting optional, off by default). Normalized to -16 LUFS.
Writes ../public/emu/{audio.wav,words.json,timing.json}."""
import json, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt

SR = 48000
OFFSET = 0.5          # narration starts here
ENDCARD = 3.2         # seconds of end card after the last word
rng = np.random.default_rng(32)
OUT = '../public/emu'

# ---------- narration ----------
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'assets/narration.mp3', '-ac', '1', '-ar', str(SR),
                      '-f', 'f32le', '-'], capture_output=True, check=True).stdout
vo_clip = np.frombuffer(raw, np.float32).astype(np.float64)

# Word timings from the ElevenLabs generation (seconds into narration.mp3).
WORDS = json.load(open('assets/words_raw.json'))
words = [dict(text=w['text'], start=round(w['start'] + OFFSET, 3), end=round(w['end'] + OFFSET, 3))
         for w in WORDS if not w['text'].startswith('[')]
last_word = words[-1]['end']
endcard_start = last_word + 0.55
end = endcard_start + ENDCARD
N = int(end * SR)

def W(txt, nth=0):
    """start time of the nth word matching txt"""
    hits = [w for w in words if w['text'].lower().strip('.,!?') == txt]
    return hits[nth]['start']

vo = np.zeros(N); vo[int(OFFSET*SR): int(OFFSET*SR) + len(vo_clip)] += vo_clip[:N - int(OFFSET*SR)]

# ---------- helpers ----------
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def tt(d): return np.arange(int(d*SR)) / SR
def env(n, a=0.005, d=0.2):
    t = np.arange(n)/SR; return np.minimum(1, t/a) * np.exp(-t/d)
def put(buf, at, x, g=1.0):
    i = int(at*SR)
    if i >= N: return
    x = x[:N-i]; buf[i:i+len(x)] += x*g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)

sfx = np.zeros(N); mus = np.zeros(N)

# ---------- SFX ----------
def whoosh(d=0.35):
    n = int(d*SR); t = np.arange(n)/SR
    x = bp(rng.standard_normal(n), 400, 3000) * np.sin(np.pi * t / d) ** 2
    return x * 0.5
def thud():
    t = tt(0.25); f = 90 * np.exp(-t*9) + 45
    return np.sin(2*np.pi*np.cumsum(f)/SR) * env(len(t), 0.002, 0.08) + lp(rng.standard_normal(len(t)), 400) * env(len(t), 0.001, 0.03) * 0.5
def shot():
    t = tt(0.16)
    crack = hp(rng.standard_normal(len(t)), 900) * env(len(t), 0.0005, 0.018)
    body = lp(rng.standard_normal(len(t)), 700) * env(len(t), 0.001, 0.05)
    punch = np.sin(2*np.pi*70*t) * env(len(t), 0.001, 0.04)
    return crack*0.6 + body*0.9 + punch*0.8
def zip_(up=True, d=0.22):
    t = tt(d); f = (500 + 2200*(t/d)) if up else (2700 - 2200*(t/d))
    return np.sin(2*np.pi*np.cumsum(f)/SR) * env(len(t), 0.004, d*0.6) * 0.35
def boing():
    t = tt(0.45); f = 220 + 140*np.sin(2*np.pi*9*t)*np.exp(-t*5)
    return np.sin(2*np.pi*np.cumsum(f)/SR) * env(len(t), 0.003, 0.18) * 0.45
def brass(m, d, vib=0.0, bend=0.0):
    t = tt(d); f = mtof(m) * (1 + vib*np.sin(2*np.pi*5.5*t)) * (1 + bend*t/d)
    ph = 2*np.pi*np.cumsum(f)/SR
    x = sum(np.sin(k*ph)/k**1.15 for k in range(1, 9))
    a = np.minimum(1, t/0.04) * np.minimum(1, (d - t)/0.08)
    return lp(x, 2400) * a * 0.18
def pluck(m, d=0.35, bright=1.0):
    t = tt(d); f = mtof(m)
    x = np.sin(2*np.pi*f*t) + 0.35*bright*np.sin(2*np.pi*4*f*t)*np.exp(-t*30) + 0.2*np.sin(2*np.pi*2*f*t)
    return x * env(len(t), 0.002, 0.16)
def snare():
    t = tt(0.18)
    return bp(rng.standard_normal(len(t)), 1200, 6000) * env(len(t), 0.001, 0.05) * 0.5

s = dict(
    stomp_lost=W('lost'),
    farms=W('twenty'), guns=W('guns'), ran=W('ran'), every=W('in', 1), faster=W('faster'),
    after=W('after'), gave=W('gave'), won=W('won'),
)

# cuts: whooshes just before scene changes (scene list mirrors src/emu/EmuWar.tsx)
CUTS = [W('twenty') - 0.2, W('so') - 0.15, W('the', 1) - 0.15, W('after') - 0.2]
for c in CUTS: put(sfx, c - 0.12, whoosh(), 0.55)

# Scene 1: "And lost." -> map drop thud + small boing
put(sfx, s['stomp_lost'] + 0.25, thud(), 0.9)
put(sfx, s['stomp_lost'] + 0.32, boing(), 0.6)

# Scene 2: stampede thuds under "destroying farms"
t0 = s['farms']; t1 = CUTS[1]
tcur = t0 + 0.15
while tcur < t1 - 0.05:
    put(sfx, tcur, thud(), 0.28 + 0.15 * rng.random()); tcur += 0.11 + 0.08 * rng.random()

# Scene 3: machine-gun burst on "guns"
for i in range(9): put(sfx, s['guns'] + 0.05 + i*0.085, shot(), 0.55)

# Scene 4: zips as emus run, misses during "faster than the bullets"
put(sfx, s['ran'], zip_(True), 1.0)
for i, d in enumerate([0.0, 0.18, 0.33, 0.5, 0.7]): put(sfx, s['every'] + d, zip_(i % 2 == 0, 0.18), 0.8)
for i in range(12): put(sfx, s['faster'] + i*0.11, shot(), 0.32)
for i in range(3): put(sfx, s['faster'] + 0.4 + i*0.45, zip_(True, 0.15), 0.6)

# Scene 5: sad trombone on "gave up", kazoo-ish victory fanfare after "won"
for i, (m, d) in enumerate([(58, 0.32), (57, 0.32), (56, 0.32), (55, 0.9)]):
    put(sfx, s['gave'] - 0.75 + i*0.32, brass(m, d, vib=0.012 if i == 3 else 0, bend=-0.02 if i == 3 else 0), 1.0)
fan_t = s['won'] + 0.75
for i, (m, d) in enumerate([(67, 0.12), (67, 0.12), (67, 0.12), (72, 0.6)]):
    put(sfx, fan_t + [0, 0.13, 0.26, 0.42][i], brass(m, d) + brass(m+4, d)*0.6 + brass(m+7, d)*0.5, 0.9)
put(sfx, fan_t + 0.42, snare(), 0.8)

# ---------- music bed: plucky 2-bar ostinato, 112 bpm, stops for the trombone ----------
bpm = 112; beat = 60 / bpm; step = beat / 2
prog = [(48, [60, 64, 67]), (53, [60, 65, 69]), (55, [59, 62, 67]), (48, [60, 64, 67])]
pattern = [0, 2, 1, 2, 0, 2, 1, 2]
music_end = s['gave'] - 0.85
tcur, k = OFFSET * 0.3, 0
while tcur < music_end:
    bass, ch = prog[(k // 8) % len(prog)]
    if k % 4 == 0: put(mus, tcur, pluck(bass - 12, 0.4, 0.3), 0.55)
    put(mus, tcur, pluck(ch[pattern[k % 8]] + 12, 0.28), 0.22)
    if k % 2 == 1: put(mus, tcur, hp(rng.standard_normal(int(0.04*SR)), 6000) * env(int(0.04*SR), 0.001, 0.01), 0.08)
    tcur += step; k += 1
# end-card sting
for m in [60, 64, 67, 72]: put(mus, endcard_start, pluck(m, 1.2, 0.6), 0.25)
put(mus, endcard_start, pluck(36, 1.4, 0.2), 0.5)

# duck music under the voice
vo_env = np.sqrt(np.maximum(lp(vo**2, 6), 0))
duck = 1 - 0.55 * np.clip(vo_env / (np.max(vo_env) * 0.25), 0, 1)
USE_MUSIC = False  # user asked for no background music; set True to bring the bed + sting back
mix = vo * 1.0 + sfx * 0.55 + (mus * 0.45 * duck if USE_MUSIC else 0)

# loudness: -16 LUFS integrated, true-peak-ish safety
meter = pyln.Meter(SR)
import warnings; warnings.filterwarnings('ignore')
for _ in range(4):  # normalize, then soft-limit peaks (gunshots) and repeat
    mix = pyln.normalize.loudness(mix, meter.integrated_loudness(mix), -16.0)
    mix = 0.95 * np.tanh(mix / 0.95)
fade = int(0.3*SR); mix[-fade:] *= np.linspace(1, 0, fade)

sf.write(f'{OUT}/audio.wav', mix.astype(np.float32), SR)
json.dump(words, open(f'{OUT}/words.json', 'w'), indent=1)
json.dump(dict(offset=OFFSET, cuts=CUTS, marks=s, endCardStart=endcard_start, duration=end),
          open(f'{OUT}/timing.json', 'w'), indent=1)
print(f'duration {end:.2f}s, LUFS {meter.integrated_loudness(mix):.1f}, peak {np.max(np.abs(mix)):.2f}')
print('cuts', [round(c, 2) for c in CUTS], 'endcard', round(endcard_start, 2))
