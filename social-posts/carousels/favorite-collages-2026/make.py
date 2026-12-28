"""Favorite collages of 2026 carousel (1080x1350). usage: python3 -I make.py"""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); F = "/home/user/juujuu-collects/fonts/"
W, H = 1080, 1350; CREAM = (244, 238, 228); INK = (30, 26, 40); PINK = (214, 51, 132)
serif_i = lambda s: ImageFont.truetype(F + "instrument-serif-latin-400-italic.woff2", s)
serif = lambda s: ImageFont.truetype(F + "instrument-serif-latin-400-normal.woff2", s)
mono = lambda s: ImageFont.truetype(F + "courier-prime-latin-400-normal.woff2", s)
WORKS = [("bluesquares.jpg", "blue squares", "a vintage calvin and hobbes comic cut into squares, alternating with squares from a magazine photo of an abstract painting. so much fun to make."),
         ("violin.jpg", "violin", "made while i was teaching a collage workshop, cutting right alongside everyone."),
         ("lesamericains.jpg", "les américains", "my first time using the inside of a junk mail envelope. those patterns became something i love.")]

def taped(canvas, im, box, angle=0):
    im = im.convert("RGB"); im.thumbnail(box, Image.LANCZOS)
    pad = 14; card = Image.new("RGB", (im.width + 2 * pad, im.height + 2 * pad), (252, 250, 245)); card.paste(im, (pad, pad))
    card = card.convert("RGBA").rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 70), mask=card.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(10))
    return card, sh

def place(canvas, im, cx, cy, box, angle=0, tape=True):
    card, sh = taped(canvas, im, box, angle)
    x, y = cx - card.width // 2, cy - card.height // 2
    canvas.alpha_composite(sh, (x + 8, y + 12)); canvas.alpha_composite(card, (x, y))
    if tape:
        t = Image.new("RGBA", (150, 42), (238, 226, 170, 190)).rotate(angle + random.choice([-4, 3]), expand=True)
        canvas.alpha_composite(t, (cx - t.width // 2, y - 16))

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > maxw: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]

def footer(d, n):
    d.text((60, H - 70), "juujuumama", font=serif_i(36), fill=INK)
    d.text((W - 60, H - 64), f"favorite collages · {n}/4", font=mono(24), fill=(110, 100, 110), anchor="ra")

random.seed(7)
# cover
c = Image.new("RGBA", (W, H), CREAM + (255,)); d = ImageDraw.Draw(c)
d.text((64, 130), "my favorite", font=serif(118), fill=INK)
d.text((64, 250), "collages", font=serif_i(140), fill=INK)
d.text((70, 420), "from 2026", font=mono(40), fill=PINK)
ims = [Image.open(os.path.join(D, w[0])) for w in WORKS]
place(c, ims[0], 260, 850, (340, 500), 4); place(c, ims[2], 820, 830, (360, 460), -5); place(c, ims[1], 545, 1020, (360, 340), 2)
footer(d, 1); c.convert("RGB").save(os.path.join(D, "01-cover.jpg"), quality=93)
# one slide per work
for i, (fn, title, note) in enumerate(WORKS):
    c = Image.new("RGBA", (W, H), CREAM + (255,)); d = ImageDraw.Draw(c)
    place(c, ims[i], W // 2, 540, (820, 800), [-1.5, 1.2, -1][i])
    d.text((70, 1000), title, font=serif_i(76), fill=INK); tw = d.textlength(title, font=serif_i(76))
    d.text((70 + tw + 18, 1032), "(2026)", font=mono(28), fill=PINK)
    for k, l in enumerate(wrap(d, note, serif(40), W - 140)): d.text((70, 1100 + k * 50), l, font=serif(40), fill=(60, 54, 66))
    footer(d, i + 2); c.convert("RGB").save(os.path.join(D, f"0{i+2}-{title.replace(' ', '-').replace('é','e')}.jpg"), quality=93)
print("ok")
