"""Grade, bloom, opera-glass mask, captions, encode with sound.
python finish.py [--stills t,t] [--yt] [--out file.mp4] [--h 960]   DST=folder with rendered frames"""
import sys, os, json, re, subprocess, argparse, numpy as np, cv2, ast
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, ".."); W, H, FPS = 1080, 1920, 24; FULL = os.environ.get("DST", os.path.join(R, "out/final")); SRC = ast.literal_eval(re.search(r"^SRC = (\[.*\])", open(os.path.join(HERE, "shots.py")).read(), re.M).group(1)); f_ = [round(x / 1.08 * FPS) / FPS for _, x in SRC]; SH = [(n, a, b) for (n, _), a, b in zip(SRC, f_, f_[1:])]; END = SH[-1][2]
CAPY = dict(hook=205, station=235, market=215, whis=1390, ear=205, pull=1400, roll=215, lady=190, glass=250, moan=170, boss=235, capfix=200, w1=1400, l1=1400, w2=1400, l2=1400, peach=1400, stare=1400, shake=1400, coins=205, beer=205, stamp=1400, years=230, zero=250, octo=330); CX = 500
CREAM, GOLD, DARK = (255, 246, 226), (255, 203, 52), (30, 17, 12); HOT = {"BABOON", "PAYROLL", "BEER", "ZERO"}; words = json.load(open(os.path.join(R, "audio/words.json"))); F = lambda s: ImageFont.truetype(os.path.join(R, "fonts/caption.ttf"), s); clean = lambda t: re.sub(r"[.,:“”]", "", t).upper()
GROUP = "A baboon|is controlling|this train.|And he's on|the payroll.|South Africa,|1881.|A signalman|who lost|both legs|needs an|assistant.|At the market,|he finds Jack.|The train|whistles.|Jack pulls|the right lever.|Every time.|Then a posh|passenger looks|out the window.|And complains.|So the railway|bosses come|to test him.|Whistle.|Lever.|Whistle.|Lever.|He doesn't|miss one.|So they|don't fire him.|They|hire him.|Twenty cents|a day.|And half|a bottle|of beer|a week.|Nine years|on the job.|Reported|mistakes?|Zero.|Tomorrow:|an octopus|escapes|an aquarium.|Through|the drain.".split("|"); G, i = [], 0
for g in GROUP: n = len(g.split()); w = words[i:i + n]; assert " ".join(x["t"] for x in w) == g, (g, w); G.append(w); i += n
assert i == len(words); cut = lambda a, g, b: next((c for _, c, _ in SH if g[-1]["e"] - .25 <= c < b and c - a > .30), b); T_ = [(max(0, g[0]["s"] - .03), min(g[-1]["e"] + .30, G[k + 1][0]["s"] - .03) if k + 1 < len(G) else END, g) for k, g in enumerate(G)]; T_ = [(a, cut(a, g, b), g) for a, b, g in T_]
def back(k): k = min(max(k, 0), 1) - 1; return 1 + 2.4 * k ** 3 + 1.4 * k ** 2
def lay(img, tokens, cy, size, scale=1., cx=CX):
    f = [F(s) for _, _, s in tokens]; ws = [q.getlength(t) for q, (t, _, _) in zip(f, tokens)]; sp = size * .28; tw = sum(ws) + sp * (len(ws) - 1); k = min(1, 800 / tw); pad = 50; w, h = int(tw) + pad * 2, int(max(s for _, _, s in tokens) * 1.2) + pad * 2; L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for off, st in (((0, 8), True), ((0, 0), True), ((0, 0), False)):
        x = pad
        for (t, c, s), q, ww in zip(tokens, f, ws): d.text((x + off[0], h / 2 + off[1]), t, font=q, anchor="lm", fill=DARK if st else c, stroke_width=int(s * .11) if st else 0, stroke_fill=DARK); x += ww + sp
    scale *= k; L = L.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS); img.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)), L)
def text_layer(p, t, shot, s):
    if shot == "octo": lay(p, [("TOMORROW", GOLD, 128)], 205, 128, max(.05, back((t - s) / .22)))
    for a, b, g in T_:
        if a <= t < b and clean(g[0]["t"]) != "TOMORROW": c = [clean(x["t"]) for x in g]; big = " ".join(c) == "HIRE HIM"; tk = [(w, GOLD if big or w in HOT else CREAM, 112 if big or w in HOT else 92) for w in c]; lay(p, tk, CAPY[shot], 92, (.80 + .20 * back((t - a) / .15)))
_v = None
def setup():
    global _v
    if _v is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x - W / 2) / (W * .80)) ** 2 + ((y - H * .47) / (H * .68)) ** 2); rs = np.random.RandomState(1); og = np.minimum(np.hypot(x - 335, y - 960), np.hypot(x - 745, y - 960)); _v = ((1 - .36 * np.clip(r - .42, 0, 1) ** 1.6)[..., None], [cv2.GaussianBlur(rs.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * .010 for _ in range(6)], og)
    return _v
def frame(n, text=True):
    vig, gr, og = setup(); t = n / FPS; shot, s, e = next(x for x in SH if x[1] <= t + 1e-6 < x[2] - 1e-6); i = n - round(s * FPS); p0 = f"{FULL}/{shot}/{i:04d}.png"
    if not os.path.exists(p0): i -= i % 2; p0 = f"{FULL}/{shot}/{i:04d}.png"
    src = cv2.imread(p0, cv2.IMREAD_UNCHANGED); im = src.astype(np.float32) / (65535 if src.dtype == np.uint16 else 255)
    if im.shape[1] != W: im = np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4), 0, None)
    night = shot == "octo"; im = im + np.clip(.45 * (im - cv2.GaussianBlur(im, (0, 0), 1.5)), -.10, .05); lum = im.max(2, keepdims=True); hot = im * np.clip((lum - .80) / .2, 0, 1); sm = cv2.resize(hot, (W // 6, H // 6), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(sm, (0, 0), 3) * .18 + cv2.GaussianBlur(sm, (0, 0), 16) * .30, (W, H), interpolation=cv2.INTER_CUBIC) * np.array([.55, .86, 1.10], np.float32)
    l = (im @ np.array([.114, .587, .299], np.float32))[..., None]; im = l + (im - l) * (1.13 if not night else 1.15)
    if not night: im = im + (1 - np.clip(l * 2.2, 0, 1)) * np.array([.016, .002, -.006], np.float32) + np.clip(l - .40, 0, 1) * np.array([-.045, .003, .034], np.float32)
    im = np.clip(im * 1.07, 0, 1); im = im * .52 + (im * im * (3 - 2 * im)) * .48; im = im * vig + gr[n % 6][..., None] * (1.1 - np.clip(im, 0, 1))
    if shot == "glass": j = 6 * np.sin(t * 9); m = np.clip((400 + j - og) / 26, 0, 1); rim = np.exp(-((og - 398 - j) / 16) ** 2); im = im * m[..., None] ** .7 + rim[..., None] * np.array([.05, .16, .30], np.float32) * .6
    p = Image.fromarray((np.clip(im[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8))
    if text: text_layer(p, t, shot, s)
    return p
def raw(a): n, h = a; p = frame(n); return (p if not h else p.resize((h * 9 // 16, h), Image.LANCZOS)).tobytes()
if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("--stills"); A.add_argument("--yt", action="store_true"); A.add_argument("--out", default=os.path.join(R, "../output/baboon_railway.mp4")); A.add_argument("--crf", default="17"); A.add_argument("--jobs", type=int, default=4); A.add_argument("--h", type=int, default=0); a = A.parse_args(); os.makedirs(os.path.join(R, "out/fin"), exist_ok=True)
    if a.stills: [frame(round(float(t) * FPS)).save(os.path.join(R, f"out/fin/{float(t):05.2f}.png")) for t in a.stills.split(",")]; sys.exit()
    c = {n: (x, y) for n, x, y in SH}; seg = [(0, END)] if not a.yt else [(0, c["hook"][1]), (c["lady"][0], c["stamp"][1])]; todo = [(n, a.h) for x, y in seg for n in range(round(x * FPS), round(y * FPS))]; w, h = (W, H) if not a.h else (a.h * 9 // 16, a.h)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-i", os.path.join(R, "audio/mix_yt.wav" if a.yt else "audio/mix.wav"), "-t", str(len(todo) / FPS), "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(a.jobs) as ex:
        for b in range(0, len(todo), 32):
            for x in ex.map(raw, todo[b:b + 32]): ff.stdin.write(x)
    ff.stdin.close(); ff.wait(); print("done", a.out, len(todo), "frames")
