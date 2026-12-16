"""'collected' card for several works from one series (same look as sold_card.py).

python3 sold_multi.py <out.jpg> <series> <status line> <platform> <headline> <art1> <title1> [<art2> <title2> ...]
Up to 4 works as a 2x2 grid (5-6 works: 3 across, last row centered) of taped prints on the left; text on the right.
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import numpy as np
from PIL import Image, ImageDraw
from templates import F, grain, shadow_paste, rotate, tape, fit

W, H = 2400, 1500
BG, INK, DIM, PINK = (16, 16, 15), (236, 232, 224), (128, 124, 117), (236, 150, 190)


def card(out, series, status, platform, headline, works):
    rng = np.random.default_rng(len(series) * 7 + len(works))
    c = grain((W, H), BG, 4, seed=11).convert("RGBA")
    n = len(works)
    cols = 3 if n > 4 else (2 if n > 1 else 1)
    rows = (n + cols - 1) // cols
    cw, ch = (380, 505) if cols == 3 else (520, 600)   # cell size for each print (art box), label below
    gapx, gapy, label = (50, 60, 70) if cols == 3 else (70, 40, 70)
    gw = cols * cw + (cols - 1) * gapx
    gh = rows * (ch + label) + (rows - 1) * gapy
    x0, y0 = 150 + (1220 - gw) // 2, (H - gh) // 2 + 10
    d = ImageDraw.Draw(c)
    for i, (path, title) in enumerate(works):
        r, k = divmod(i, cols)
        inrow = min(cols, n - r * cols)
        cx = x0 + (cols - inrow) * (cw + gapx) // 2 + k * (cw + gapx)
        cy = y0 + r * (ch + label + gapy)
        art = Image.open(path).convert("RGB")
        s = min(cw / art.width, ch / art.height)
        art = art.resize((int(art.width * s), int(art.height * s)), Image.LANCZOS).convert("RGBA")
        ax, ay = cx + (cw - art.width) // 2, cy + (ch - art.height)
        shadow_paste(c, rotate(art, float(rng.uniform(-1.2, 1.2))), (ax, ay), (6, 12), 14, 0.7)
        c.alpha_composite(rotate(tape(130, 42, rng), float(rng.uniform(-30, 30))), (ax + art.width // 2 - 65, ay - 22))
        d = ImageDraw.Draw(c)
        d.text((cx + cw // 2, cy + ch + 22), fit(d, f"“{title}”", F("serif-i", 38), cw), font=F("serif-i", 38), fill=INK, anchor="mt")
    X = 1500
    d.text((X, 400), headline, font=F("inter", 96), fill=INK)
    d.text((X + 4, 518), "thank you", font=F("serif-i", 56), fill=DIM)
    d.text((X, 700), series, font=F("serif-i", 84), fill=INK)
    d.text((X, 860), status, font=F("type-b", 46), fill=PINK)
    d.text((X, 932), platform, font=F("type", 36), fill=DIM)
    d.text((W - 120, H - 62), "juujuumama.art", font=F("type", 25), fill=DIM, anchor="rs")
    c.convert("RGB").save(out, quality=90)
    print(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    out, series, status, platform, headline = a[:5]
    rest = a[5:]
    card(out, series, status, platform, headline, list(zip(rest[0::2], rest[1::2])))
