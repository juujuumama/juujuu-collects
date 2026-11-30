"""juujuu collects — card generator.

usage: python3 make_cards.py <images_dir> [set_no ...]
reads sets.json (next to this file); each work's image is cached in images_dir as "src",
downloaded from its "image" url the first time.
writes no-XX-<theme>/card.png and caption.txt next to this file.
"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/opentype/inter"
W, H = 2400, 1500
BG, CREAM, GOLD = "#0e0e0e", "#f0ece4", "#d4af5f"
GREY, GREY_DIM = "#8f8b84", "#6c6964"
VAULT = "thevault.art/c/juujuumama"

def font(name, size): return ImageFont.truetype(os.path.join(FONT_DIR, f"Inter-{name}.otf"), size)
F_BRAND, F_THEME, F_NO = font("SemiBold", 64), font("Italic", 38), font("SemiBold", 56)
F_ARTIST, F_TITLE, F_CHAIN, F_FOOT = font("SemiBold", 32), font("Italic", 29), font("Regular", 23), font("Regular", 26)

M = 120             # side margin
GAP = 84            # space between panels
PW = (W - 2 * M - 2 * GAP) // 3   # panel width
PH = 860            # panel height (portrait)
PY = 290            # panel top
FRAME = 3           # cream frame thickness

def renderable(text, f):
    """drop characters Inter can't draw (emoji, fancy unicode) so they don't render as boxes."""
    notdef = f.getmask("￿").getbbox()
    keep = "".join(c for c in text if c == " " or f.getmask(c).getbbox() not in (None, notdef) or not c.strip())
    return re.sub(r"\s+", " ", keep).strip()

def fit(draw, text, f, maxw):
    if draw.textlength(text, font=f) <= maxw: return text
    while text and draw.textlength(text + "…", font=f) > maxw: text = text[:-1]
    return text.rstrip() + "…"

def trim_mat(im, tol=10):
    """peel off flat borders/mats baked into the file (e.g. a black mat with a white keyline)."""
    from PIL import ImageStat
    g = im.convert("L"); l, t, r, b = 0, 0, g.width, g.height
    flat = lambda box: ImageStat.Stat(g.crop(box)).stddev[0] < tol
    while r - l > 50 and flat((l, t, l + 1, b)): l += 1
    while r - l > 50 and flat((r - 1, t, r, b)): r -= 1
    while b - t > 50 and flat((l, t, r, t + 1)): t += 1
    while b - t > 50 and flat((l, b - 1, r, b)): b -= 1
    pad = max(2, (r - l) // 200)   # shave a hair more to lose anti-aliased edge pixels
    return im.crop((l + pad, t + pad, r - pad, b - pad))

def fetch(w, images_dir):
    """local path for a work's image, downloading it from w["image"] on first use."""
    path = os.path.join(images_dir, w["src"])
    if not os.path.exists(path):
        import urllib.request
        os.makedirs(images_dir, exist_ok=True)
        req = urllib.request.Request(w["image"], headers={"User-Agent": "juujuu-collects"})
        with urllib.request.urlopen(req, timeout=120) as r, open(path + ".part", "wb") as f:
            f.write(r.read())
        os.replace(path + ".part", path)
    return path

def cover(im, w, h, fx=0.5, fy=0.5, trim=False):
    im = ImageOps.exif_transpose(im)
    if getattr(im, "n_frames", 1) > 1: im.seek(0)
    im = im.convert("RGBA")
    flat = Image.new("RGB", im.size, BG); flat.paste(im, mask=im.split()[3])
    if trim: flat = trim_mat(flat)
    return ImageOps.fit(flat, (w, h), Image.LANCZOS, centering=(fx, fy))

def handle_text(w):
    return f"@{w['x'].lower()}" if w.get("x") else f"[@handle? — {w['artist'].lower()}]"

def caption(s):
    lines = [f"juujuu collects no. {s['no']:02d} ✦", ""]
    for w in s["works"]:
        lines.append(f"\"{w['title'].lower()}\" by {handle_text(w)}")
    lines += ["", s["why"].lower(), "", f"full collection → {VAULT}"]
    return "\n".join(lines) + "\n"

def card(s, images_dir):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    d.text((M, 96), "juujuu collects", font=F_BRAND, fill=CREAM)
    d.text((M, 182), s["theme"], font=F_THEME, fill=GREY)
    d.text((W - M, 100), f"no. {s['no']:02d}", font=F_NO, fill=GOLD, anchor="ra")
    for k, w in enumerate(s["works"]):
        x = M + k * (PW + GAP)
        art = cover(Image.open(fetch(w, images_dir)), PW, PH, w.get("focus_x", .5), w.get("focus_y", .5), w.get("trim", False))
        img.paste(art, (x, PY))
        d.rectangle([x - FRAME, PY - FRAME, x + PW + FRAME - 1, PY + PH + FRAME - 1], outline=CREAM, width=FRAME)
        ty = PY + PH + 34
        d.text((x, ty), fit(d, renderable(w["artist"], F_ARTIST), F_ARTIST, PW), font=F_ARTIST, fill=CREAM)
        d.text((x, ty + 46), fit(d, renderable(w["title"], F_TITLE), F_TITLE, PW), font=F_TITLE, fill="#cfcac1")
        d.text((x, ty + 90), w["chain"].lower(), font=F_CHAIN, fill=GREY_DIM)
    d.text((W - M, H - 70), VAULT, font=F_FOOT, fill=GREY, anchor="rs")
    return img

def main():
    images_dir = sys.argv[1]; only = {int(a) for a in sys.argv[2:]}
    for s in json.load(open(os.path.join(HERE, "sets.json"))):
        if only and s["no"] not in only: continue
        folder = os.path.join(HERE, f"no-{s['no']:02d}-" + re.sub(r"[^a-z0-9]+", "-", s["theme"].lower()).strip("-"))
        os.makedirs(folder, exist_ok=True)
        card(s, images_dir).save(os.path.join(folder, "card.png"), optimize=True)
        open(os.path.join(folder, "caption.txt"), "w").write(caption(s))
        print("wrote", folder)

if __name__ == "__main__": main()
