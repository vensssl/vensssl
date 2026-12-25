"""Grade, bloom, falling snow, titles and captions, then encode with sound.
python film/finish.py [--only shot,shot] [--stills t,t,...] [--out file.mp4]"""
import sys, os, json, re, subprocess, argparse, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, ".."); W, H, FPS = 1080, 1920, 24
SH = [("hook", 0, 7.6), ("bet", 7.6, 13.6), ("no", 13.6, 15.25), ("theft", 15.25, 17.45), ("flight", 17.45, 22.8), ("landing", 22.8, 27.0), ("fine", 27.0, 30.95), ("again", 30.95, 34.75), ("mistake", 34.75, 39.1), ("second", 39.1, 41.85), ("top", 41.85, 44.4), ("jail", 44.4, 47.6), ("loop", 47.6, 50.0)]
FULL = os.environ.get("DST", os.path.join(R, "out/frames")); END = 50.0
CAPY = dict(hook=1500, bet=1500, no=1560, theft=1520, flight=1500, landing=1500, fine=1540, again=1500, mistake=1560, second=1520, top=1500, jail=1540, loop=1500)
HAZE = dict(hook=(.42, (.36, .20, .11)), landing=(.42, (.36, .20, .11)), flight=(.40, (.42, .26, .15)), second=(.32, (.34, .20, .11)), theft=(.25, (.30, .18, .10)))  # amount, colour (B, G, R)
CREAM, GOLD, DARK, RED = (255, 244, 220), (255, 201, 60), (36, 20, 14), (232, 62, 44)
words = json.load(open(os.path.join(R, "audio/words.json")))
F = lambda s: ImageFont.truetype(os.path.join(R, "fonts/caption.ttf"), s)
def clean(t): return re.sub(r"[.,“”]", "", t).upper()
def groups():
    g, c = [], []
    for w in words:
        if c and (w["l"] != c[-1]["l"] or len(c) >= 3 or len(" ".join(clean(x["t"]) for x in c + [w])) > 15 or c[-1]["t"][-1] in ".,?!"): g.append(c); c = []
        c.append(w)
    g.append(c); return [(x[0]["s"] - .04, min(x[-1]["e"] + .30, g[i + 1][0]["s"] - .04) if i + 1 < len(g) else x[-1]["e"] + .5, x) for i, x in enumerate(g)]
G = groups()
def back(k): k = min(max(k, 0), 1) - 1; return 1 + 2.4 * k ** 3 + 1.4 * k ** 2
def lay(img, items, cy, scale=1., alpha=1., rot=0.):
    """items: rows of [(text, colour, size)], centred at cy. Drawn on its own layer, then pasted."""
    pad = 60; rows = []
    for row in items:
        f = [F(s) for _, _, s in row]; ws = [ft.getlength(t) for ft, (t, _, _) in zip(f, row)]; sp = row[0][2] * .30; rows.append((row, f, ws, sum(ws) + sp * (len(row) - 1), sp, max(s for _, _, s in row)))
    w = int(max(r[3] for r in rows)) + pad * 2; h = int(sum(r[5] * 1.10 for r in rows)) + pad * 2; L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for off, st in (((0, 9), True), ((0, 0), True), ((0, 0), False)):
        y = pad
        for row, f, ws, tw, sp, s in rows:
            x = (w - tw) / 2
            for (t, c, _), ft, ww in zip(row, f, ws):
                d.text((x + off[0], y + off[1] + s * .5), t, font=ft, anchor="lm", fill=DARK if st else c, stroke_width=max(5, int(s * .11)) if st else 0, stroke_fill=DARK); x += ww + sp
            y += s * 1.10
    if scale != 1 or rot: L = L.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.BICUBIC); L = L.rotate(rot, Image.BICUBIC, expand=True) if rot else L
    if alpha < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(L, (int((W - L.width) / 2), int(cy - L.height / 2)), L)
TITLES = [(.45, 2.75, [[("HE PARKED", CREAM, 128)], [("A PLANE", GOLD, 190)]], 330, -2.5), (11.75, 13.4, [[("15", GOLD, 215)], [("MINUTES", CREAM, 118)]], 330, 2.5), (29.35, 30.85, [[("$100", GOLD, 230)]], 300, -3), (31.15, 32.9, [[("1958", GOLD, 200)]], 300, 2)]
def text_layer(img, t, shot):
    for a, b, it, y, rot in TITLES:
        if a <= t < b: k = back((t - a) / .28); o = min(1, (b - t) / .15); lay(img, it, y, max(.05, k if True else 1), o, rot)
    for a, b, c in G:
        if a <= t < b:
            big = False; s = 84; tx = [clean(x["t"]) for x in c]; act = max([i for i, x in enumerate(c) if x["s"] - .03 <= t] or [0])
            it = [(q, (GOLD if i == act else CREAM), s) for i, q in enumerate(tx)]; f = F(s); rows = [it] if sum(f.getlength(q) for q in tx) + s * .3 * (len(tx) - 1) < 960 else [it[:len(it) // 2 + len(it) % 2], it[len(it) // 2 + len(it) % 2:]]
            k = .82 + .18 * back((t - a) / .14); lay(img, rows, CAPY[shot], k + (.02 * np.sin(t * 60) if big else 0), 1, 0)
_v = None
def setup():
    global _v
    if _v is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x - W / 2) / (W * .78)) ** 2 + ((y - H * .47) / (H * .66)) ** 2); vig = 1 - .42 * np.clip(r - .45, 0, 1) ** 1.6
        rs = np.random.RandomState(1); gr = [cv2.GaussianBlur(rs.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * .016 for _ in range(6)]
        fl = [(rs.uniform(0, W), rs.uniform(0, H + 200), z, rs.uniform(0, 6.3)) for z in list(rs.uniform(.25, .6, 170)) + list(rs.uniform(.6, 1.2, 70)) + list(rs.uniform(2.2, 4.0, 16))]; _v = (vig[..., None], gr, fl)
    return _v
def frame(n):
    vig, gr, _ = setup(); t = n / FPS; shot, s, e = next(x for x in SH if x[1] <= t + 1e-6 < x[2]); i = n - int(np.ceil(s * FPS - 1e-6))
    src = cv2.imread(f"{FULL}/{shot}/{i:04d}.png", cv2.IMREAD_UNCHANGED); im = src.astype(np.float32) / (65535 if src.dtype == np.uint16 else 255)  # BGR
    if im.shape[1] != W: im = np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC), 0, None)
    if shot in HAZE:  # far things turn softer and bluer, their lamps still shine through
        am, col = HAZE[shot]; z = cv2.imread(f"{FULL}/{shot}/{i:04d}.mist.png", 0)
        z = cv2.GaussianBlur(cv2.resize(z, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255, (0, 0), 1.2); sky = np.clip((z - .985) / .015, 0, 1); q = np.clip(z, 0, 1) ** .7 * am * (1 - .75 * sky); q = q * (1 - .7 * np.clip((im.max(2) - .55) / .35, 0, 1)); im = im * (1 - q[..., None]) + np.array(col, np.float32) * q[..., None]
    im = im + .35 * (im - cv2.GaussianBlur(im, (0, 0), 1.6))
    lum = im.max(2, keepdims=True); hot = im * np.clip((lum - .87) / .13, 0, 1); sm = cv2.resize(hot, (W // 6, H // 6), interpolation=cv2.INTER_AREA); warm = np.array([.50, .82, 1.12], np.float32)
    bl = cv2.GaussianBlur(sm, (0, 0), 3) * .22 + cv2.GaussianBlur(sm, (0, 0), 12) * .30; k = dict(hook=1.15, landing=1.15, flight=1.0, second=1.0, top=.8, fine=.45, jail=.55, loop=.6).get(shot, .72); im = im + cv2.resize(bl, (W, H), interpolation=cv2.INTER_CUBIC) * warm * k
    # grade: richer colour, warm lights / cool shadows, gentle S-curve
    l = im @ np.array([.114, .587, .299], np.float32); l = l[..., None]; im = l + (im - l) * 1.24; im = im + (1 - np.clip(l * 2.2, 0, 1)) * np.array([.016, .004, -.006], np.float32) + np.clip(l - .45, 0, 1) * np.array([-.045, 0, .03], np.float32)
    im = np.clip(im, 0, 1); im = im * .62 + (im * im * (3 - 2 * im)) * .38; im = im * vig
    # cuts travel: the picture leans into the next shot and settles out of it; the headlight carries the loop
    rem, k0 = (e - t) * FPS, (t - s) * FPS; push = max(0, 1 - (rem - 1) / 4) if shot not in ("no", "loop") else 0; pull = max(0, 1 - k0 / 5) if shot not in ("theft", "hook") else 0
    if push > 0 or pull > 0:
        zc = 1 + .055 * push ** 2 + .045 * pull ** 2; acc = 0
        for u in np.linspace(0, 1, 7): zz = 1 + (zc - 1) * (.45 + .55 * u); acc = acc + cv2.warpAffine(im.astype(np.float32), np.float32([[zz, 0, W / 2 * (1 - zz)], [0, zz, H * .45 * (1 - zz)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        im = acc / 7
    fl = max(0, 1 - rem / 11) ** 1.7 if shot == "loop" else max(0, 1 - k0 / 5) ** 2 * .42 if shot == "hook" else 0
    if fl > 0: im = im + np.array([.42, .72, 1.0], np.float32) * fl * .92 * (.55 + .45 * vig)
    im = im + gr[n % 6][..., None] * (1.15 - np.clip(im, 0, 1))
    p = Image.fromarray((np.clip(im[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8)); text_layer(p, t, shot); return p
def raw(n): return frame(n).tobytes()
if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("--stills"); A.add_argument("--only"); A.add_argument("--out", default=os.path.join(R, "../output/plane_bar.mp4")); A.add_argument("--crf", default="17"); A.add_argument("--jobs", type=int, default=4); a = A.parse_args(); os.makedirs(os.path.join(R, "out/stills"), exist_ok=True)
    if a.stills:
        for t in a.stills.split(","): frame(round(float(t) * FPS)).save(os.path.join(R, f"out/stills/{float(t):05.2f}.png"))
        sys.exit()
    rg = (0, END); os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True)
    if a.only: q = [x for x in SH if x[0] in a.only.split(",")]; rg = (q[0][1], q[-1][2])
    n0, n1 = int(np.ceil(rg[0] * FPS - 1e-6)), int(np.ceil(rg[1] * FPS - 1e-6))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(rg[0]), "-t", str(rg[1] - rg[0]), "-i", os.path.join(R, "audio/mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(a.jobs) as ex:
        for b in range(n0, n1, 32):
            for x in ex.map(raw, range(b, min(n1, b + 32))): ff.stdin.write(x)
    ff.stdin.close(); ff.wait(); print('done', a.out)
