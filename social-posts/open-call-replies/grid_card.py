"""2x2 reply image with a title + price caption under each work (for calls that ask for prices).
usage: python3 grid_card.py <out.jpg> "<footer right>" <img>::<title>::<price> x4
row 1 = works 1-2, row 2 = works 3-4. works are shown whole (no crop); each row is
scaled to the same width, so pair a landscape with a portrait in each row."""
import sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from templates import F, grain, shadow_paste

W, H = 1800, 1800
INK, PINK = (28, 24, 22), (212, 70, 128)
GAP, ROW_W, CAP, ROWGAP, FOOT = 36, 1520, 104, 30, 150

def main(out, footer, items):
    c = grain((W, H), (241, 233, 216), 9, seed=3).convert("RGBA")
    d = ImageDraw.Draw(c)
    ft, fp = F("type-b", 32), F("type", 30)
    x0 = (W - ROW_W) // 2
    rows = (items[:2], items[2:4])
    hs = [int((ROW_W - GAP) / sum(Image.open(p).width / Image.open(p).height for p, *_ in r)) for r in rows]
    block = sum(hs) + 2 * CAP + ROWGAP
    y = (H - FOOT - block) // 2 + 10
    for row, h in zip(rows, hs):
        ims = [Image.open(p).convert("RGB") for p, *_ in row]
        ar = [im.width / im.height for im in ims]
        x = x0
        for im, a, (_, title, price) in zip(ims, ar, row):
            w = int(h * a)
            shadow_paste(c, im.resize((w, h), Image.LANCZOS).convert("RGBA"), (x, y),
                         offset=(6, 10), blur=12, opacity=0.35)
            d = ImageDraw.Draw(c)
            d.text((x, y + h + 18), title, font=ft, fill=INK)
            d.text((x, y + h + 58), price, font=fp, fill=PINK)
            x += w + GAP
        y += h + CAP + ROWGAP
    fy = H - FOOT + 10
    d.text((x0, fy), "sierra renee", font=F("serif-i", 64), fill=PINK)
    f = F("type", 36)
    d.text((x0 + ROW_W - d.textlength(footer, font=f), fy + 18), footer, font=f, fill=INK)
    c.convert("RGB").save(out, "JPEG", quality=90, optimize=True)
    print(out, os.path.getsize(out) // 1024, "KB, rows end at", y)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], [a.split("::") for a in sys.argv[3:7]])
