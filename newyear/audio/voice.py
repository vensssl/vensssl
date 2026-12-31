"""newyear.mp3 (never touched) -> voice.wav + words.json.  10 % quicker at the same pitch; the pause before the last line is made exactly long enough for the whale."""
import os, json, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 48000; T = 1.10; LEAD, HAPPY = .0, 11.0
W = "Everyone from the Absurd Archive came to one party! The orangutan escaped to be here. The robbers think they're invisible. And the baboon is in charge of fireworks. Happy New Year! Stay absurd!".split()
S = [.16, .72, .88, .96, 1.44, 1.92, 2.2, 2.4, 2.72, 3.68, 3.84, 4.72, 5.04, 5.2, 5.36, 6.32, 6.48, 6.96, 7.08, 7.52, 8.3, 8.36, 8.48, 9.36, 9.52, 9.76, 10.04, 10.32, 11.52, 11.84, 12.08, 12.88, 13.28]
E = [.64, .8, .92, 1.36, 1.84, 2.08, 2.32, 2.56, 3.4, 3.76, 4.48, 4.96, 5.12, 5.28, 5.68, 6.4, 6.88, 7.04, 7.2, 8., 8.32, 8.4, 9.32, 9.44, 9.6, 9.92, 10.16, 10.973, 11.76, 12., 12.6, 13.12, 13.95]
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "newyear.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy(); h = SR // 100; e = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1)); db = 20 * np.log10(e / e.max() + 1e-6)
on = np.where(db > -34)[0]; t0 = max(0, on[0] / 100 - .01)
q = [(i / 100) for i in range(len(db)) if db[i] > -36]; cut0 = max(x for x in q if x < 11.45); cut1 = min(x for x in q if x > cut0 + .08)
sil = []; st = None
for i, d in enumerate(db):
    if d < -36 and st is None: st = i
    if d >= -36 and st is not None:
        if i - st > 12: sil.append((st / 100, i / 100))
        st = None
print("speech starts", t0, "| fireworks ends", cut0, "| happy starts", cut1, "| silences", sil)
def tempo(x): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={T}:formant=preserved", "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).copy()
A, B = a[int(t0 * SR):int((cut0 + .12) * SR)].copy(), a[int((cut1 - .02) * SR):].copy(); n = int(.05 * SR); A[-n:] *= np.linspace(1, 0, n); A, B = tempo(A), tempo(B); 
if len(A) < SR: raise SystemExit("rubberband missing")
# the pilot's greetings, one voice in five languages, and the narrator's last words after them
GREET, STAY, END = 13.66, 19.78, 21.1; cs = 12.70
g = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "greetings.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy(); g = tempo(g[int(.03 * SR):]); g *= abs(A).max() / abs(g).max()
H = a[int((cut1 - .02) * SR):int(cs * SR)].copy(); H[-n:] *= np.linspace(1, 0, n); Z = a[int(cs * SR):].copy(); Z[:240] *= np.linspace(0, 1, 240); H, Z = tempo(H), tempo(Z); out = np.zeros(int((END + .5) * SR), np.float32)
for x, t in ((A, 0.), (H, HAPPY - .02 / T), (g, GREET), (Z, STAY)): i = int(t * SR); x = x[:len(out) - i]; out[i:i + len(x)] += x
m = lambda t: (t - t0) / T if t < 11.3 else HAPPY + (t - cut1) / T if t < cs else STAY + (t - cs) / T
w = [dict(t=x, s=round(float(max(0, m(s))), 3), e=round(float(m(e_)), 3)) for x, s, e_ in zip(W, S, E)]
GW = "¡Feliz Año Nuevo! С Новым годом! Frohes Neues Jahr! Bonne Année! Buon Anno!".split(); GS = [.07, .48, .72, 1.6, 1.68, 2.08, 2.96, 3.44, 3.80, 4.56, 4.80, 5.60, 5.92]; GE = [.40, .64, 1.32, 1.64, 2.0, 2.72, 3.36, 3.76, 4.28, 4.72, 5.32, 5.84, 6.64]
w = w[:-2] + [dict(t=x, s=round(GREET + (s - .03) / T, 3), e=round(GREET + (e_ - .03) / T, 3)) for x, s, e_ in zip(GW, GS, GE)] + w[-2:]; json.dump(w, open("words.json", "w"), ensure_ascii=False); print([(x["t"], x["s"]) for x in w[-18:]], "last word ends", w[-1]["e"])
f = SR // 24; ev = np.array([np.sqrt((g[i:i + f] ** 2).mean()) for i in range(0, len(g), f)]); ev = np.clip(ev / np.percentile(ev, 92), 0, 1); json.dump(dict(start=GREET, env=[round(float(x), 2) for x in ev]), open("talk.json", "w"))
from scipy.io import wavfile; wavfile.write("voice.wav", SR, (np.clip(out / abs(out).max() * .9, -1, 1) * 32767).astype(np.int16))
