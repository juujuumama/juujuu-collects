"""image for replying to other people's open calls (e.g. a tezos tuesday guest collector) with sierra's own available works.
usage: python3 reply_card.py <out.jpg> <left> <mid_top> <mid_bottom> <right>
left/right: portrait works, shown whole. mid column: a landscape over a portrait, shown whole.
no cropping, so every work reads as itself at thumbnail size."""
import sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from templates import F, grain, shadow_paste

W, H = 2400, 1350
INK = (28, 24, 22)
GAP, ROW_H, TOP = 34, 1060, 110

def fit(p, w, h):
    return Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS).convert("RGBA")

def main(out, left, mid_top, mid_bot, right):
    ims = [Image.open(p) for p in (left, mid_top, mid_bot, right)]
    ar = [im.width / im.height for im in ims]
    # middle column width so its two works stack to ROW_H exactly
    mw = int((ROW_H - GAP) / (1 / ar[1] + 1 / ar[2]))
    lw, rw = int(ROW_H * ar[0]), int(ROW_H * ar[3])
    total = lw + mw + rw + 2 * GAP
    x = (W - total) // 2
    c = grain((W, H), (241, 233, 216), 9, seed=3).convert("RGBA")
    shadow_paste(c, fit(left, lw, ROW_H), (x, TOP), offset=(6, 10), blur=12, opacity=0.35)
    mx = x + lw + GAP
    th = int(mw / ar[1]); bh = ROW_H - GAP - th
    shadow_paste(c, fit(mid_top, mw, th), (mx, TOP), offset=(6, 10), blur=12, opacity=0.35)
    shadow_paste(c, fit(mid_bot, mw, bh), (mx, TOP + th + GAP), offset=(6, 10), blur=12, opacity=0.35)
    shadow_paste(c, fit(right, rw, ROW_H), (mx + mw + GAP, TOP), offset=(6, 10), blur=12, opacity=0.35)
    d = ImageDraw.Draw(c)
    y = TOP + ROW_H + 52
    d.text((x, y), "sierra renee", font=F("serif-i", 64), fill=(212, 70, 128))
    t = "available on objkt"
    f = F("type", 40)
    d.text((x + total - d.textlength(t, font=f), y + 16), t, font=f, fill=INK)
    c.convert("RGB").save(out, "JPEG", quality=90, optimize=True)
    print(out, os.path.getsize(out) // 1024, "KB")

if __name__ == "__main__":
    main(*sys.argv[1:6])
