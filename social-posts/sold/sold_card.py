"""'collected' card for a sale thank-you post.

python3 sold_card.py <art.jpg> <title> <year> <status line> <platform> <out.jpg> [headline, default "collected"; use "sold out" for sell-outs]
  status line e.g. "1 of 3 left · 0.005 eth" or "sold out"
The post text only thanks the collector; the card carries the facts.
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import numpy as np
from PIL import Image, ImageDraw
from templates import F, grain, shadow_paste, rotate, tape

W, H = 2400, 1500
BG, INK, DIM, PINK = (16, 16, 15), (236, 232, 224), (128, 124, 117), (236, 150, 190)

def card(art_path, title, year, status, platform, out, headline="collected"):
    rng = np.random.default_rng(len(title) * 7 + 3)
    c = grain((W, H), BG, 4, seed=11).convert("RGBA"); d = ImageDraw.Draw(c)
    art = Image.open(art_path).convert("RGB")
    maxw, maxh = 1080, 1180
    s = min(maxw / art.width, maxh / art.height)
    art = art.resize((int(art.width * s), int(art.height * s)), Image.LANCZOS).convert("RGBA")
    x, y = 170 + (maxw - art.width) // 2, (H - art.height) // 2 + 10
    shadow_paste(c, rotate(art, -0.7), (x, y), (6, 12), 14, 0.7)
    for tx, ang in ((x - 34, 38 + rng.uniform(-6, 6)), (x + art.width - 120, -38 + rng.uniform(-6, 6))):
        c.alpha_composite(rotate(tape(160, 48, rng), ang), (int(tx), y - 24))
    X = 1420
    d.text((X, 430), headline, font=F("inter", 96), fill=INK)
    d.text((X + 4, 548), "thank you", font=F("serif-i", 56), fill=DIM)
    d.text((X, 730), f"“{title}”", font=F("serif-i", 84), fill=INK)
    d.text((X + 2, 838), f"({year})", font=F("type", 34), fill=DIM)
    d.text((X, 960), status, font=F("type-b", 46), fill=PINK)
    d.text((X, 1032), platform, font=F("type", 36), fill=DIM)
    d.text((W - 120, H - 62), "juujuumama.art", font=F("type", 25), fill=DIM, anchor="rs")
    c.convert("RGB").save(out, quality=90)
    print(out)

if __name__ == "__main__":
    card(*sys.argv[1:8])
