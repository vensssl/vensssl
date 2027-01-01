"""Grade, word-by-word captions, sound.  python finish.py --out file.mp4 [--h 1280] [--stills t,t] [--fps 24]   DST=folder with rendered frames (missing odd frames are held)"""
import sys, os, json, re, subprocess, argparse, numpy as np, cv2; from concurrent.futures import ProcessPoolExecutor; from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from grade import grade; cv2.setNumThreads(1)
R = os.path.join(HERE, ".."); W, H, FPS = 1080, 1920, 24; DST = os.environ.get("DST", os.path.join(R, "out/final")); _c = eval(re.search(r"^_c = (\[.*?\])", open(os.path.join(HERE, "shots.py")).read(), re.M).group(1)); f_ = [round(x * FPS) / FPS for x in _c]; SH = list(zip(("wake", "egg", "forum", "nest", "plop", "eel", "home", "again"), f_, f_[1:])); END = f_[-1]
CAPY = dict(wake=330, egg=152, forum=190, nest=300, plop=1092, eel=185, home=178, again=330); CX = 500; CREAM, GOLD, DARK = (255, 246, 226), (255, 203, 52), (30, 17, 12); F = lambda s: ImageFont.truetype(os.path.join(R, "fonts/caption.ttf"), s); clean = lambda t: re.sub(r"[.,:“”?]", "", t).upper() + ("?" if t.endswith("?") else "")
words = json.load(open(os.path.join(R, "audio/words.json"))); G, cur = [], []
for w in words:  # short groups that end with the phrase
    cur.append(w); n = sum(len(x["t"]) + 1 for x in cur)
    if w["t"][-1] in ".,:?" or len(cur) == 3 or n > 15: G.append(cur); cur = []
if cur: G.append(cur)
def back(k): k = min(max(k, 0), 1) - 1; return 1 + 2.2 * k ** 3 + 1.2 * k ** 2
SPAN = []
for i, g in enumerate(G):
    nx = G[i + 1][0]["s"] if i + 1 < len(G) else END; a, b = g[0]["s"] - .03, min(g[-1]["e"] + .32, nx - .03); c = next((x for _, x, _ in SH if g[-1]["e"] - .06 <= x < b), b); SPAN.append((a, c, g))
def text_layer(p, t, shot):
    for a, b, g in SPAN:
        if not a <= t < b: continue
        size = 104; on = max([i for i, w in enumerate(g) if t >= w["s"] - .03] or [0]); T = [clean(w["t"]) for w in g]; f = F(size); sp = size * .26; ws = [f.getlength(x) for x in T]; k = min(1., 830 / (sum(ws) + sp * (len(T) - 1))); f = F(int(size * k)); ws = [f.getlength(x) for x in T]; sp *= k; x = CX - (sum(ws) + sp * (len(T) - 1)) / 2; y = CAPY[shot]
        for i, (q, w_) in enumerate(zip(T, ws)):
            if t >= g[i]["s"] - .05:  # every word pops in as it is spoken; the spoken one is gold
                z = .72 + .28 * back((t - g[i]["s"] + .05) / .13); fz = F(max(8, int(size * k * z * (1.06 if i == on else 1)))); d = ImageDraw.Draw(p); c = (x + w_ / 2, y); st = int(size * k * .12); d.text((c[0], c[1] + 9), q, font=fz, anchor="mm", fill=DARK, stroke_width=st, stroke_fill=DARK); d.text(c, q, font=fz, anchor="mm", fill=GOLD if i == on else CREAM, stroke_width=st, stroke_fill=DARK)
            x += w_ + sp
def frame(n):
    t = n / FPS; shot, s, e = next(x for x in SH if x[1] - 1e-6 <= t < x[2] - 1e-6); i = n - round(s * FPS); P = lambda j: f"{DST}/{shot}/{j:04d}.png"
    while i > 0 and not os.path.exists(P(i)): i -= 1
    im = cv2.imread(P(i)).astype(np.float32) / 255
    if im.shape[1] != W: im = np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1)
    im = grade(im, n % 7); p = Image.fromarray((im[..., ::-1] * 255 + .5).astype(np.uint8)); text_layer(p, t, shot); return p
def raw(a): n, h = a; p = frame(n); return (p if not h else p.resize((h * 9 // 16 // 2 * 2, h), Image.LANCZOS)).tobytes()
if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("--out"); A.add_argument("--h", type=int, default=0); A.add_argument("--stills"); A.add_argument("--crf", default="18"); A.add_argument("--jobs", type=int, default=4); a = A.parse_args()
    if a.stills: os.makedirs(os.path.join(R, "out/fin"), exist_ok=True); [frame(round(float(t) * FPS)).save(os.path.join(R, f"out/fin/{float(t):05.2f}.png")) for t in a.stills.split(",")]; sys.exit()
    N = round(END * FPS); w, h = (W, H) if not a.h else (a.h * 9 // 16 // 2 * 2, a.h); ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-i", os.path.join(R, "audio/mix.wav"), "-t", str(N / FPS), "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(a.jobs) as ex:
        for b in range(0, N, 32): [ff.stdin.write(x) for x in ex.map(raw, [(n, a.h) for n in range(b, min(N, b + 32))])]
    ff.stdin.close(); ff.wait(); print("done", a.out, N, "frames")
