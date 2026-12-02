"""tezos tuesday open call card.
usage: python3 tt_card.py <theme> <out.jpg> <art1> [art2]
art1 lands top right (landscape works best), art2 lower right (portrait works best)."""
import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from templates import F, grain, torn_art, shadow_paste, rotate, tape, scrap

W, H = 2400, 1350
PINK, BLUE, INK = (212, 70, 128), (38, 78, 170), (28, 24, 22)

def cover(im, w, h):
    im = im.convert("RGB"); iw, ih = im.size; s = max(w / iw, h / ih)
    im = im.resize((int(iw * s) + 1, int(ih * s) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def star(d, cx, cy, r, color, width=5):
    import math
    pts = [(cx + r * math.cos(math.radians(-90 + i * 144)), cy + r * math.sin(math.radians(-90 + i * 144))) for i in range(6)]
    d.line(pts, fill=color, width=width, joint="curve")

def main(theme, out, arts):
    rng = np.random.default_rng(7)
    c = grain((W, H), (241, 233, 216), 9, seed=3).convert("RGBA")
    d = ImageDraw.Draw(c)
    # pink torn scrap behind the theme word
    # lettering
    x = 120
    d.text((x, 120), "tezos tuesday", font=F("serif-i", 190), fill=PINK)
    d.text((x + 6, 380), "O P E N   C A L L", font=F("type-b", 96), fill=INK)
    d.line([(x, 520), (x + 900, 520)], fill=INK, width=4)
    t = theme.upper()
    size = 360
    while d.textlength(t, font=F("serif-i", size)) > 1080 and size > 140: size -= 10
    f = F("serif-i", size); tw = int(d.textlength(t, font=f))
    bb = d.textbbox((0, 0), t, font=f); th = bb[3] - bb[1]
    ty = 600 + (500 - th) // 2 - bb[1]
    sc = scrap(tw + 120, th + 110, rng, (240, 196, 206), seed=11)
    shadow_paste(c, rotate(sc, 2), (x - 80, ty + bb[1] - 85), blur=8, opacity=0.25)
    d = ImageDraw.Draw(c)
    d.text((x, ty), t, font=f, fill=BLUE)
    d.text((x + 6, 1180), "drop your objkt links in the replies", font=F("type", 52), fill=INK)
    for (sx, sy, r, col) in [(1180, 190, 34, INK), (1110, 560, 24, PINK), (70, 600, 22, INK), (1240, 1060, 28, PINK), (60, 1120, 20, INK)]:
        star(d, sx, sy, r, col)
    # art
    spots = [((900, 600), (1330, 110), -4), ((540, 720), (1680, 520), 5)]
    for i, p in enumerate(arts[:2]):
        (w, h), (px, py), deg = spots[i]
        lay = rotate(torn_art(cover(Image.open(p), w, h), rng), deg)
        shadow_paste(c, lay, (px, py), offset=(8, 14), blur=14, opacity=0.45)
        tp = rotate(tape(240, 70, rng), deg + 8)
        c.alpha_composite(tp, (px + lay.width // 2 - 120, py - 20))
    c.convert("RGB").save(out, "JPEG", quality=92, optimize=True)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
