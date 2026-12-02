"""Next Door Part 2: the recorded voice (public/next-door-2/voice.mp3) + synthesized SFX + drone.
Phrase times in lines.tsv come from silence detection on the voice. Each phrase is placed in order,
keeping the recording's own gaps, plus EXTRA_PAUSE where a sound needs room (knocks, the final reveal).
Writes ../public/next-door-2/{audio.wav,words.json,timing.json}."""
import json, os, re, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; OFFSET = 0.9; TAIL = 2.6
rng = np.random.default_rng(21)
EXTRA_PAUSE = {"p09": 0.25, "p19": 0.4, "p24": 1.9, "p36": 1.8}   # after these phrases
MOM = {"p20", "p21", "p22", "p23"}   # the voicemail: played through a phone speaker

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def env(n, a=0.005, d=0.2): t = np.arange(n)/SR; return np.minimum(1, t/a) * np.exp(-t/d)
def load(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).astype(np.float64)
    return a
def trim(a):
    i = np.where(np.abs(a) > 0.01)[0]; return a[max(0, i[0]-int(.03*SR)): i[-1]+int(.08*SR)]
def phone_voice(a):
    """voicemail: narrow band, a little crushed, faint line noise"""
    x = bp(a, 320, 3300, 4)
    x = np.tanh(x * 3.2) / np.tanh(3.2)
    x = x + bp(rng.standard_normal(len(x)), 400, 5000) * 0.012
    return x * 0.8

rows = [l.rstrip('\n').split('\t') for l in open('lines.tsv') if l.strip() and not l.startswith('#')]
text = {r[0]: r[3] for r in rows}
full = load('../public/next-door-2/voice.mp3')
full = full / (np.abs(full).max() + 1e-9) * 0.9
clips, phrases = [], []
shift, prev_end = OFFSET, None
for pid, s0, e0, _ in rows:
    s0, e0 = float(s0), float(e0)
    a = full[int(max(0, s0 - .04)*SR):int((e0 + .08)*SR)]
    if pid in MOM: a = phone_voice(a)
    at = s0 + shift
    clips.append((at - .04, a)); phrases.append((pid, round(at, 3), round(e0 + shift, 3)))
    shift += EXTRA_PAUSE.get(pid, 0)
P = {p: (s, e) for p, s, e in phrases}
dur = phrases[-1][2] + TAIL; N = int(dur * SR)
vo = np.zeros(N); sfx = np.zeros(N); bed = np.zeros(N)
def put(buf, at, x, g=1.0):
    i = int(at*SR); x = x[:max(0, N-i)]; buf[i:i+len(x)] += x*g
for st, a in clips: put(vo, st, a)

# words spread inside each phrase by syllables
def weight(w):
    core = re.sub(r"[^A-Za-z0-9']", "", w)
    return max(1, len(re.findall(r"[aeiouy]+", core.lower()))) + len(core) * 0.08
words = []
for pid, s, e in phrases:
    ws = text[pid].split(); wt = [weight(w) for w in ws]; tot = sum(wt); t = s
    for w, k in zip(ws, wt):
        d = (e - s) * k / tot; words.append(dict(text=w, start=round(t, 3), end=round(t + d, 3), line=pid)); t += d

# ---------- SFX ----------
def tone(f, d, a=.004, dec=.35):
    n = int(d*SR); tt = np.arange(n)/SR
    return (np.sin(2*np.pi*f*tt) + .3*np.sin(2*np.pi*f*2*tt) + .12*np.sin(2*np.pi*f*3.98*tt)) * env(n, a, dec)
def ring_cycle():
    """a gentle generic ringtone phrase: four soft mallet notes"""
    out = np.zeros(int(2.0*SR))
    for k, (f, at) in enumerate([(659, 0), (784, .2), (988, .4), (784, .6), (659, 1.0), (784, 1.2), (988, 1.4)]):
        x = tone(f, .6); i = int(at*SR); out[i:i+len(x)] += x[:len(out)-i]
    return lp(out, 5000) * .5
def buzz(pulses=1, g=1.0):
    out = []
    for _ in range(pulses):
        n = int(.38*SR); tt = np.arange(n)/SR
        x = np.sign(np.sin(2*np.pi*155*tt)) * (0.6+0.4*np.sin(2*np.pi*31*tt))
        out += [lp(x, 900) * np.minimum(1, tt/.02) * np.minimum(1, (tt[-1]-tt)/.03), np.zeros(int(.16*SR))]
    return np.concatenate(out) * g
def knock():
    n = int(.45*SR); tt = np.arange(n)/SR
    body = (np.sin(2*np.pi*88*tt) + .55*np.sin(2*np.pi*176*tt) + .25*np.sin(2*np.pi*262*tt)) * env(n, .002, .085)
    click = lp(rng.standard_normal(n), 2200) * env(n, .001, .014)
    return lp(body*.9 + click*.7, 3000)
def pop(f=880):
    n = int(.25*SR); tt = np.arange(n)/SR
    return (np.sin(2*np.pi*f*tt) + .4*np.sin(2*np.pi*f*1.5*tt)) * env(n, .003, .06)
def boom(g=1.0):
    n = int(2.6*SR); tt = np.arange(n)/SR; f = 70*np.exp(-tt*0.6) + 28
    return (np.sin(2*np.pi*np.cumsum(f)/SR) * env(n, .01, .9) + lp(rng.standard_normal(n), 200)*env(n, .005, .25)*.6) * g
def creak(d=1.8):
    n = int(d*SR); tt = np.arange(n)/SR; f = 180 + 110*tt/d
    x = np.sin(2*np.pi*np.cumsum(f + 30*np.sin(2*np.pi*6*tt))/SR) * (0.5+0.5*rng.random(n))
    return bp(x, 150, 1800) * np.sin(np.linspace(0, np.pi, n))
def beep(): n = int(.5*SR); tt = np.arange(n)/SR; return np.sin(2*np.pi*1000*tt) * np.minimum(1, tt/.01) * np.minimum(1, (tt[-1]-tt)/.01)
def taps(t0, t1, k):
    for at in np.linspace(t0, t1, k):
        put(sfx, at + rng.random()*.04, hp(rng.standard_normal(int(.03*SR)), 2500)*env(int(.03*SR), .0005, .006), .25)

# phone lights up at "my phone lit up", rings until "Then it stopped."
stop = P["p16"][0] - 0.1
for at in np.arange(P["p09"][1] - 0.5, stop, 2.3):
    put(sfx, at, ring_cycle()[:int((stop-at)*SR)], .22); put(sfx, at, buzz(2)[:int(max(0, stop-at)*SR)], .2)
put(sfx, P["p08"][0], boom(.5), .35)                         # funeral
put(sfx, P["p17"][0]-.15, pop(990), .12)                     # voicemail notification
put(sfx, P["p20"][0]-.75, beep(), .06)                       # voicemail starts
put(sfx, P["p20"][0]-.2, bp(rng.standard_normal(int((P["p23"][1]-P["p20"][0]+.4)*SR)), 300, 4000), .01)
for i, dk in enumerate((.15, .9, 1.65)): put(sfx, P["p24"][1] + dk, knock(), .95)
taps(P["p25"][0]+.2, P["p26"][1]-.1, 11)
n = int(.35*SR); put(sfx, P["p26"][1]+.05, bp(rng.standard_normal(n), 900, 4000)*np.sin(np.linspace(0, np.pi, n))**2, .10)
put(sfx, P["p31"][0]+.2, creak(2.0), .14)
put(sfx, P["p33"][0]-.05, buzz(2), .32)
put(sfx, P["p35"][0]+.5, boom(), .55)
put(sfx, P["p36"][0]-.05, pop(740), .12); put(sfx, P["p36"][1]+.05, boom(.8), .45)

# drone bed: quieter under the voicemail, swells at the end
tt = np.arange(N)/SR
bed = (np.sin(2*np.pi*41*tt) + .5*np.sin(2*np.pi*41.6*tt) + .3*np.sin(2*np.pi*61.5*tt)) * .5 + lp(rng.standard_normal(N), 300) * .25
duck = np.interp(tt, [0, P["p20"][0]-.8, P["p20"][0]-.4, P["p23"][1], P["p23"][1]+.5, dur], [1, 1, .3, .3, 1, 1])
swell = np.interp(tt, [0, 1.5, P["p33"][0], P["p35"][1], dur-1, dur], [.6, 1, 1, 1.9, 1.9, .5])
bed *= .05 * duck * swell

mix = vo + sfx + bed
mix = mix / max(1, np.abs(mix).max() / .97)
os.makedirs("../public/next-door-2", exist_ok=True)
sf.write("../public/next-door-2/audio.wav", mix.astype(np.float32), SR)
json.dump(words, open("../public/next-door-2/words.json", "w"), indent=0)
json.dump(dict(phrases={p: [s, e] for p, s, e in phrases}, duration=round(dur, 2)), open("../public/next-door-2/timing.json", "w"), indent=1)
print("ok", round(dur, 2), len(words))
for p, s, e in phrases: print(p, s, e, text[p])
