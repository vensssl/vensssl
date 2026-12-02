"""Get Up: music-only score (no narration).  Run from getup/: python3 build_audio.py
Writes ../public/getup/audio.wav and timing.json (beat-locked events the scenes read)."""
import json, os, sys; sys.path.insert(0, '../scripts')
from audiokit import *

BPM = 120; B = 60/BPM                      # one beat = 0.5 s, one bar = 2 s
DUR = 29.0; N = int(DUR*SR)
ev = dict(
    bpm=BPM, run=2.0,
    falls=[4.0, 6.0, 8.0, 11.5, 12.5, 13.5],  # three group falls, then the last one alone
    alone=10.0, spin=[14.5, 16.0], rise=16.0,
    cards=[17.0, 18.5, 20.5, 22.0, 23.5, 25.0, 26.5],
)
ev['hits'] = ev['falls'] + ev['cards']
out = np.zeros(N)
def put(at, x, g=1.0):
    i = int(at*SR)
    if 0 <= i < N: m = min(len(x), N-i); out[i:i+m] += x[:m]*g

# score: dark A minor epic bed, strings -> bass pulse -> thin out when one is left -> full drums for the montage
bed = epic_bed(N, prog='am', bpm=BPM, levels=[(0, 0), (2.0, 1), (10.0, 0), (11.5, 2), (17.0, 3)], climax=17.0, hits=[17.0])
out += bed * 1.5

# phonk layer for the montage: distorted 808 with slides + cowbell riff
def bell(f, d=.28):
    n = int(d*SR); tt = np.arange(n)/SR
    x = np.sign(np.sin(2*np.pi*f*tt)) + np.sign(np.sin(2*np.pi*f*1.48*tt))
    return bp(x, 500, 4000) * env(n, .001, .07)
def b808(f, d=0.9, slide=0.0):
    n = int(d*SR); tt = np.arange(n)/SR
    fr = f*(1 + slide*np.clip(tt/0.12, 0, 1)) * (1 + 0.6*np.exp(-tt*40))
    x = np.sin(2*np.pi*np.cumsum(fr)/SR)
    return np.tanh(2.5*x) * env(n, .002, .45)
riff = ['A5', 'C6', 'E5', 'A5', 'G5', 'E5', 'D5', 'E5']
for k, t in enumerate(np.arange(17.0, DUR - 1.0, B/2)):
    if k % 8 in (0, 3, 6) or k % 16 == 13: put(t, bell(hz(riff[k % 8])), .09)
for k, t in enumerate(np.arange(17.0, DUR - 1.0, 2*B)):
    put(t, b808(hz(['A1', 'A1', 'F1', 'G1'][k % 4]), .95, slide=-.15 if k % 4 == 3 else 0), .28)

# sound design for the parable
for t in np.arange(2.0, 10.0, 0.21):
    if not any(f - .05 < t < f + 1.1 for f in ev['falls'][:3]): put(t, step(), .1)
for t in ev['falls']: put(t - .05, whoosh(.3, 300, 2000), .05); put(t + .25, thud(), .55)
for t in ev['falls'][3:]: put(t + .55, whoosh(.45, 400, 3000), .04)
put(10.0, clunk(), .35)                        # the others' lights go out
a, b = ev['spin']; t = a; k = 0
while t < b: put(t, tick(), .25); t += max(.035, .16 - .014*k); k += 1
put(15.6, riser(1.4), .08); put(ev['rise'], boom(), .5)
for t in ev['cards']: put(t - .12, whoosh(.25, 900, 6000), .06); put(t, bigkick(), .35)

out *= np.clip((DUR - np.arange(N)/SR)/1.5, 0, 1)
mix = np.tanh(out*1.1)*0.89
os.makedirs('../public/getup', exist_ok=True)
sf.write('../public/getup/audio.wav', mix.astype(np.float32), SR)
json.dump(dict(events=ev, duration=DUR), open('../public/getup/timing.json', 'w'), indent=1)
print('duration', DUR, 'peak', float(np.abs(mix).max()))
