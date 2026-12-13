"""reply image: works in rows, each with a title + price caption (for calls that ask for prices).
usage: python3 grid_card.py <out.jpg> "<footer right>" <layout> <img>::<title>::<price> ...
layout = works per row, e.g. 22 (2x2) or 31 (three on top, one below).
works are shown whole (no crop); every row spans the same width, shrunk to fit the canvas.
THEME=dark for a charcoal background.
canvas is 1800x1800 unless CARD_SIZE is set, e.g. CARD_SIZE=2400x1350 for one wide row."""
import sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from templates import F, grain, shadow_paste

W, H = map(int, os.environ.get("CARD_SIZE", "1800x1800").split("x"))
INK, PINK = (28, 24, 22), (212, 70, 128)
GAP, CAP, ROWGAP, FOOT = 36, 104, 30, 150
ROW_W = W - 280

SYM = "☆"  # glyphs the card fonts lack; drawn with DejaVu Sans Mono (ꜩ and Ξ are spelled out as tez / eth)

def text(d, xy, s, font, fill, bold=False):
    """draw s, swapping in DejaVu for SYM characters."""
    from PIL import ImageFont
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono%s.ttf" % ("-Bold" if bold else ""), font.size)
    x, y = xy
    for ch in s:
        f = fb if ch in SYM else font
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f)

DARK = os.environ.get("THEME") == "dark"  # charcoal palette from the juujuu collects "scraps" template
BG = (20, 18, 16) if DARK else (241, 233, 216)
TXT = (238, 233, 223) if DARK else INK
DIM = (150, 144, 134) if DARK else INK
ACC = (232, 112, 162) if DARK else PINK

def main(out, footer, layout, items):
    c = grain((W, H), BG, 5 if DARK else 9, seed=3).convert("RGBA")
    d = ImageDraw.Draw(c)
    ft, fp = F("type-b", 32), F("type", 30)
    rows, i = [], 0
    for n in map(int, layout):
        rows.append(items[i:i + n]); i += n
    ars = [sum(Image.open(p).width / Image.open(p).height for p, *_ in r) for r in rows]
    fixed = len(rows) * CAP + (len(rows) - 1) * ROWGAP
    gaps = [(len(r) - 1) * GAP for r in rows]
    row_w = ROW_W
    while sum((row_w - g) / a for g, a in zip(gaps, ars)) + fixed > H - FOOT - 60:
        row_w -= 4
    hs = [int((row_w - g) / a) for g, a in zip(gaps, ars)]
    block = sum(hs) + fixed
    x0 = (W - row_w) // 2
    y = (H - FOOT - block) // 2 + 10
    for row, h in zip(rows, hs):
        ims = [Image.open(p).convert("RGB") for p, *_ in row]
        ar = [im.width / im.height for im in ims]
        x = x0
        for im, a, (_, title, price) in zip(ims, ar, row):
            w = int(h * a)
            shadow_paste(c, im.resize((w, h), Image.LANCZOS).convert("RGBA"), (x, y),
                         offset=(6, 10), blur=12, opacity=0.65 if DARK else 0.35)
            d = ImageDraw.Draw(c)
            text(d, (x, y + h + 18), title, ft, TXT, bold=True)
            text(d, (x, y + h + 58), price.replace("ꜩ", " tez").replace("Ξ", " eth"), fp, ACC)
            x += w + GAP
        y += h + CAP + ROWGAP
    fy = H - FOOT + 10
    d.text((x0, fy), "sierra renee", font=F("serif-i", 64), fill=ACC)
    f = F("type", 36)
    d.text((x0 + row_w - d.textlength(footer, font=f), fy + 18), footer, font=f, fill=DIM)
    c.convert("RGB").save(out, "JPEG", quality=90, optimize=True)
    print(out, os.path.getsize(out) // 1024, "KB, rows end at", y)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], [a.split("::") for a in sys.argv[4:]])
