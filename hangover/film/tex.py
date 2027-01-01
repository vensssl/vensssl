"""Painted textures: Pliny's scroll, the phone, pizza box lid, posters.  python tex.py -> ../tex/*.png"""
import os, random, math, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); O = H + "/../tex/"; os.makedirs(O, exist_ok=True); F = lambda n, s: ImageFont.truetype(H + "/../fonts/" + n, s); R = random.Random(3)
def papyrus(w, h):
    rs = np.random.RandomState(1); a = np.zeros((h, w, 3), np.float32) + np.array((222, 190, 132), np.float32); v = np.repeat(rs.normal(0, 3, (1, w)), h, 0) + np.repeat(rs.normal(0, 3.5, (h, 1)), w, 1); n = np.asarray(Image.fromarray((rs.uniform(0, 255, (h // 40 + 1, w // 40 + 1))).astype(np.uint8)).resize((w, h), 3), np.float32) / 255 - .5; a += v[..., None] + n[..., None] * 46; x = np.abs(np.linspace(-1, 1, w))[None, :, None] ** 6; a -= x * 60; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
INK, RED = (52, 26, 14), (150, 32, 20)
def owl(d, x, y, s):
    d.ellipse((x - s * .62, y - s * .5, x + s * .62, y + s * 1.05), outline=INK, width=9); d.ellipse((x - s * .66, y - s * .95, x + s * .66, y + s * .18), fill=(214, 180, 120), outline=INK, width=9)
    for q in (-1, 1): d.line([(x + q * s * .30, y - s * .86), (x + q * s * .62, y - s * 1.30), (x + q * s * .62, y - s * .60)], fill=INK, width=10); d.ellipse((x + q * s * .30 - s * .25, y - s * .62, x + q * s * .30 + s * .25, y - s * .12), outline=INK, width=9); d.ellipse((x + q * s * .26 - s * .09, y - s * .44, x + q * s * .26 + s * .09, y - s * .26), fill=INK); d.line([(x + q * s * .06, y - s * .50), (x + q * s * .60, y - s * .78)], fill=INK, width=14)
    d.polygon([(x - s * .08, y - s * .22), (x + s * .08, y - s * .22), (x, y + s * .02)], fill=INK)
    for r in range(4): [d.arc((x - s * .44 + i * s * .22, y + s * .20 + r * s * .18, x - s * .22 + i * s * .22, y + s * .40 + r * s * .18), 0, 180, fill=INK, width=6) for i in range(4)]
def goblet(d, x, y, s, c=INK): d.polygon([(x - s * .4, y - s * .6), (x + s * .4, y - s * .6), (x + s * .24, y + s * .05), (x + s * .06, y + s * .15), (x + s * .06, y + s * .5), (x + s * .3, y + s * .62), (x - s * .3, y + s * .62), (x - s * .06, y + s * .5), (x - s * .06, y + s * .15), (x - s * .24, y + s * .05)], outline=c, width=9); d.ellipse((x - s * .18, y - s * .85, x + s * .18, y - s * .38), fill=(236, 220, 180), outline=c, width=8)
def scroll():
    W, L = 1100, 4200; im = papyrus(W, L); d = ImageDraw.Draw(im); y = 150; f = F("serif.ttf", 92)
    def line(t, y, f, c=INK): w = f.getlength(t); d.text(((W - w) / 2, y), t, font=f, fill=c)
    line("NATVRALIS", y, F("serif.ttf", 150), RED); line("HISTORIA", y + 160, F("serif.ttf", 150), RED); y += 390; line("· LIBER XXX ·", y, F("serif.ttf", 74)); y += 300; owl(d, W / 2, y + 190, 250); y += 560
    for t in ("EBRIOSIS", "OVA NOCTVAE", "PER TRIDVVM", "DATA IN VINO", "TAEDIVM EIVS", "ADDVCVNT"): line(t, y, F("serif.ttf", 118), RED if t == "OVA NOCTVAE" else INK); y += 150
    y += 60; [goblet(d, W / 2 + (i - 1) * 290, y + 190, 200) for i in range(3)]; y += 420; line("I      II      III", y, F("serif.ttf", 96), RED); y += 190
    while y < L - 200:  # dense small handwriting
        x = 130
        while x < W - 150: w = R.randint(40, 130); [d.line([(x + i * 15, y + R.randint(0, 10)), (x + i * 15 + R.randint(2, 12), y + 34 + R.randint(-6, 6))], fill=INK, width=6) for i in range(w // 15)]; x += w + 26
        y += 66
    im.filter(ImageFilter.GaussianBlur(.8)).save(O + "scroll.png")
def phone():
    im = Image.new("RGB", (540, 1120), (18, 10, 40)); a = np.asarray(im, np.float32).copy(); yy, xx = np.mgrid[0:1120, 0:540]; a += np.stack([255 * np.exp(-((yy - 900) / 420.) ** 2), 70 * np.exp(-((yy - 950) / 300.) ** 2), 120 * np.exp(-((yy - 500) / 500.) ** 2)], -1); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); c = lambda t, y, s, col=(255, 255, 255), f="caption.ttf": d.text(((540 - F(f, s).getlength(t)) / 2, y), t, font=F(f, s), fill=col)
    c("JAN 1", 150, 62, (255, 214, 170)); c("7:00", 235, 178); d.ellipse((170, 500, 370, 700), fill=(255, 196, 40)); d.pieslice((205, 530, 335, 690), 180, 360, fill=(60, 20, 20)); d.rectangle((195, 608, 345, 634), fill=(60, 20, 20)); d.ellipse((252, 630, 288, 662), fill=(60, 20, 20)); [d.arc((120 - k * 30, 500 - k * 30, 420 + k * 30, 700 + k * 30), s, s + 60, fill=(255, 196, 40), width=12) for k in (0, 1) for s in (150, 330)]; d.rounded_rectangle((60, 830, 480, 950), 60, fill=(255, 60, 50)); c("SNOOZE", 858, 58); im.save(O + "phone.png")
def posters():
    for i, (bg, cs) in enumerate((((232, 214, 184), ((196, 82, 46), (46, 92, 98), (226, 160, 60))), ((38, 62, 74), ((236, 196, 130), (214, 104, 66), (122, 158, 150))), ((214, 128, 96), ((246, 226, 190), (70, 50, 64), (236, 180, 80))))):
        im = Image.new("RGB", (700, 980), bg); d = ImageDraw.Draw(im); r = random.Random(i); [d.pieslice((60 + k * 70, 330 + k * 90, 640 - k * 70, 1270 - k * 60), 180, 360, fill=cs[k % 3]) for k in range(4)]; d.ellipse((380 - i * 120, 110, 560 - i * 120, 290), fill=cs[(i + 1) % 3]); n = np.random.RandomState(i).normal(0, 6, (980, 700, 1)); Image.fromarray(np.clip(np.asarray(im, np.float32) + n, 0, 255).astype(np.uint8)).save(O + f"poster{i}.png")
def fresco():
    """Pompeian wall: red panels, black dado, thin gold borders, garlands, little birds."""
    W, H_ = 2000, 1400; rs = np.random.RandomState(4); im = Image.new("RGB", (W, H_), (150, 34, 22)); d = ImageDraw.Draw(im); d.rectangle((0, 1040, W, H_), fill=(34, 24, 22)); d.rectangle((0, 0, W, 150), fill=(224, 196, 140)); [d.rectangle((0, y, W, y + 14), fill=(226, 180, 90)) for y in (150, 1030, 176)]
    for x in range(0, W + 1, 500): d.rectangle((x - 46, 150, x + 46, 1040), fill=(214, 160, 66)); d.rectangle((x - 34, 150, x + 34, 1040), fill=(236, 214, 166)); [d.ellipse((x - 20, y, x + 20, y + 40), outline=(120, 60, 40), width=5) for y in range(200, 1020, 64)]
    for k in range(4):
        x = k * 500 + 250; d.rectangle((x - 170, 250, x + 170, 950), outline=(232, 190, 104), width=7); y = 600
        if k % 2: goblet(d, x, y - 30, 190, (240, 214, 150)); [d.arc((x - 150 + i * 60, 300, x - 90 + i * 60, 360), 0, 180, fill=(90, 130, 70), width=14) for i in range(5)]
        else: d.ellipse((x - 105, y - 130, x + 75, y + 30), fill=(92, 132, 140)); d.ellipse((x + 30, y - 190, x + 120, y - 100), fill=(92, 132, 140)); d.polygon([(x + 116, y - 158), (x + 164, y - 142), (x + 114, y - 128)], fill=(230, 180, 80)); d.polygon([(x - 90, y - 60), (x - 190, y + 30), (x - 60, y - 10)], fill=(66, 100, 110)); d.ellipse((x + 74, y - 160, x + 90, y - 144), fill=(20, 16, 16)); [d.line([(x - 20 + i * 30, y + 26), (x - 20 + i * 30, y + 78)], fill=(230, 180, 80), width=7) for i in range(2)]; d.arc((x - 160, y + 20, x + 160, y + 140), 200, 340, fill=(106, 140, 74), width=14)
    for x in range(40, W, 90): d.polygon([(x, 1100), (x + 30, 1160), (x, 1220), (x - 30, 1160)], outline=(196, 150, 70), width=5)
    a = np.asarray(im, np.float32); n = np.asarray(Image.fromarray(rs.uniform(0, 255, (28, 40)).astype(np.uint8)).resize((W, H_), 3), np.float32) / 255; n2 = np.asarray(Image.fromarray(rs.uniform(0, 255, (200, 290)).astype(np.uint8)).resize((W, H_), 3), np.float32) / 255; w = np.clip((n * .7 + n2 * .5 - .93) * 7, 0, 1)[..., None]; a = a * (.78 + .34 * n[..., None]) * (1 - w) + np.array((206, 184, 150), np.float32) * w; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(O + "fresco.png")
if __name__ == "__main__": scroll(); phone(); posters(); fresco()
