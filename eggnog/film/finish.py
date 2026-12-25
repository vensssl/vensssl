"""Grade, bloom, falling snow, titles and captions, then encode with sound.
python film/finish.py [--only shot,shot] [--stills t,t,...] [--out file.mp4]"""
import sys, os, json, re, subprocess, argparse, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, ".."); W, H, FPS = 1080, 1920, 24
SH = [("yard", 0, 4.9), ("mug", 4.9, 6.7), ("boss", 6.7, 8.85), ("smug", 8.85, 12.15), ("hall", 12.15, 14.8), ("burst", 14.8, 22.0), ("riot", 22.0, 24.9), ("smash", 24.9, 28.3), ("morning", 28.3, 31.0), ("feet", 31.0, 32.25), ("drunk", 32.25, 34.15), ("court", 34.15, 37.05), ("bed", 37.05, 41.8), ("pres", 41.8, 48.3)]
FULL = os.environ.get("DST", os.path.join(R, "out/full"))
CAPY = dict(yard=1400, mug=1480, boss=1660, smug=1470, hall=1480, burst=1450, riot=1500, smash=1440, morning=1500, feet=1500, drunk=1480, court=1560, bed=1470, pres=1470)
SNOW = dict(yard=1.0, smug=1.0, smash=1.1, morning=.45, feet=.35, drunk=.45)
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
TITLES = [(2.15, 4.72, [[("EGGNOG", CREAM, 150)], [("RIOT", GOLD, 205)], [("TRUE STORY, 1826", CREAM, 58)]], 330, 2.5), (10.50, 12.05, [[("4 GALLONS", GOLD, 138)], [("OF WHISKEY", CREAM, 88)]], 300, -2.5), (35.75, 37.0, [[("19", GOLD, 165)], [("GUILTY", RED, 118)]], 262, 4), (45.65, 48.15, [[("JEFFERSON DAVIS", GOLD, 92)], [("PRESIDENT OF THE CONFEDERACY", CREAM, 47)], [("1861 – 1865", CREAM, 47)]], 300, 0)]
def text_layer(img, t, shot):
    for a, b, it, y, rot in TITLES:
        if a <= t < b: k = back((t - a) / .28); o = min(1, (b - t) / .15); lay(img, it, y, max(.05, k if a != 35.75 else 1 + 1.6 * max(0, 1 - (t - a) / .12) ** 2), o, rot)
    for a, b, c in G:
        if a <= t < b:
            big = c[0]["l"] == 90; s = 104 if big else 84; tx = [clean(x["t"]) for x in c]; act = max([i for i, x in enumerate(c) if x["s"] - .03 <= t] or [0])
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
def snow(im, t, amt, wind):
    for x, y, z, p in setup()[2]:
        yy = (y + t * 230 * z) % (H + 200) - 100; xx = (x + wind * t * 90 * z + 26 * z * np.sin(t * 1.3 + p)) % (W + 160) - 80; r = 3.1 * z + .8 if z < 2 else 7 * z; a = amt * (.85 if z < 2 else .20); n = int(r * 1.6) + 1; x0, y0 = int(xx) - n, int(yy) - n; x1, y1 = x0 + 2 * n + 1, y0 + 2 * n + 1
        a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if a1 <= a0 or b1 <= b0: continue
        gy, gx = np.mgrid[b0:b1, a0:a1]; q = np.sqrt((gx - xx) ** 2 + (gy - yy) ** 2) / r; m = np.clip(1.25 - q if z < 2 else (1.05 - q) * 5, 0, 1)[..., None] * a; im[b0:b1, a0:a1] = im[b0:b1, a0:a1] * (1 - m) + np.array([1.0, .95, .90], np.float32) * m
def frame(n):
    vig, gr, _ = setup(); t = n / FPS; shot, s, e = next(x for x in SH if x[1] <= t + 1e-6 < x[2]); i = min(int(round((t - s) * FPS)), round((e - s) * FPS) - 1)
    im = cv2.imread(f"{FULL}/{shot}/{i:04d}.jpg").astype(np.float32) / 255  # BGR
    im = im + .35 * (im - cv2.GaussianBlur(im, (0, 0), 1.6))
    lum = im.max(2, keepdims=True); hot = im * np.clip((lum - .87) / .13, 0, 1); sm = cv2.resize(hot, (W // 6, H // 6), interpolation=cv2.INTER_AREA); warm = np.array([.50, .82, 1.12], np.float32)
    bl = cv2.GaussianBlur(sm, (0, 0), 3) * .22 + cv2.GaussianBlur(sm, (0, 0), 12) * .30; k = dict(yard=1.1, smug=.9, smash=1.1, morning=.25, feet=.2, drunk=.25, pres=.25).get(shot, .75); im = im + cv2.resize(bl, (W, H), interpolation=cv2.INTER_CUBIC) * warm * k
    # grade: richer colour, warm lights / cool shadows, gentle S-curve
    l = im @ np.array([.114, .587, .299], np.float32); l = l[..., None]; im = l + (im - l) * 1.24; im = im + (1 - np.clip(l * 2.2, 0, 1)) * np.array([.016, .004, -.006], np.float32) + np.clip(l - .45, 0, 1) * np.array([-.045, 0, .03], np.float32)
    im = np.clip(im, 0, 1); im = im * .62 + (im * im * (3 - 2 * im)) * .38; im = im * vig
    if shot in SNOW: snow(im, t + 40, SNOW[shot], -.6 if shot != "smash" else 1.2)
    im = im + gr[n % 6][..., None] * (1.15 - np.clip(im, 0, 1))
    p = Image.fromarray((np.clip(im[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8)); text_layer(p, t, shot); return p
def raw(n): return frame(n).tobytes()
if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("--stills"); A.add_argument("--only"); A.add_argument("--out", default=os.path.join(R, "out/eggnog-riot.mp4")); A.add_argument("--jobs", type=int, default=4); a = A.parse_args(); os.makedirs(os.path.join(R, "out/stills"), exist_ok=True)
    if a.stills:
        for t in a.stills.split(","): frame(round(float(t) * FPS)).save(os.path.join(R, f"out/stills/{float(t):05.2f}.png"))
        sys.exit()
    rg = (0, 48.3)
    if a.only: q = [x for x in SH if x[0] in a.only.split(",")]; rg = (q[0][1], q[-1][2])
    n0, n1 = int(np.ceil(rg[0] * FPS - 1e-6)), int(np.ceil(rg[1] * FPS - 1e-6))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(rg[0]), "-t", str(rg[1] - rg[0]), "-i", os.path.join(R, "audio/mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(a.jobs) as ex:
        for b in range(n0, n1, 32):
            for x in ex.map(raw, range(b, min(n1, b + 32))): ff.stdin.write(x)
    ff.stdin.close(); ff.wait(); print("done", a.out)
