"""Builds the ABSURD #1 soundtrack: narration, synthesized SFX and a light pizzicato bed.
Writes ../public/absurd-01/{audio.wav,words.json,timing.json}."""
import json, os, re, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; OFFSET = 0.5; ENDCARD = 3.0
rng = np.random.default_rng(12)

def load(p):
    a, s = sf.read(p)
    if a.ndim > 1: a = a.mean(1)
    i = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, i[0]-int(.03*s)): i[-1]+int(.08*s)]
    n = int(len(a) * SR / s)
    return np.interp(np.linspace(0, len(a)-1, n), np.arange(len(a)), a)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def env(n, a=0.005, d=0.2):
    t = np.arange(n)/SR; return np.minimum(1, t/a) * np.exp(-t/d)

rows = [l.rstrip('\n').split('\t') for l in open('lines.tsv') if l.strip()]
segs, t, clips = [], OFFSET, []
for id_, voice, speed, pause, text in rows:
    a = load(f'assets/vo-lines/{id_}.wav')
    segs.append(dict(id=id_, voice=voice, text=text, start=t, end=t+len(a)/SR))
    clips.append((t, a)); t += len(a)/SR + float(pause)
vo_end = segs[-1]['end']
end = vo_end + 0.4 + ENDCARD
N = int(end * SR)
vo = np.zeros(N); sfx = np.zeros(N); bed = np.zeros(N)
for st, a in clips: i = int(st*SR); vo[i:i+len(a)] += a

def put(buf, at, x, g=1.0):
    i = int(at*SR); x = x[:max(0, N-i)]; buf[i:i+len(x)] += x*g
def seg(id_): return next(s for s in segs if s['id'] == id_)
def tone(f, d, a=.005, dec=.3, harm=(1, .3, .1)):
    n = int(d*SR); tt = np.arange(n)/SR
    return sum(h*np.sin(2*np.pi*f*(k+1)*tt) for k, h in enumerate(harm)) * env(n, a, dec)

# --- SFX ---
# starting pistol right as his name lands
n = int(.5*SR); put(sfx, seg('02')['start']+0.15, hp(rng.standard_normal(n), 400)*env(n, .0005, .06), .5)
# heat shimmer hiss under "brutally hot"
n = int(3.0*SR); put(sfx, seg('03')['start'], bp(rng.standard_normal(n), 3000, 9000)*np.sin(np.linspace(0, np.pi, n))**2, .03)
# knock on the door
for k in (0, .22): put(sfx, seg('04')['end']-0.45+k, tone(110, .3, .002, .06, (1, .6)) + lp(rng.standard_normal(int(.3*SR)), 2500)*env(int(.3*SR), .001, .012)*.6, .7)
# glug glug (water)
for k in range(4):
    n = int(.14*SR); tt = np.arange(n)/SR; f = 300 + 500*tt/.14
    put(sfx, seg('05')['end']+0.05+k*.16, np.sin(2*np.pi*np.cumsum(f)/SR)*env(n, .01, .05), .25)
# couch flop
n = int(.5*SR); put(sfx, seg('06')['end']-0.1, lp(rng.standard_normal(n), 400)*env(n, .01, .12), .6)
# snore: two breaths around "And fell asleep"
def snore(d=1.1):
    n = int(d*SR); tt = np.arange(n)/SR
    buzz = np.sign(np.sin(2*np.pi*(70+10*np.sin(2*np.pi*.8*tt))*tt)) * lp(rng.standard_normal(n), 900)
    return lp(buzz, 700) * np.sin(np.linspace(0, np.pi, n))**1.5
put(sfx, seg('07')['end']+0.0, snore(), .35)
# rooster-ish morning whistle (cartoon slide up) + clock ding
n = int(.6*SR); tt = np.arange(n)/SR; f = 600+900*(tt/.6)**2
put(sfx, seg('08')['start']-0.05, np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.linspace(0, np.pi, n)), .12)
# sneaking-off tiptoes under "went home"
for k in range(5): put(sfx, seg('09')['start']+1.9+k*.28, tone(900+120*(k % 2), .12, .002, .03, (1,)), .12)
# rubber stamp MISSING
n = int(.45*SR); tt = np.arange(n)/SR
put(sfx, seg('10')['start']+1.2, np.sin(2*np.pi*60*tt)*env(n, .002, .09) + lp(rng.standard_normal(n), 1500)*env(n, .001, .03)*.8, .8)
# calendar pages flipping fast across "fifty years"
for k in range(18):
    n = int(.06*SR); put(sfx, seg('11')['start']+0.6+k*.11, bp(rng.standard_normal(n), 1500, 6000)*env(n, .002, .02), .12)
# record scratch before 1967
n = int(.35*SR); tt = np.arange(n)/SR; f = 1200-900*tt/.35
put(sfx, seg('12')['start']-0.32, bp(np.sin(2*np.pi*np.cumsum(f)/SR)+.5*rng.standard_normal(n), 300, 4000)*np.sin(np.linspace(0, np.pi, n)), .18)
# crowd cheer at the finish line
c0 = seg('13')['start']+1.6; n = int(3.2*SR); tt = np.arange(n)/SR
cheer = bp(rng.standard_normal(n), 400, 3500) * (0.6+0.4*np.abs(np.sin(2*np.pi*3.1*tt))) * np.minimum(1, tt/.4) * np.exp(-np.maximum(0, tt-1.6)/0.8)
put(sfx, c0, cheer, .09)
# drumroll under "His final time?", then ticking timer through the readout
d0 = seg('14')['start']; n = int((seg('15')['start']-d0)*SR)
roll = hp(rng.standard_normal(n), 200)*(0.5+0.5*np.sin(2*np.pi*22*np.arange(n)/SR)) * np.linspace(.3, 1, n)
put(sfx, d0, lp(roll, 3000), .07)
k = seg('15')['start']
while k < seg('15')['end']: put(sfx, k, tone(1800, .03, .001, .008, (1,)), .12); k += 0.25
# final ding
put(sfx, seg('15')['end']+0.05, tone(1320, 1.4, .002, .5, (1, .4, .2)), .25)
# end card sting
put(sfx, vo_end+0.4, tone(523.25, 1.2, .003, .35) + tone(659.25, 1.2, .003, .35) + tone(783.99, 1.2, .003, .45), .18)

# --- bed: bouncy pizzicato loop, ducks under the 50-year / 1967 turn ---
bpm = 112; beat = 60/bpm
prog = [(196.0, 246.94, 293.66), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66)]
pattern = [0, 2, 1, 2, 0, 2, 1, 2]
music_end = vo_end + 0.3
k = 0; tb = 0.0
while tb < music_end:
    chord = prog[(k // 8) % 4]
    f = chord[pattern[k % 8]] * (2 if k % 8 in (2, 6) else 1)
    put(bed, tb, tone(f, .35, .002, .09, (1, .35, .12)), .35)
    if k % 2 == 0: put(bed, tb, tone(chord[0]/2, .3, .003, .12, (1, .2)), .4)
    k += 1; tb += beat/2
# gentle overall level, a dip under the missing-person beat (10-11) and before 1967
gain = np.ones(N)*0.16
for a, b, g in ((seg('10')['start'], seg('11')['end'], 0.07), (seg('14')['start'], seg('15')['end'], 0.08)):
    i0, i1 = int(a*SR), int(b*SR); gain[i0:i1] = g
gain = lp(gain, 3)
bed *= gain
bed[int(music_end*SR):] *= 0

mix = vo*1.0 + sfx + bed
mix = np.tanh(mix*1.1) * 0.9
os.makedirs('../public/absurd-01', exist_ok=True)
sf.write('../public/absurd-01/audio.wav', mix.astype(np.float32), SR)

# word timings: spread each line's time across its words by character count
SUBS = [('fifty-four', '54'), ('nineteen twelve', '1912'), ('thirty kilometers', '30 km'), ('nineteen sixty-seven', '1967'),
        ('seventy-five', '75'), ('fifty', '50'), ('eight months', '8 months'), ('six days', '6 days'), ('five hours', '5 hours'),
        ('thirty-two minutes', '32 minutes'), ('twenty point three seconds', '20.3 seconds'), ('six children', '6 children'),
        ('ten grandchildren', '10 grandchildren')]
words = []
for s in segs:
    toks = s['text'].split()  # time the words as spoken, then merge spoken numbers into digits
    w = np.array([len(re.sub(r'\W', '', x))+1.5 for x in toks]); w = w/w.sum()
    cur = s['start']; dur = s['end']-s['start']; timed = []
    for tok, f in zip(toks, w): timed.append([tok, cur, cur+f*dur]); cur += f*dur
    i = 0
    while i < len(timed):
        for a, b in SUBS:
            n = len(a.split()); chunk = ' '.join(x[0] for x in timed[i:i+n])
            core = re.sub(r'[^\w\s-]', '', chunk).lower()
            if core == a:
                tail = re.sub(r'^[\w\s-]+', '', chunk)
                timed[i:i+n] = [[b + tail, timed[i][1], timed[i+n-1][2]]]; break
        i += 1
    for tok, a, b in timed:
        words.append(dict(text=tok, start=round(a, 3), end=round(b, 3), line=s['id']))
json.dump(words, open('../public/absurd-01/words.json', 'w'), indent=0)
json.dump(dict(lines={s['id']: [round(s['start'], 3), round(s['end'], 3)] for s in segs},
               endCardStart=round(vo_end+0.4, 3), duration=round(end, 3)),
          open('../public/absurd-01/timing.json', 'w'), indent=1)
print('duration', round(end, 2))
