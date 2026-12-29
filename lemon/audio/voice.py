"""lemon.mp3 (never touched) -> voice.wav + words.json.  Only silences are shortened, then the whole read is taken 8 % quicker at the same pitch."""
import os, json, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 48000; TEMPO = 1.08
SCRIPT = "These two men are robbing a bank. They think you can't see them. Their disguise? Lemon juice. Pittsburgh, 1995. Lemon juice makes invisible ink. So on your face, it makes you invisible. Obviously. One of them tests it. Juice. Polaroid. Click. He's not in the photo. So they rob two banks. No masks. He even smiles at the camera. His partner is caught in six days. But he stays free for three months. Then the tape airs on TV. Less than an hour later, he's arrested. Police show him the footage. He can't believe it. But I wore the juice. Tomorrow: a railway hires a baboon. His salary includes beer.".split()
S = [0, .32, .56, .88, 1.04, 1.32, 1.44, 2.32, 2.56, 2.88, 3.04, 3.28, 3.52, 4.16, 4.44, 5.44, 5.84, 6.8, 7.6, 9.36, 9.76, 10.08, 10.32, 10.88, 11.6, 11.84, 12, 12.24, 12.8, 13, 13.16, 13.48, 14.24, 15.44, 15.6, 15.76, 15.92, 16.4, 17.12, 18, 19.04, 20.88, 21.12, 21.36, 21.48, 21.6, 22.72, 22.88, 23.08, 23.28, 23.52, 24.4, 24.64, 25.52, 25.68, 26, 26.48, 26.6, 26.72, 27.68, 27.92, 28.32, 28.56, 28.84, 29.08, 29.28, 30.04, 30.16, 30.4, 30.72, 31.08, 31.28, 31.6, 32.56, 32.8, 32.96, 33.28, 33.6, 33.76, 34.72, 34.96, 35.12, 35.28, 35.52, 36.04, 36.24, 37.2, 37.6, 37.76, 37.88, 38, 38.84, 39.08, 39.36, 39.88, 41.08, 41.44, 41.6, 41.92, 42.08, 43.28, 44.28, 44.4, 45.04, 45.44, 45.52, 46.48, 46.8, 47.12, 47.6]
En = [.24, .4, .8, .96, 1.28, 1.36, 1.92, 2.48, 2.8, 2.96, 3.2, 3.44, 3.76, 4.32, 5.04, 5.76, 6.4, 7.52, 8.8, 9.68, 10, 10.24, 10.8, 11.28, 11.76, 11.92, 12.16, 12.72, 12.88, 13.12, 13.2, 13.84, 14.95, 15.52, 15.68, 15.84, 16.32, 16.64, 17.6, 18.6, 19.36, 21.04, 21.28, 21.44, 21.52, 22.15, 22.8, 22.96, 23.2, 23.44, 24.08, 24.56, 25.25, 25.6, 25.84, 26.4, 26.56, 26.64, 27.18, 27.84, 28.24, 28.4, 28.72, 28.96, 29.2, 29.76, 30.08, 30.32, 30.64, 30.96, 31.2, 31.44, 32.06, 32.72, 32.88, 33.2, 33.52, 33.68, 34.24, 34.88, 35.04, 35.2, 35.44, 36, 36.16, 36.72, 37.52, 37.68, 37.84, 37.92, 38.5, 38.96, 39.28, 39.76, 40.05, 41.2, 41.52, 41.84, 42, 42.64, 43.76, 44.32, 44.96, 45.36, 45.48, 46.1, 46.56, 47.04, 47.52, 47.97]
# measured silences (a, b) and how long each may stay, in source seconds
GAP = [(1.94, 2.335, .26), (3.72, 4.22, .32), (5.03, 5.395, .25), (6.28, 6.825, .32), (8.79, 9.17, .26), (11.28, 11.556, .22), (13.79, 14.18, .30), (14.89, 15.41, .34), (16.59, 17.086, .30), (17.57, 18.01, .34), (18.57, 19.034, .34), (19.34, 20.848, .56), (22.10, 22.68, .36), (24.05, 24.338, .22), (25.22, 25.548, .24), (27.14, 27.483, .28), (29.74, 30.026, .22), (32.02, 32.295, .24), (34.23, 34.482, .22), (36.69, 37.205, .28), (38.44, 38.779, .25), (40.035, 40.996, .60), (42.61, 43.266, .50), (43.75, 44.11, .28), (46.07, 46.42, .24)]
def warp(t):
    o = t
    for a, b, k in GAP: o -= max(0, min(t, b) - a) * (1 - k / (b - a))
    return o / TEMPO
assert len(S) == len(En) == len(SCRIPT), (len(S), len(En), len(SCRIPT)); words = [dict(t=w, s=round(warp(a), 3), e=round(warp(b), 3)) for w, a, b in zip(SCRIPT, S, En)]
if __name__ == "__main__":
    v = np.frombuffer(subprocess.run("ffmpeg -v error -i lemon.mp3 -ac 1 -ar 48000 -f f32le -".split(), capture_output=True, check=True).stdout, np.float32); out = []; p = 0.
    def piece(a, b): x = v[int(a * SR):int(b * SR)].copy(); n = int(.006 * SR); x[:n] *= np.linspace(0, 1, n) if a else 1; x[-n:] *= np.linspace(1, 0, n); return x
    for a, b, k in GAP: out.append(piece(p, a + k / 2)); p = b - k / 2
    out.append(piece(p, 48.1)); x = np.concatenate(out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={TEMPO}:pitchq=quality:formant=preserved:window=standard", "-c:a", "pcm_s24le", "voice.wav"], input=x.astype(np.float32).tobytes(), check=True); json.dump(words, open("words.json", "w"), indent=0)
    L = float(subprocess.run("ffprobe -v error -show_entries format=duration -of csv=p=0 voice.wav".split(), capture_output=True, text=True).stdout); print("script characters", len(" ".join(SCRIPT)), "| length", L, "expected", warp(48.1)); l = ""
    for w in words:
        l = l or f"{w['s']:6.2f} "; l += " " + w["t"]
        if w["t"][-1] in ".?:": print(l, f" -> {w['e']:.2f}"); l = ""
