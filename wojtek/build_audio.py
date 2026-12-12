"""Builds the Wojtek (File #002) soundtrack: ElevenLabs narration + synthesized comedy SFX, no music.
Normalized to -16 LUFS. Writes ../public/wojtek/{audio.wav,words.json,timing.json}.
Same pipeline as emu/build_audio.py."""
import json, subprocess, warnings
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt

warnings.filterwarnings('ignore')
SR = 48000
OFFSET = 0.04         # narration starts on (almost) frame 1 — no dead air
ENDCARD = 2.0         # seconds of end card after the last word
rng = np.random.default_rng(2)
OUT = '../public/wojtek'

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'assets/narration.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
vo_clip = np.frombuffer(raw, np.float32).astype(np.float64)

WORDS = json.load(open('assets/words_raw.json'))
words = [dict(text=w['text'], start=round(w['start'] + OFFSET, 3), end=round(w['end'] + OFFSET, 3)) for w in WORDS]
endcard_start = words[-1]['end'] + 0.45
end = endcard_start + ENDCARD
N = int(end * SR)


def W(txt, nth=0, key='start'):
    hits = [w for w in words if w['text'].lower().strip('.,!?:') == txt]
    return hits[nth][key]


vo = np.zeros(N)
i0 = int(OFFSET * SR)
vo[i0: i0 + len(vo_clip)] += vo_clip[:N - i0]


# ---------- helpers ----------
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def tt(d): return np.arange(int(d * SR)) / SR
def env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)
def put(buf, at, x, g=1.0):
    i = int(at * SR)
    if i >= N or i < 0: return
    x = x[:N - i]; buf[i:i + len(x)] += x * g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)


sfx = np.zeros(N)


def whoosh(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 400, 3000) * np.sin(np.pi * t / d) ** 2 * 0.5
def thud(f0=90):
    t = tt(0.3); f = f0 * np.exp(-t * 9) + f0 / 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.09) + lp(rng.standard_normal(len(t)), 400) * env(len(t), 0.001, 0.03) * 0.5
def stamp():  # rubber stamp: thud + paper slap
    t = tt(0.2)
    return thud(110) * 0.8 + np.pad(bp(rng.standard_normal(len(t)), 800, 5000) * env(len(t), 0.001, 0.02), (0, int(0.1 * SR)))[:int(0.3 * SR)] * 0.6
def boom():   # distant artillery
    t = tt(1.4)
    x = lp(rng.standard_normal(len(t)), 160, 4) * env(len(t), 0.01, 0.45) * 3
    return x + np.sin(2 * np.pi * np.cumsum(45 * np.exp(-t * 2) + 30) / SR) * env(len(t), 0.005, 0.3)
def boing():
    t = tt(0.45); f = 260 + 160 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.003, 0.18) * 0.45
def squeak():
    t = tt(0.18); f = 1400 + 900 * t / 0.18
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.18) * 0.25
def buzzer():
    t = tt(0.55); ph = 2 * np.pi * 110 * t
    x = np.sign(np.sin(ph)) * 0.5 + np.sign(np.sin(ph * 1.5)) * 0.3
    return lp(x, 1800) * np.minimum(1, t / 0.01) * np.minimum(1, (0.55 - t) / 0.03) * 0.35
def click():
    t = tt(0.03)
    return hp(rng.standard_normal(len(t)), 2000) * env(len(t), 0.0005, 0.006)
def ding():
    t = tt(1.0)
    return sum(np.sin(2 * np.pi * mtof(84) * k * t) * np.exp(-t * (3 + k * 2)) / k for k in (1, 2.76, 5.4)) * 0.3
def brass(m, d, vib=0.0, bend=0.0):
    t = tt(d); f = mtof(m) * (1 + vib * np.sin(2 * np.pi * 5.5 * t)) * (1 + bend * t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 1.15 for k in range(1, 9))
    return lp(x, 2400) * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.08) * 0.18
def chord(m, d): return brass(m, d) + brass(m + 4, d) * 0.6 + brass(m + 7, d) * 0.5
def snare():
    t = tt(0.18)
    return bp(rng.standard_normal(len(t)), 1200, 6000) * env(len(t), 0.001, 0.05) * 0.5
def strain(d):  # creaky wobble while arm wrestling
    t = tt(d); f = 95 + 25 * np.sin(2 * np.pi * 3 * t)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))
    return lp(x, 900) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.05) * 0.12
def cheer(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 500, 2500) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t + rng.random()))
    return x * np.minimum(1, t / 0.08) * np.exp(-t / 0.9) * 0.9


# ---------- scene cuts (mirrors src/wojtek/Wojtek.tsx) ----------
CUTS = [W('in') - 0.15, W('one') - 0.12, W('so', 0) - 0.12, W('then') - 0.12, W('so', 1) - 0.15, W('he', 1) - 0.1]
for c in CUTS: put(sfx, c - 0.12, whoosh(), 0.5)

marks = dict(
    bear=W('bear'), year=W('1942'), cub=W('cub'), name=W('wojtek', 0), problem=W('problem'), pets=W('pets'), allowed=W('allowed'),
    drafted=W('drafted'), paybook=W('paybook'), serial=W('serial'), monte=W('monte'), carried=W('carried'), kilos=W('forty-five'),
    never=W('never'), dropped=W('dropped'), corporal=W('corporal'), cigs=W('cigarettes'), beer=W('beer'), arm=W('arm'),
    usually=W('usually'), won=W('won'),
)

# 1. hook: promotion fanfare on "bear."
for i, (m, d) in enumerate([(67, 0.12), (67, 0.12), (72, 0.55)]):
    put(sfx, marks['bear'] + 0.05 + [0, 0.13, 0.27][i], chord(m, d), 0.8)
put(sfx, marks['bear'] + 0.32, snare(), 0.7)
# 2. 1942 stamp, cub squeak, name boing
put(sfx, marks['year'] + 0.05, stamp(), 1.0)
put(sfx, marks['cub'], squeak(), 1.0)
put(sfx, marks['name'] + 0.1, boing(), 0.8)
# 3. no pets: sign thud + wrong buzzer
put(sfx, marks['pets'] - 0.1, thud(70), 0.9)
put(sfx, marks['allowed'] + 0.2, buzzer(), 1.0)
# 4. drafted: stamp, page flip, typewriter for the serial number
put(sfx, marks['drafted'] + 0.15, stamp(), 1.0)
put(sfx, marks['paybook'] - 0.1, whoosh(0.25), 0.5)
for k in range(9): put(sfx, marks['serial'] + 0.05 + k * 0.1 + rng.random() * 0.02, click(), 0.9)
put(sfx, marks['serial'] + 1.0, ding() * 0.5, 0.6)
# 5. Monte Cassino: distant booms, heavy footsteps, crate thump, ding on "never dropped one"
for k, d in enumerate([0.1, 1.3, 3.2, 5.0]): put(sfx, marks['monte'] + d, boom(), 0.55 if k else 0.8)
tcur = marks['carried']
while tcur < marks['never'] - 0.2:
    put(sfx, tcur, thud(60), 0.35); tcur += 0.42
put(sfx, marks['kilos'] + 0.15, thud(80), 0.9)
put(sfx, marks['dropped'] + 0.35, ding(), 0.8)
# 6. corporal: stripes slap + fanfare
put(sfx, marks['corporal'] - 0.05, stamp(), 0.9)
for i, (m, d) in enumerate([(65, 0.12), (65, 0.12), (65, 0.12), (70, 0.6)]):
    put(sfx, marks['corporal'] + 0.35 + [0, 0.13, 0.26, 0.42][i], chord(m, d), 0.85)
# 7. likes: pops, then arm wrestling strain -> slam + cheer on "won"
put(sfx, marks['cigs'], boing() * 0.5, 0.6)
put(sfx, marks['beer'], squeak(), 0.8)
put(sfx, marks['arm'], strain(marks['won'] - marks['arm']), 1.0)
put(sfx, marks['won'] + 0.08, thud(70), 1.2)
put(sfx, marks['won'] + 0.12, cheer(), 0.7)
# end card: whoosh in, box lid pops (boing), wordmark stamp, short fanfare tail — no silent card
put(sfx, endcard_start - 0.1, whoosh(0.3), 0.6)
put(sfx, endcard_start + 0.25, boing(), 0.9)
put(sfx, endcard_start + 0.38, stamp(), 1.0)
for i, (m, d) in enumerate([(67, 0.12), (67, 0.12), (72, 0.9)]):
    put(sfx, endcard_start + 0.7 + [0, 0.13, 0.27][i], chord(m, d), 0.9)
put(sfx, endcard_start + 0.97, snare(), 0.7)

mix = vo + sfx * 0.55
meter = pyln.Meter(SR)
for _ in range(4):
    mix = pyln.normalize.loudness(mix, meter.integrated_loudness(mix), -16.0)
    mix = 0.95 * np.tanh(mix / 0.95)
fade = int(0.15 * SR); mix[-fade:] *= np.linspace(1, 0, fade)

sf.write(f'{OUT}/audio.wav', mix.astype(np.float32), SR)
json.dump(words, open(f'{OUT}/words.json', 'w'), indent=1)
json.dump(dict(offset=OFFSET, cuts=[round(c, 3) for c in CUTS], marks=marks, endCardStart=round(endcard_start, 3), duration=round(end, 3)),
          open(f'{OUT}/timing.json', 'w'), indent=1)
print(f'duration {end:.2f}s, LUFS {meter.integrated_loudness(mix):.1f}, peak {np.max(np.abs(mix)):.2f}')
print('cuts', [round(c, 2) for c in CUTS], 'endcard', round(endcard_start, 2))
