"""python assemble.py [--fps 8] [--w 1280] [--out ../out/draft.mp4]: frames of out/draft + voice, music and effects -> one film. Missing frames hold the previous one."""
import os, json, subprocess, argparse, glob, shutil
A = argparse.ArgumentParser(); A.add_argument("--fps", type=int, default=8); A.add_argument("--w", type=int, default=1280); A.add_argument("--out", default=None); A.add_argument("--src", default=None); a = A.parse_args()
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, ".."); AU = os.path.join(R, "audio"); T = json.load(open(os.path.join(AU, "timeline.json"))); D = T["total"]; src = a.src or os.path.join(R, "out/draft"); out = a.out or os.path.join(R, "out/marathon-draft.mp4")
# ---- sound: (file, start, length, volume, fade)
SFX = [("crowd", 0, 14.6, .20, .8), ("crowd", 14.6, 8.5, .34, .8), ("fanfare", 35.7, 3.6, .30, .6), ("crowd", 81.0, 13.4, .40, .5), ("fanfare", 81.6, 5, .30, 1), ("crowd", 105.8, 2.1, .36, .1), ("car", 62.8, 5.3, .30, .4), ("car", 97.2, 5.2, .34, .3), ("fall", 143.0, 2, .5, .4), ("wind", 144.2, 8, .25, .8), ("snore", 194.6, 6.5, .34, .8), ("lullaby", 193.9, 7, .26, 1), ("crowd", 209.6, .9, .3, .5), ("glass", 224.9, 1.3, .22, .4), ("stagger", 237.0, 4.2, .34, .5), ("wind", 251.1, 4.4, .25, .6), ("crowd", 255.5, 13.2, .34, .8), ("crowd", 277.8, 5.8, .36, .6), ("fanfare", 278.6, 4, .26, .8), ("sfx-ding", 289.2, 1.4, .4, .2)] + \
      [("gavel", t, 1.2, v, .3) for t, v in ((28.35, .30), (29.75, .30), (30.95, .34), (31.50, .34), (32.05, .34), (36.88, .5), (74.0, .34), (112.4, .55), (113.9, .55), (119.8, .34), (153.0, .3), (164.4, .34), (201.6, .5), (301.5, .6))] + [("sfx-whoosh", t, 1.0, .20, .2) for t in (6.8, 23.05, 73.75, 119.54, 164.13, 209.6, 268.74)]
I, F, M = [], [], []
def add(p, t, L, v, fade=.3, loop=False):
    k = len(I); I.append((["-stream_loop", "-1"] if loop else []) + ["-i", p]); F.append(f"[{k}:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=0:{L},asetpts=PTS-STARTPTS,afade=t=in:d={min(.05, L / 4)},afade=t=out:st={max(0, L - fade)}:d={fade},volume={v},adelay={int(t * 1000)}:all=1[a{k}]"); return f"[a{k}]"
V = [add(os.path.join(AU, s["file"]), s["start"], s["end"] - s["start"] + .05, 1.0, .02) for s in T["sections"]]
B = [add(os.path.join(AU, "sfx", n + ".mp3"), t, L, v, f) for n, t, L, v, f in SFX]; mu = add(os.path.join(AU, "sfx/music.mp3"), 0, D, .30, 2.5, True)
F.append("".join(V) + f"amix=inputs={len(V)}:normalize=0,asplit=2[vo][key]"); F.append(mu + "[key]sidechaincompress=threshold=0.02:ratio=5:attack=60:release=500[mus]"); F.append("".join(B) + f"amix=inputs={len(B)}:normalize=0[fx]"); F.append(f"[vo][mus][fx]amix=inputs=3:normalize=0,alimiter=limit=.95,loudnorm=I=-15:TP=-1.5:LRA=9,apad,atrim=0:{D}[out]")
wav = os.path.join(R, "out/mix.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y"] + sum(I, []) + ["-filter_complex", ";".join(F), "-map", "[out]", "-ar", "44100", wav], check=True)
# ---- picture
N = int(D * a.fps); seq = os.path.join(R, "out/seq"); shutil.rmtree(seq, ignore_errors=True); os.makedirs(seq); last = None; miss = []
for n in range(N):
    p = next((q for q in (os.path.join(src, "f%05d%s" % (n, e)) for e in (".png", ".jpg")) if os.path.exists(q)), None)
    if p is None: miss.append(n)
    last = p or last
    if last: os.symlink(os.path.abspath(last), os.path.join(seq, "%05d.img" % n))
if not last: raise SystemExit("no frames")
first = min(int(f[:5]) for f in os.listdir(seq)); f0 = os.readlink(os.path.join(seq, "%05d.img" % first)); [os.symlink(f0, os.path.join(seq, "%05d.img" % n)) for n in range(first)]
# mixed png/jpg: feed decoded frames
import cv2
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{a.w}x{a.w * 9 // 16}", "-r", str(a.fps), "-i", "-", "-i", wav, "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
for n in range(N): ff.stdin.write(cv2.resize(cv2.imread(os.readlink(os.path.join(seq, "%05d.img" % n))), (a.w, a.w * 9 // 16), interpolation=cv2.INTER_CUBIC).tobytes())
ff.stdin.close(); ff.wait(); print("frames %d, missing %d %s" % (N, len(miss), (miss[:3], miss[-3:]) if miss else ""), "->", out)
