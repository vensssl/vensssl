"""python cover.py graded.png out.jpg : title on the cover picture"""
import sys; from PIL import Image, ImageDraw, ImageFont, ImageFilter
im = Image.open(sys.argv[1]).convert("RGB").resize((1080, 1920), Image.LANCZOS); F = lambda s: ImageFont.truetype("../fonts/caption.ttf", s)
g = Image.new("L", (1, 1920)); [g.putpixel((0, y), int(150 * max(0, 1 - y / 760) ** .8)) for y in range(1920)]; im.paste((28, 12, 8), (0, 0), g.resize(im.size)); L = [("ROMAN", 165, (255, 246, 226)), ("HANGOVER", 340, (255, 203, 52)), ("CURE", 515, (255, 246, 226))]
T = Image.new("RGBA", im.size); S = Image.new("RGBA", im.size); d, e = ImageDraw.Draw(T), ImageDraw.Draw(S)
for t, y, c in L:
    s = 190
    while F(s).getlength(t) > 930: s -= 2
    k = int(s * .11); e.text((540, y + 16), t, font=F(s), anchor="mm", fill=(20, 8, 6, 255), stroke_width=k, stroke_fill=(20, 8, 6, 255)); d.text((540, y), t, font=F(s), anchor="mm", fill=c, stroke_width=k, stroke_fill=(30, 17, 12))
im.paste(S, (0, 0), S.filter(ImageFilter.GaussianBlur(6))); im.paste(T, (0, 0), T); im.save(sys.argv[2], quality=94, subsampling=0)
