"""python cover.py : lettering and grade for the cover (needs ../out/cover/0000.png from render.py cover)."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); a = cv2.imread("../out/cover/0000.png", -1); im = a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255); W, H = 1080, 1920
if im.shape[1] != W: im = np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4), 0, 1)
im = im + np.clip(.5 * (im - cv2.GaussianBlur(im, (0, 0), 1.6)), -.10, .06); hot = cv2.resize(im * np.clip((im.max(2, keepdims=True) - .84) / .16, 0, 1), (W // 6, H // 6), interpolation=cv2.INTER_AREA); im = im + cv2.resize(cv2.GaussianBlur(hot, (0, 0), 3) * .16 + cv2.GaussianBlur(hot, (0, 0), 14) * .22, (W, H)); l = (im @ np.array([.114, .587, .299], np.float32))[..., None]; im = np.clip(l + (im - l) * 1.28, 0, 1); im = im * .5 + im * im * (3 - 2 * im) * .5; y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x - 540) / 860, (y - 1060) / 1300); im = im * (1 - .45 * np.clip(r - .42, 0, 1) ** 1.4)[..., None]; im = im * (1 - .38 * np.clip((640 - y) / 420, 0, 1) ** .8)[..., None]
p = Image.fromarray((np.clip(im[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8)); F = lambda s: ImageFont.truetype("../fonts/caption.ttf", s)
def line(t, cy, width, col):
    s = 300
    while F(s).getlength(t) > width: s -= 1
    f = F(s); w = int(f.getlength(t)) + 120; h = int(s * 1.5); L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L); [d.text((60, h / 2 + o), t, font=f, anchor="lm", fill=(16, 14, 26), stroke_width=int(s * .085), stroke_fill=(16, 14, 26)) for o in (12, 6, 0)]; d.text((60, h / 2), t, font=f, anchor="lm", fill=col); bb = L.getbbox(); L = L.crop(bb); p.paste(L, (int(540 - L.width / 2), int(cy - L.height / 2)), L); print(t, "size", s, "box y", int(cy - L.height / 2), int(cy + L.height / 2), "x", int(540 - L.width / 2), int(540 + L.width / 2))
line("YOU CAN'T", 361, 940, (255, 250, 236)); line("SEE ME", 541, 820, (255, 214, 28)); os.makedirs("../../output", exist_ok=True); p.save("../../output/lemon_robbers_cover.png")
