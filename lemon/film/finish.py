"""Haze, bloom, grade, security-tape look, captions, encode with sound.
python finish.py [--stills t,t] [--only shot,shot] [--out file.mp4]   DST=folder with rendered frames"""
import sys, os, json, re, subprocess, argparse, numpy as np, cv2, ast
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, ".."); W, H, FPS = 1080, 1920, 24
SH = ast.literal_eval(re.search(r"^CUT = (\[.*\])", open(os.path.join(HERE, "shots.py")).read(), re.M).group(1)); END = SH[-1][2]
FULL = os.environ.get("DST", os.path.join(R, "out/final"))
CAPY = dict(hook=172, squirt=200, glass=215, ink=1395, bulb=205, toast=235, lamp=430, rub=205, pola=205, flash=205, photo=215, walk=1395, note=235, cctv=225, sand=1390, sofa=1395, tv=235, show=215, juice=190, train=330); CX = 500  # clear of faces, of the bottom 20% and of the buttons on the right
CREAM, GOLD, DARK = (255, 246, 226), (255, 203, 52), (30, 17, 12); NIGHT = ("sand", "sofa", "tv", "show", "juice"); BIG = ("CAN'T SEE THEM", "LEMON JUICE", "NOT IN THE PHOTO", "THE JUICE"); BIGG = set()
words = json.load(open(os.path.join(R, "audio/words.json"))); F = lambda s: ImageFont.truetype(os.path.join(R, "fonts/caption.ttf"), s); clean = lambda t: re.sub(r"[.,:“”]", "", t).upper()
GROUP = [["These two men", "are robbing", "a bank."], ["They think you", "can't see them."], ["Their disguise?", "Lemon juice."], ["Pittsburgh, 1995."], ["Lemon juice makes", "invisible ink."], ["So on your face,", "it makes you", "invisible."], ["Obviously."], ["One of them", "tests it."], ["Juice."], ["Polaroid."], ["Click."], ["He's", "not in the photo."], ["So they rob", "two banks."], ["No masks."], ["He even smiles", "at the camera."], ["His partner", "is caught", "in six days."], ["But he stays", "free for", "three months."], ["Then the tape", "airs on TV."], ["Less than", "an hour later,", "he's arrested."], ["Police show him", "the footage."], ["He can't", "believe it."], ["But I wore", "the juice."], ["Tomorrow:"], ["a railway", "hires a baboon."], ["His salary", "includes beer."]]
G, i = [], 0
for L in GROUP:
    for g in L: n = len(g.split()); w = words[i:i + n]; assert " ".join(x["t"] for x in w) == g, (g, w); G.append(w); i += n
assert i == len(words); cut = lambda a, g, b: next((c for _, c, _ in SH if g[-1]['e'] - .25 <= c < b and c - a > .35), b)  # a caption never hangs over into the next picture
T_ = [(g[0]["s"] - .03, min(g[-1]["e"] + .35, G[k + 1][0]["s"] - .03) if k + 1 < len(G) else END, g) for k, g in enumerate(G)]; T_ = [(a, cut(a, g, b), g) for a, b, g in T_]
def back(k): k = min(max(k, 0), 1) - 1; return 1 + 2.4 * k ** 3 + 1.4 * k ** 2
def lay(img, tokens, cy, size, scale=1., cx=CX):
    f = [F(s) for _, _, s in tokens]; ws = [q.getlength(t) for q, (t, _, _) in zip(f, tokens)]; sp = size * .28; tw = sum(ws) + sp * (len(ws) - 1); k = min(1, 800 / tw); pad = 50; w, h = int(tw) + pad * 2, int(max(s for _, _, s in tokens) * 1.2) + pad * 2; L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for off, st in (((0, 8), True), ((0, 0), True), ((0, 0), False)):
        x = pad
        for (t, c, s), q, ww in zip(tokens, f, ws): d.text((x + off[0], h / 2 + off[1]), t, font=q, anchor="lm", fill=DARK if st else c, stroke_width=int(s * .11) if st else 0, stroke_fill=DARK); x += ww + sp
    scale *= k; L = L.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS); img.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)), L)
def text_layer(p, t, shot, s):
    if shot == "train": lay(p, [("TOMORROW", GOLD, 128)], 205, 128, max(.05, back((t - s) / .22)))
    for a, b, g in T_:
        if a <= t < b and clean(g[0]["t"]) != "TOMORROW":
            big = clean(" ".join(x["t"] for x in g)) in BIG; tk = [(clean(x["t"]), GOLD if big else CREAM, 108 if big else 88) for x in g]; lay(p, tk, CAPY[shot], 88, (.80 + .20 * back((t - a) / .15)) * (1 + (.03 * np.sin(min((t - a) * 9, np.pi)) if big else 0)))
_v = None
def setup():
    global _v
    if _v is None: y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x - W / 2) / (W * .80)) ** 2 + ((y - H * .47) / (H * .68)) ** 2); rs = np.random.RandomState(1); _v = ((1 - .34 * np.clip(r - .45, 0, 1) ** 1.6)[..., None], [cv2.GaussianBlur(rs.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * .011 for _ in range(6)])
    return _v
def tape(im, t, n):
    """Black-and-white security camera: soft lens, scan lines, noise, a rolling band, burnt-in clock."""
    g = im @ np.array([.52, .36, .12], np.float32); g = cv2.GaussianBlur(g, (0, 0), 1.0); g = np.clip((g - .03) * 1.04, 0, 1) ** 1.12; g = g * .5 + (g * g * (3 - 2 * g)) * .5; rs = np.random.RandomState(n); nz = cv2.resize(rs.normal(0, 1, (H // 3, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); y = np.arange(H, dtype=np.float32)
    band = .06 * np.exp(-(((y - (t * 520) % (H + 500) + 250) / 90) ** 2)); g = g + nz * .026 + band[:, None]; g = g * (1 - .10 * ((y.astype(int) // 3) % 2))[:, None]; sh = int(3 * np.sin(n * 1.7)) if n % 11 < 2 else 0; g[(int(t * 520) % H):(int(t * 520) % H) + 60] = np.roll(g[(int(t * 520) % H):(int(t * 520) % H) + 60], 5 + sh, 1); return np.repeat(np.clip(g, 0, 1)[..., None], 3, 2) * np.array([1.0, 1.0, .97], np.float32) * .95 + .015
def frame(n, text=True):
    vig, gr = setup(); t = n / FPS; shot, s, e = next(x for x in SH if x[1] <= t + 1e-6 < x[2]); i = n - int(np.ceil(s * FPS - 1e-6)); p0 = f"{FULL}/{shot}/{i:04d}.png"
    if not os.path.exists(p0): i -= i % 2; p0 = f"{FULL}/{shot}/{i:04d}.png"
    src = cv2.imread(p0, cv2.IMREAD_UNCHANGED); im = src.astype(np.float32) / (65535 if src.dtype == np.uint16 else 255)
    if im.shape[1] != W: im = np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4), 0, None)
    mp = p0.replace(".png", ".mist.png")
    if os.path.exists(mp):  # haze only on solid things; an edge pixel takes the depth of the thing, not of the sky behind it
        z0 = cv2.imread(mp, 0).astype(np.float32) / 255; m0 = np.clip((1 - z0) / .02, 0, 1); B = lambda a: cv2.GaussianBlur(a, (0, 0), 2.0); c0 = B(m0); ze = B(z0 * m0) / np.maximum(c0, 1e-3); q = np.clip(ze, 0, 1) ** .75 * (.42 if shot not in NIGHT else .30) * np.minimum(cv2.GaussianBlur(m0, (0, 0), 1.2), 1); q = cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR); im = im * (1 - q[..., None]) + np.array([.80, .74, .66] if shot not in NIGHT else [.34, .20, .11], np.float32) * q[..., None]
    im = im + np.clip(.45 * (im - cv2.GaussianBlur(im, (0, 0), 1.5)), -.10, .05); lum = im.max(2, keepdims=True); hot = im * np.clip((lum - .84) / .16, 0, 1); sm = cv2.resize(hot, (W // 6, H // 6), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(sm, (0, 0), 3) * .16 + cv2.GaussianBlur(sm, (0, 0), 14) * .22, (W, H), interpolation=cv2.INTER_CUBIC) * np.array([.60, .88, 1.08], np.float32) * (1.0 if shot not in NIGHT else 1.25)
    if shot == "cctv": im = tape(im * vig, t, n)
    else:
        l = (im @ np.array([.114, .587, .299], np.float32))[..., None]; im = l + (im - l) * (1.16 if shot not in NIGHT else 1.12); im = im + (1 - np.clip(l * 2.2, 0, 1)) * np.array([.014, .003, -.004], np.float32) + np.clip(l - .42, 0, 1) * np.array([-.055, .004, .045], np.float32); im = np.clip(im * (1.05 if shot not in NIGHT else 1.0), 0, 1); im = im * .60 + (im * im * (3 - 2 * im)) * .40; im = im * vig + gr[n % 6][..., None] * (1.1 - np.clip(im, 0, 1))
    p = Image.fromarray((np.clip(im[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8))
    if shot == "cctv": d = ImageDraw.Draw(p); f_ = ImageFont.truetype(os.path.join(R, "fonts/caption.ttf"), 30); d.text((60, 44), "CAM 02", font=f_, fill=(235, 235, 230), stroke_width=2, stroke_fill=(10, 10, 10)); d.text((60, 82), f"11:42:{7 + int(t - s):02d}", font=f_, fill=(235, 235, 230), stroke_width=2, stroke_fill=(10, 10, 10))
    if shot == "cctv" and int((t - s) * 2) % 2 == 0: d.ellipse((214, 48, 236, 70), fill=(235, 235, 230))
    if text: text_layer(p, t, shot, s)
    return p
def raw(n): return frame(n).tobytes()
if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("--stills"); A.add_argument("--only"); A.add_argument("--yt", action="store_true"); A.add_argument("--out", default=os.path.join(R, "../output/lemon_robbers.mp4")); A.add_argument("--crf", default="17"); A.add_argument("--jobs", type=int, default=4); A.add_argument("--h", type=int, default=0); a = A.parse_args(); os.makedirs(os.path.join(R, "out/stills"), exist_ok=True); F_ = lambda t: int(np.ceil(t * FPS - 1e-6))
    if a.stills:
        for t in a.stills.split(","): frame(round(float(t) * FPS)).save(os.path.join(R, f"out/stills/{float(t):05.2f}.png"))
        sys.exit()
    c = {n: (x, y) for n, x, y in SH}; seg = [(0, END)] if not a.yt else [(0, c["glass"][1]), (c["rub"][0], c["cctv"][1]), (c["show"][0], c["juice"][1])]
    if a.only: q = [x for x in SH if x[0] in a.only.split(",")]; seg = [(q[0][1], q[-1][2])]
    todo = [n for x, y in seg for n in range(F_(x), F_(y))]; off = F_(seg[0][0]) / FPS if a.only else 0; vf = "scale=out_color_matrix=bt709:out_range=tv" if not a.h else f"scale=-2:{a.h}:out_color_matrix=bt709:out_range=tv"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(off), "-t", str(len(todo) / FPS), "-i", os.path.join(R, "audio/mix_yt.wav" if a.yt else "audio/mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", vf, "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(a.jobs) as ex:
        for b in range(0, len(todo), 32):
            for x in ex.map(raw, todo[b:b + 32]): ff.stdin.write(x)
    ff.stdin.close(); ff.wait(); print("done", a.out, len(todo), "frames")
