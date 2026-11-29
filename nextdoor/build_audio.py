"""Next Door: voiceover + synthesized SFX + drone.
Phrase times come from silence detection on the voice (whisper models are not reachable here),
words are spread inside each phrase by length.
Writes ../public/next-door/{audio.wav,words.json,timing.json}."""
import json, re, numpy as np, soundfile as sf, subprocess
from scipy.signal import butter, sosfilt
SR = 48000; TAIL = 2.4
rng = np.random.default_rng(11)

# id, start, end, text  (seconds in voice.mp3)
PHRASES = [
 ("p01", 0.12, 1.72, "At 2:14 a.m.,"), ("p02", 2.17, 3.19, "I got a text."), ("p03", 3.68, 4.80, "From my own number."),
 ("p04", 5.28, 7.05, "“Don't open the door when they knock.”"),
 ("p05", 7.54, 8.89, "I thought it was a glitch."), ("p06", 9.35, 10.50, "Then I saw the date."), ("p07", 11.01, 11.59, "Tomorrow."),
 ("p08", 12.07, 13.05, "At 3:00,"), ("p09", 13.30, 14.16, "someone knocked."), ("p10", 14.67, 15.79, "Three slow knocks."),
 ("p11", 16.26, 17.21, "I didn't move."), ("p12", 17.72, 18.70, "Through the peephole..."), ("p13", 19.00, 19.55, "nobody."),
 ("p14", 19.99, 21.26, "Just the hallway light,"), ("p15", 21.55, 22.09, "flickering."),
 ("p16", 22.56, 23.91, "My phone buzzed again."), ("p17", 24.37, 24.71, "“Good."), ("p18", 25.22, 25.94, "You listened.”"),
 ("p19", 26.45, 27.35, "I typed back:"), ("p20", 27.67, 28.44, "“Who is this?”"),
 ("p21", 28.89, 30.50, "The answer came instantly."), ("p22", 30.92, 31.28, "“You."), ("p23", 31.77, 33.14, "Eleven hours from now.”"),
 ("p24", 33.60, 34.33, "In the morning,"), ("p25", 34.56, 36.44, "my neighbor across the hall was gone."),
 ("p26", 36.91, 38.12, "His door wide open."), ("p27", 38.62, 40.51, "Coffee still warm on the table."),
 ("p28", 41.02, 44.67, "The police said the camera showed him opening his door at 3 a.m."),
 ("p29", 45.12, 45.67, "And then..."), ("p30", 45.96, 47.29, "just an empty hallway."),
 ("p31", 47.77, 48.49, "That night,"), ("p32", 48.71, 49.80, "a new message came."),
 ("p33", 50.26, 50.82, "“Tomorrow,"), ("p34", 51.01, 51.95, "whatever happens,"), ("p35", 52.23, 53.83, "don't answer when Mom calls.”"),
 ("p36", 54.28, 56.05, "My mom died four years ago."), ("p37", 56.53, 57.82, "Follow for Part 2."),
]
SPOKEN = {"2:14": 3, "a.m.,": 2, "a.m.": 2, "3:00,": 2, "3": 1}

def weight(w):
    if w in SPOKEN: return SPOKEN[w]
    core = re.sub(r"[^A-Za-z0-9']", "", w)
    return max(1, len(re.findall(r"[aeiouy]+", core.lower()))) + len(core) * 0.08

words = []
for pid, s, e, text in PHRASES:
    ws = text.split(); wt = [weight(w) for w in ws]; tot = sum(wt); t = s
    for w, k in zip(ws, wt):
        d = (e - s) * k / tot
        words.append(dict(text=w, start=round(t, 3), end=round(t + d, 3), line=pid)); t += d

# --- voice ---
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "../public/next-door/voice.mp3", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
vo = np.frombuffer(raw, np.float32).astype(np.float64)
dur = PHRASES[-1][2] + TAIL; N = int(dur * SR)
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
vo = vo / (np.abs(vo).max() + 1e-9) * 0.89
sfx = np.zeros(N); bed = np.zeros(N)

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def env(n, a=0.005, d=0.2): t = np.arange(n)/SR; return np.minimum(1, t/a) * np.exp(-t/d)
def put(buf, at, x, g=1.0):
    i = int(at*SR); x = x[:max(0, N-i)]; buf[i:i+len(x)] += x*g
P = {p[0]: (p[1], p[2]) for p in PHRASES}

def knock():
    n = int(.45*SR); tt = np.arange(n)/SR
    body = (np.sin(2*np.pi*88*tt) + .55*np.sin(2*np.pi*176*tt) + .25*np.sin(2*np.pi*262*tt)) * env(n, .002, .085)
    click = lp(rng.standard_normal(n), 2200) * env(n, .001, .014)
    return lp(body*.9 + click*.7, 3000)
def buzz(pulses=2, g=1.0):
    out = []
    for _ in range(pulses):
        n = int(.38*SR); tt = np.arange(n)/SR
        x = np.sign(np.sin(2*np.pi*155*tt)) * (0.6+0.4*np.sin(2*np.pi*31*tt))
        out += [lp(x, 900) * np.minimum(1, tt/.02) * np.minimum(1, (tt[-1]-tt)/.03), np.zeros(int(.16*SR))]
    return np.concatenate(out) * g
def pop(f=880):
    n = int(.25*SR); tt = np.arange(n)/SR
    return (np.sin(2*np.pi*f*tt) + .4*np.sin(2*np.pi*f*1.5*tt)) * env(n, .003, .06)
def boom(g=1.0):
    n = int(2.6*SR); tt = np.arange(n)/SR; f = 70*np.exp(-tt*0.6) + 28
    return (np.sin(2*np.pi*np.cumsum(f)/SR) * env(n, .01, .9) + lp(rng.standard_normal(n), 200)*env(n, .005, .25)*.6) * g
def static(d, g): n = int(d*SR); return bp(rng.standard_normal(n), 700, 6000) * g
def hum(d, g):
    n = int(d*SR); tt = np.arange(n)/SR
    x = np.sign(np.sin(2*np.pi*120*tt)) * .3 + np.sin(2*np.pi*240*tt) * .2
    gate = np.repeat(rng.random(int(d*14)+1) > .3, int(SR/14)+1)[:n].astype(float)
    crack = bp(rng.standard_normal(n), 2000, 7000) * (1-gate) * .8
    return (lp(x, 1500) * (0.4 + 0.6*gate) + crack) * g

put(sfx, 1.82, buzz(2), .32)                       # text arrives
put(sfx, P["p04"][0]-.05, pop(990), .10)
for k in (14.22, 15.0, 15.82): put(sfx, k, knock(), .95)   # three slow knocks
put(sfx, 19.75, hum(2.75, .05))                   # flickering hallway light
put(sfx, 22.95, buzz(2), .30)
put(sfx, P["p17"][0]-.04, pop(990), .10)
for i, k in enumerate(np.linspace(26.6, 27.55, 9)): put(sfx, k, hp(rng.standard_normal(int(.03*SR)), 2500)*env(int(.03*SR), .0005, .006), .25)
n = int(.35*SR); put(sfx, 28.5, bp(rng.standard_normal(n), 900, 4000)*np.sin(np.linspace(0, np.pi, n))**2, .10)   # send swoosh
put(sfx, P["p22"][0]-.05, pop(740), .12); put(sfx, P["p22"][0]-.02, boom(), .55)
n = int(1.5*SR); tt = np.arange(n)/SR; f = 210 + 90*tt/1.5      # door creak
put(sfx, 36.95, bp(np.sin(2*np.pi*np.cumsum(f + 25*np.sin(2*np.pi*7*tt))/SR) * (0.5+0.5*rng.random(n)), 150, 1800) * np.sin(np.linspace(0, np.pi, n)), .10)
put(sfx, 41.0, static(4.1, .018))                 # CCTV hiss
put(sfx, 45.05, static(.9, .09) * (np.random.default_rng(3).random(int(.9*SR)) > .5))
put(sfx, P["p30"][0]-.02, boom(.6), .35)
put(sfx, 49.85, buzz(2), .30); put(sfx, P["p33"][0]-.05, pop(990), .10)
put(sfx, P["p36"][0]-.05, boom(), .6)
for k in np.arange(56.45, dur-.3, 1.15): put(sfx, k, buzz(1), .26)   # Mom calling

# drone bed
tt = np.arange(N)/SR
bed = (np.sin(2*np.pi*43*tt) + .5*np.sin(2*np.pi*43.7*tt) + .3*np.sin(2*np.pi*64.5*tt)) * .5 + lp(rng.standard_normal(N), 300) * .25
duck = np.interp(tt, [0, 33.4, 34.2, 40.8, 41.4, dur], [1, 1, .35, .35, 1, 1])
swell = np.interp(tt, [0, 1.5, 53.9, 54.3, 57.5, dur], [0, 1, 1, 1.8, 1.8, .6])
bed *= .045 * duck * swell

mix = vo + sfx + bed
mix = mix / max(1, np.abs(mix).max() / .97)
sf.write("../public/next-door/audio.wav", mix.astype(np.float32), SR)
json.dump(words, open("../public/next-door/words.json", "w"), indent=0)
json.dump(dict(phrases={p[0]: [p[1], p[2]] for p in PHRASES}, duration=round(dur, 2)), open("../public/next-door/timing.json", "w"), indent=1)
print("ok", round(dur, 2), len(words))
