"""Builds the Swiss incursions (File #003) soundtrack: ElevenLabs narration + synthesized comedy SFX, no music.
Normalized to -16 LUFS. Writes ../public/swiss/{audio.wav,words.json,timing.json}.
Same pipeline as wojtek/build_audio.py."""
import json, os, subprocess, warnings
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt

warnings.filterwarnings('ignore')
SR = 48000
OFFSET = 0.04
ENDCARD = 2.0
rng = np.random.default_rng(3)
OUT = '../public/swiss'
os.makedirs(OUT, exist_ok=True)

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
def fadeio(x, a=0.3, b=0.3):
    n = len(x); t = np.arange(n) / SR
    return x * np.minimum(1, t / a) * np.minimum(1, (n / SR - t) / b)


sfx = np.zeros(N)

def whoosh(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 400, 3000) * np.sin(np.pi * t / d) ** 2 * 0.5
def thud(f0=90):
    t = tt(0.3); f = f0 * np.exp(-t * 9) + f0 / 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.09) + lp(rng.standard_normal(len(t)), 400) * env(len(t), 0.001, 0.03) * 0.5
def stamp():
    t = tt(0.2)
    return thud(110) * 0.8 + np.pad(bp(rng.standard_normal(len(t)), 800, 5000) * env(len(t), 0.001, 0.02), (0, int(0.1 * SR)))[:int(0.3 * SR)] * 0.6
def boing():
    t = tt(0.45); f = 260 + 160 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.003, 0.18) * 0.45
def buzzer():
    t = tt(0.55); ph = 2 * np.pi * 110 * t
    x = np.sign(np.sin(ph)) * 0.5 + np.sign(np.sin(ph * 1.5)) * 0.3
    return lp(x, 1800) * np.minimum(1, t / 0.01) * np.minimum(1, (0.55 - t) / 0.03) * 0.35
def ding():
    t = tt(1.0)
    return sum(np.sin(2 * np.pi * mtof(84) * k * t) * np.exp(-t * (3 + k * 2)) / k for k in (1, 2.76, 5.4)) * 0.3
def brass(m, d):
    t = tt(d); ph = 2 * np.pi * mtof(m) * t
    x = sum(np.sin(k * ph) / k ** 1.15 for k in range(1, 9))
    return lp(x, 2400) * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.08) * 0.18
def chord(m, d): return brass(m, d) + brass(m + 4, d) * 0.6 + brass(m + 7, d) * 0.5
def snare():
    t = tt(0.18)
    return bp(rng.standard_normal(len(t)), 1200, 6000) * env(len(t), 0.001, 0.05) * 0.5
def slide_whistle(d, up=True):
    t = tt(d); f = (600 + 900 * t / d) if up else (1500 - 1000 * t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * 0.22
def rain(d):
    n = int(d * SR)
    x = bp(rng.standard_normal(n), 1500, 9000) * 0.35 + lp(rng.standard_normal(n), 600) * 0.15
    drops = (rng.random(n) > 0.9993) * rng.standard_normal(n) * 3
    return fadeio(x + hp(drops, 2000), 0.4, 0.25)
def boot():
    t = tt(0.12)
    return lp(rng.standard_normal(len(t)), 700) * env(len(t), 0.002, 0.03) + np.sin(2 * np.pi * 70 * t) * env(len(t), 0.002, 0.04) * 0.5
def rotor(d):  # helicopter thwop
    t = tt(d); x = np.zeros(len(t))
    for k in np.arange(0, d, 1 / 11):
        i = int(k * SR); b = lp(rng.standard_normal(int(0.05 * SR)), 500) * env(int(0.05 * SR), 0.002, 0.02)
        x[i:i + len(b)] += b[:len(x) - i]
    return fadeio(x, 0.15, 0.1) * 1.2
def scratch():  # record scratch / rewind
    t = tt(0.5); f = 300 + 900 * np.abs(np.sin(2 * np.pi * 4 * t))
    return bp(rng.standard_normal(len(t)), 400, 4000) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(len(t), 0.01, 0.3) * 0.6
def tick():
    t = tt(0.04)
    return hp(rng.standard_normal(len(t)), 2500) * env(len(t), 0.0005, 0.008)
def thunder():
    t = tt(2.2)
    x = lp(rng.standard_normal(len(t)), 220, 4) * (np.exp(-t / 0.7) + 0.6 * np.exp(-((t - 0.5) ** 2) / 0.05)) * 3
    crack = hp(rng.standard_normal(len(t)), 1500) * env(len(t), 0.001, 0.05) * 0.6
    return x + crack
def launch():  # missile: hiss + rising whistle
    t = tt(1.4)
    hiss = bp(rng.standard_normal(len(t)), 800, 6000) * np.exp(-t / 0.5) * 0.6
    return hiss + slide_whistle(1.4, up=False) * 0.8
def boom():
    t = tt(1.4)
    x = lp(rng.standard_normal(len(t)), 160, 4) * env(len(t), 0.01, 0.45) * 3
    return x + np.sin(2 * np.pi * np.cumsum(45 * np.exp(-t * 2) + 30) / SR) * env(len(t), 0.005, 0.3)
def crackle(d):
    n = int(d * SR)
    pops = (rng.random(n) > 0.9985) * rng.standard_normal(n) * 4
    return fadeio(hp(pops, 1200) + lp(rng.standard_normal(n), 300) * 0.25, 0.2, 0.3)
def cricket(d):
    t = tt(d); g = (np.sin(2 * np.pi * 14 * t) > 0.3) * (np.sin(2 * np.pi * 1.2 * t) > -0.2)
    return np.sin(2 * np.pi * 4300 * t) * g * 0.12
def wind(d):
    n = int(d * SR); t = np.arange(n) / SR
    return fadeio(bp(rng.standard_normal(n), 300, 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t)) * 0.4, 0.3, 0.3)


CUTS = [W('in', 0) - 0.15, W('they', 0) - 0.12, W("liechtenstein's") - 0.1, W('and', 0) - 0.12, W('swiss', 1) - 0.12, W('oh') - 0.12]
for c in CUTS: put(sfx, c - 0.12, whoosh(), 0.5)

marks = dict(
    neutral=W('neutral'), invaded=W('invaded'), more=W('more'), once=W('once'),
    y2007=W('2007'), about=W('about'), n170=W('170'), training=W('training'), lost=W('lost'), rain=W('rain'),
    mile=W('mile'), into=W('into'), before=W('before'), noticed=W('noticed'),
    reaction=W('reaction'), spokesman=W('spokesman'), said=W('said'), attack=W('attack'), helicopters=W('helicopters'),
    first=W('first'), time=W('time'), y1985=W('1985'), missiles=W('missiles'), fired=W('fired'), storm=W('storm'),
    landed=W('landed'), started=W('started'), fire=W('fire'),
    oh=W('oh'), even=W('even'), army=W('army'),
)
m = marks

# 1. hook: angelic "neutral" ding, stamp on invaded, two tallies
put(sfx, m['neutral'], ding(), 0.6)
put(sfx, m['invaded'] + 0.05, stamp(), 1.0)
put(sfx, m['invaded'] + 0.1, buzzer(), 0.6)
put(sfx, m['more'], thud(120), 0.6); put(sfx, m['once'] + 0.05, thud(120), 0.7)
# 2. 2007 march in the rain
put(sfx, m['y2007'] + 0.05, stamp(), 1.0)
put(sfx, CUTS[0], rain(CUTS[2] - CUTS[0] + 0.2), 0.55)
tc = m['about']
while tc < m['noticed']:
    put(sfx, tc, boot(), 0.45); tc += 0.33
for k in range(10): put(sfx, m['n170'] + k * 0.07, tick(), 0.8)
put(sfx, m['n170'] + 0.75, ding(), 0.4)
put(sfx, m['lost'] + 0.1, boing(), 0.7)
put(sfx, m['rain'], thunder() * 0.4, 0.5)
# 3. border: signpost thud, distance ticker, "noticed" record stop
put(sfx, m['into'], thud(80), 0.7)
for k in range(8): put(sfx, m['mile'] + k * 0.12, tick(), 0.7)
put(sfx, m['noticed'] + 0.05, slide_whistle(0.5, up=True), 0.9)
put(sfx, m['noticed'] + 0.3, stamp(), 0.8)
# 4. spokesman: shrug boing, helicopter thwop then buzzer
put(sfx, m['said'], boing() * 0.6, 0.6)
put(sfx, m['attack'] - 0.1, rotor(1.3), 0.8)
put(sfx, m['helicopters'] + 0.6, buzzer(), 0.9)
# 5. rewind to 1985
put(sfx, CUTS[3] + 0.1, scratch(), 1.0)
for k in range(22): put(sfx, m['first'] + k * 0.075, tick(), 0.7)
put(sfx, m['y1985'] + 0.1, stamp(), 1.0)
# 6. storm + missiles + forest fire
put(sfx, CUTS[4], rain(CUTS[5] - CUTS[4]), 0.4)
put(sfx, m['storm'] - 0.1, thunder(), 0.8)
put(sfx, m['fired'] - 0.1, launch(), 0.9)
put(sfx, m['landed'] + 0.25, boom(), 0.9)
put(sfx, m['started'], crackle(CUTS[5] - m['started'] + 0.3), 0.9)
# 7. no army: crickets + wind, then stamp
put(sfx, CUTS[5], cricket(endcard_start - CUTS[5]), 1.0)
put(sfx, CUTS[5], wind(endcard_start - CUTS[5]), 0.6)
put(sfx, m['army'] + 0.1, stamp(), 1.0)
# end card (same as File #002)
put(sfx, endcard_start - 0.1, whoosh(0.3), 0.6)
put(sfx, endcard_start + 0.25, boing(), 0.9)
put(sfx, endcard_start + 0.38, stamp(), 1.0)
for i, (mm, d) in enumerate([(67, 0.12), (67, 0.12), (72, 0.9)]):
    put(sfx, endcard_start + 0.7 + [0, 0.13, 0.27][i], chord(mm, d), 0.9)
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
