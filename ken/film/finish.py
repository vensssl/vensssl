"""Haze, bloom, grade, security-tape look, captions, encode with sound.
python finish.py [--stills t,t] [--only shot,shot] [--out file.mp4]   DST=folder with rendered frames"""
import sys, os, json, re, subprocess, argparse, numpy as np, cv2, ast
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, ".."); W, H, FPS = 1080, 1920, 24
SH = ast.literal_eval(re.search(r"^CUT = (\[.*\])", open(os.path.join(HERE, "shots.py")).read(), re.M).group(1)); END = SH[-1][2]
FULL = os.environ.get("DST", os.path.join(R, "out/frames"))
CAPY = dict(hook=250, wall=235, stroll=1330, door=215, bar=1330, toss=1360, pry=1400, hero=1440, fooled=230, night=1415, back=1415, wgir=1395, wcart=1395, wflam=1395, wmap=1395, club=250, bank=415); CX = 500  # clear of faces, of the bottom 20% and of the buttons on the right
CREAM, GOLD, DARK = (255, 246, 226), (255, 203, 52), (30, 17, 12); NIGHT = ("night", "back", "wgir", "wcart", "wflam", "wmap"); BIG = ("UNDERCOVER", "CROWBAR", "FOOLED", "INVISIBLE")
words = json.load(open(os.path.join(R, "audio/words.json"))); F = lambda s: ImageFont.truetype(os.path.join(R, "fonts/caption.ttf"), s); clean = lambda t: re.sub(r"[.,:“”]", "", t).upper()
GROUP = [["This zoo went", "undercover", "to spy on", "an orangutan."], ["San Diego, 1985."], ["Ken Allen climbs", "out of his", "enclosure."], ["He doesn't attack", "anyone."], ["He just looks", "at the other", "animals."], ["They put him", "back."], ["He escapes", "again."], ["Then workers", "forget a", "crowbar."], ["Ken passes it", "to Vicki."], ["Vicki opens", "a window."], ["So the keepers", "dress up", "as tourists."], ["Ken isn't", "fooled."], ["And as a kid?"], ["He unscrewed", "his cage", "at night,", "went for", "a walk,"], ["and put it", "back together."], ["He got his", "own fan club."], ["Tomorrow:"], ["two men", "rob a bank."], ["They think", "they're", "invisible."]]
G, i = [], 0
for L in GROUP:
    for g in L: n = len(g.split()); w = words[i:i + n]; assert " ".join(x["t"] for x in w) == g, (g, w); G.append(w); i += n
assert i == len(words); cut = lambda g, b: next((c for _, c, _ in SH if g[-1]['e'] - .12 <= c < b), b)  # a caption never hangs over into the next picture
T_ = [(g[0]["s"] - .03, min(g[-1]["e"] + .35, G[k + 1][0]["s"] - .03) if k + 1 < len(G) else END, g) for k, g in enumerate(G)]; T_ = [(a, cut(g, b), g) for a, b, g in T_]
def back(k): k = min(max(k, 0), 1) - 1; return 1 + 2.4 * k ** 3 + 1.4 * k ** 2
def lay(img, tokens, cy, size, scale=1., cx=CX):
    f = [F(s) for _, _, s in tokens]; ws = [q.getlength(t) for q, (t, _, _) in zip(f, tokens)]; sp = size * .28; tw = sum(ws) + sp * (len(ws) - 1); k = min(1, 800 / tw); pad = 50; w, h = int(tw) + pad * 2, int(max(s for _, _, s in tokens) * 1.2) + pad * 2; L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for off, st in (((0, 8), True), ((0, 0), True), ((0, 0), False)):
        x = pad
        for (t, c, s), q, ww in zip(tokens, f, ws): d.text((x + off[0], h / 2 + off[1]), t, font=q, anchor="lm", fill=DARK if st else c, stroke_width=int(s * .11) if st else 0, stroke_fill=DARK); x += ww + sp
    scale *= k; L = L.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS); img.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)), L)
def text_layer(p, t, shot, s):
    if shot == "bank" and t > words[-13]["s"] - .05 if False else shot == "bank": lay(p, [("TOMORROW", GOLD, 128)], 232, 128, max(.05, back((t - s) / .22)))
    for a, b, g in T_:
        if a <= t < b and clean(g[0]["t"]) != "TOMORROW":
            tk = [(clean(x["t"]), GOLD if clean(x["t"]) in BIG else CREAM, 112 if clean(x["t"]) in BIG else 88) for x in g]; big = any(q[2] > 100 for q in tk); lay(p, tk, CAPY[shot], 88, (.80 + .20 * back((t - a) / .15)) * (1 + (.03 * np.sin(min((t - a) * 9, np.pi)) if big else 0)))
_v = None
def setup():
    global _v
    if _v is None: y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x - W / 2) / (W * .80)) ** 2 + ((y - H * .47) / (H * .68)) ** 2); rs = np.random.RandomState(1); _v = ((1 - .34 * np.clip(r - .45, 0, 1) ** 1.6)[..., None], [cv2.GaussianBlur(rs.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * .011 for _ in range(6)])
    return _v
def tape(im, t, n):
    """Black-and-white security camera: soft lens, scan lines, noise, a rolling band, burnt-in clock."""
    g = im @ np.array([.10, .56, .34], np.float32); g = cv2.resize(cv2.resize(g, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_LINEAR); g = cv2.GaussianBlur(g, (0, 0), 1.1); g = np.clip((g - .05) * 1.06, 0, 1); g = g * .5 + (g * g * (3 - 2 * g)) * .5; rs = np.random.RandomState(n); nz = cv2.resize(rs.normal(0, 1, (H // 3, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); y = np.arange(H, dtype=np.float32)
    band = .06 * np.exp(-(((y - (t * 520) % (H + 500) + 250) / 90) ** 2)); g = g + nz * .040 + band[:, None]; g = g * (1 - .10 * ((y.astype(int) // 3) % 2))[:, None]; sh = int(3 * np.sin(n * 1.7)) if n % 11 < 2 else 0; g[(int(t * 520) % H):(int(t * 520) % H) + 60] = np.roll(g[(int(t * 520) % H):(int(t * 520) % H) + 60], 5 + sh, 1); return np.repeat(np.clip(g, 0, 1)[..., None], 3, 2) * np.array([1.0, 1.0, .97], np.float32) * .95 + .015
def frame(n, text=True):
    vig, gr = setup(); t = n / FPS; shot, s, e = next(x for x in SH if x[1] <= t + 1e-6 < x[2]); i = n - int(np.ceil(s * FPS - 1e-6)); p0 = f"{FULL}/{shot}/{i:04d}.png"
    if not os.path.exists(p0): i -= i % 2; p0 = f"{FULL}/{shot}/{i:04d}.png"
    src = cv2.imread(p0, cv2.IMREAD_UNCHANGED); im = src.astype(np.float32) / (65535 if src.dtype == np.uint16 else 255)
    if im.shape[1] != W: im = np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4), 0, None)
    mp = p0.replace(".png", ".mist.png")
    if os.path.exists(mp):  # haze only on solid things; an edge pixel takes the depth of the thing, not of the sky behind it
        z0 = cv2.imread(mp, 0).astype(np.float32) / 255; m0 = np.clip((1 - z0) / .02, 0, 1); B = lambda a: cv2.GaussianBlur(a, (0, 0), 2.0); c0 = B(m0); ze = B(z0 * m0) / np.maximum(c0, 1e-3); q = np.clip(ze, 0, 1) ** .75 * (.42 if shot not in NIGHT else .30) * np.minimum(cv2.GaussianBlur(m0, (0, 0), 1.2), 1); q = cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR); im = im * (1 - q[..., None]) + np.array([.80, .74, .66] if shot not in NIGHT else [.34, .20, .11], np.float32) * q[..., None]
    im = im + np.clip(.45 * (im - cv2.GaussianBlur(im, (0, 0), 1.5)), -.10, .05); lum = im.max(2, keepdims=True); hot = im * np.clip((lum - .84) / .16, 0, 1); sm = cv2.resize(hot, (W // 6, H // 6), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(sm, (0, 0), 3) * .16 + cv2.GaussianBlur(sm, (0, 0), 14) * .22, (W, H), interpolation=cv2.INTER_CUBIC) * np.array([.60, .88, 1.08], np.float32) * (1.0 if shot not in NIGHT else 1.25)
    if shot == "bank": im = tape(im * vig, t, n)
    else:
        l = (im @ np.array([.114, .587, .299], np.float32))[..., None]; im = l + (im - l) * (1.20 if shot not in NIGHT else 1.12); im = im + (1 - np.clip(l * 2.2, 0, 1)) * np.array([.014, .003, -.004], np.float32) + np.clip(l - .42, 0, 1) * np.array([-.055, .004, .045], np.float32); im = np.clip(im * (1.05 if shot not in NIGHT else 1.0), 0, 1); im = im * .60 + (im * im * (3 - 2 * im)) * .40; im = im * vig + gr[n % 6][..., None] * (1.1 - np.clip(im, 0, 1))
    p = Image.fromarray((np.clip(im[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8))
    if shot == "bank": d = ImageDraw.Draw(p); f_ = ImageFont.truetype(os.path.join(R, "fonts/caption.ttf"), 30); d.text((60, 44), "CAM 02", font=f_, fill=(235, 235, 230), stroke_width=2, stroke_fill=(10, 10, 10)); d.text((60, 82), f"11:42:{7 + int(t - s):02d}", font=f_, fill=(235, 235, 230), stroke_width=2, stroke_fill=(10, 10, 10))
    if shot == "bank" and int((t - s) * 2) % 2 == 0: d.ellipse((214, 48, 236, 70), fill=(235, 235, 230))
    if text: text_layer(p, t, shot, s)
    return p
def raw(n): return frame(n).tobytes()
if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("--stills"); A.add_argument("--only"); A.add_argument("--out", default=os.path.join(R, "../output/ken_allen.mp4")); A.add_argument("--crf", default="17"); A.add_argument("--jobs", type=int, default=4); A.add_argument("--h", type=int, default=0); a = A.parse_args(); os.makedirs(os.path.join(R, "out/stills"), exist_ok=True)
    if a.stills:
        for t in a.stills.split(","): frame(round(float(t) * FPS)).save(os.path.join(R, f"out/stills/{float(t):05.2f}.png"))
        sys.exit()
    rg = (0, END)
    if a.only: q = [x for x in SH if x[0] in a.only.split(",")]; rg = (q[0][1], q[-1][2])
    n0, n1 = int(np.ceil(rg[0] * FPS - 1e-6)), int(np.ceil(rg[1] * FPS - 1e-6)); vf = "scale=out_color_matrix=bt709:out_range=tv" if not a.h else f"scale=-2:{a.h}:out_color_matrix=bt709:out_range=tv"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(rg[0]), "-t", str(rg[1] - rg[0]), "-i", os.path.join(R, "audio/mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", vf, "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(a.jobs) as ex:
        for b in range(n0, n1, 32):
            for x in ex.map(raw, range(b, min(n1, b + 32))): ff.stdin.write(x)
    ff.stdin.close(); ff.wait(); print("done", a.out)
