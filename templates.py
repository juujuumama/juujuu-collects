"""juujuu collects — collage card templates.

usage: python3 templates.py <images_dir> <out_dir> <template> [set_no ...]
templates: scraps | newsprint | tape | band
"""
import json, os, re, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
INTER = "/usr/share/fonts/opentype/inter"
W, H = 2400, 1500
VAULT = "thevault.art/c/juujuumama"

NOTO = {"normal": [f"noto-serif-{s}-400-normal.woff2" for s in ("latin", "latin-ext", "vietnamese")],
        "italic": [f"noto-serif-{s}-400-italic.woff2" for s in ("latin", "latin-ext", "vietnamese")]}
CHAINS = {  # first font holding a glyph wins; Noto covers Yoruba / Vietnamese / accented letters
    "serif":   ["instrument-serif-latin-400-normal.woff2", "instrument-serif-latin-ext-400-normal.woff2"] + NOTO["normal"],
    "serif-i": ["instrument-serif-latin-400-italic.woff2", "instrument-serif-latin-ext-400-italic.woff2"] + NOTO["italic"],
    "type":    ["courier-prime-latin-400-normal.woff2", "courier-prime-latin-ext-400-normal.woff2"] + NOTO["normal"],
    "type-b":  ["courier-prime-latin-700-normal.woff2", "courier-prime-latin-ext-700-normal.woff2"] + NOTO["normal"],
    "type-i":  ["courier-prime-latin-400-italic.woff2", "courier-prime-latin-ext-400-italic.woff2"] + NOTO["italic"],
}

def F(name, size):
    if name == "inter": return ImageFont.truetype(f"{INTER}/Inter-Medium.otf", size)
    fonts = [ImageFont.truetype(os.path.join(FONTS, f), size) for f in CHAINS[name]
             if os.path.exists(os.path.join(FONTS, f))]
    fonts[0].chain = fonts
    return fonts[0]

# ---------- texture helpers ----------
def grain(size, base, amount=10, seed=0, blur=0.6):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amount, (size[1], size[0]))
    # low-frequency mottling, like paper fibre density
    lo = rng.normal(0, amount * 0.22, (size[1] // 160 + 2, size[0] // 160 + 2))
    lo = np.array(Image.fromarray(lo.astype(np.float32), "F").resize(size, Image.BICUBIC))
    rgb = np.array(Image.new("RGB", size, base), dtype=np.float32)
    rgb += (n + lo)[..., None]
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im

def walk(n, rng, amp, smooth=28):
    """smooth random walk + fine jitter: the profile of a torn edge."""
    x = np.cumsum(rng.normal(0, 1, n))
    x -= np.linspace(x[0], x[-1], n)                      # pin both ends
    k = np.ones(smooth) / smooth
    x = np.convolve(x, k, mode="same")
    x = x / (np.abs(x).max() + 1e-9) * amp
    fine = np.convolve(rng.normal(0, 1, n), np.ones(3) / 3, mode="same") * amp * 0.10
    bites = np.zeros(n)
    for c in rng.integers(0, n, max(1, n // 120)):          # the odd deeper nick
        wdt = int(rng.integers(4, 14)); bites[max(0, c - wdt):c + wdt] += np.hanning(len(bites[max(0, c - wdt):c + wdt])) * amp * rng.uniform(.3, .8)
    return x + fine + bites

def torn_masks(w, h, m, rng, amp=9, fringe=(2, 9), edges="tblr"):
    """returns (outer, inner) L masks of size (w+2m, h+2m).
    inner = printed area, outer = printed area + white paper fibre fringe."""
    step = 3
    def edge(length, torn):
        n = max(2, length // step + 1)
        if not torn: return np.zeros(n), np.zeros(n)
        b = walk(n, rng, amp)
        f = fringe[0] + (fringe[1] - fringe[0]) * (0.5 + 0.5 * np.sin(np.cumsum(rng.normal(0, .35, n))))
        return b, f
    pts_o, pts_i = [], []
    tb, ff = edge(w, "t" in edges)
    for i, (b, f) in enumerate(zip(tb, ff)):
        x = m + min(i * step, w); pts_o.append((x, m + b - f)); pts_i.append((x, m + b))
    rb, ff = edge(h, "r" in edges)
    for i, (b, f) in enumerate(zip(rb, ff)):
        y = m + min(i * step, h); pts_o.append((m + w - b + f, y)); pts_i.append((m + w - b, y))
    bb, ff = edge(w, "b" in edges)
    for i, (b, f) in enumerate(zip(bb, ff)):
        x = m + w - min(i * step, w); pts_o.append((x, m + h - b + f)); pts_i.append((x, m + h - b))
    lb, ff = edge(h, "l" in edges)
    for i, (b, f) in enumerate(zip(lb, ff)):
        y = m + h - min(i * step, h); pts_o.append((m + b - f, y)); pts_i.append((m + b, y))
    size = (w + 2 * m, h + 2 * m)
    o = Image.new("L", size, 0); ImageDraw.Draw(o).polygon(pts_o, fill=255)
    i_ = Image.new("L", size, 0); ImageDraw.Draw(i_).polygon(pts_i, fill=255)
    return o, i_

def shadow_paste(canvas, layer, xy, offset=(5, 9), blur=10, opacity=0.5):
    a = layer.split()[3].point(lambda v: int(v * opacity))
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0)); sh.putalpha(a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(sh, (xy[0] + offset[0], xy[1] + offset[1]))
    canvas.alpha_composite(layer, xy)

def rotate(layer, deg):
    return layer.rotate(deg, resample=Image.BICUBIC, expand=True)

def load_art(work, imgdir, w, h):
    sys.path.insert(0, HERE)
    from make_cards import cover, fetch
    return cover(Image.open(fetch(work, imgdir)), w, h, work.get("focus_x", .5), work.get("focus_y", .5), work.get("trim", False))

def torn_art(art, rng, m=24, amp=8, fringe=(3, 11), paper=(244, 240, 232), edges="tblr"):
    w, h = art.size
    outer, inner = torn_masks(w, h, m, rng, amp, fringe, edges)
    lay = Image.new("RGBA", outer.size, (0, 0, 0, 0))
    fib = grain(outer.size, paper, 6, seed=int(rng.integers(1e6)))
    lay.paste(fib, (0, 0), outer)
    lay.paste(art, (m, m), inner.crop((m, m, m + w, m + h)))
    return lay

def scrap(w, h, rng, color, m=30, amp=12, fringe=(2, 8), fiber=(246, 243, 236), seed=0):
    outer, inner = torn_masks(w, h, m, rng, amp, fringe)
    lay = Image.new("RGBA", outer.size, (0, 0, 0, 0))
    lay.paste(grain(outer.size, fiber, 5, seed + 1), (0, 0), outer)
    lay.paste(grain(outer.size, color, 9, seed + 2), (0, 0), inner)
    return lay

def tape(w, h, rng, color=(214, 196, 158), alpha=135):
    t = grain((w, h), color, 7, seed=int(rng.integers(1e6)), blur=0.8).convert("RGBA")
    a = Image.new("L", (w, h), alpha)
    d = ImageDraw.Draw(a)
    # ragged torn ends
    for side in (0, w - 1):
        for y in range(0, h, 3):
            r = int(abs(rng.normal(0, 4)))
            d.line([(side, y), (side + (r if side == 0 else -r), y)], fill=0, width=3)
    t.putalpha(a)
    return t

import unicodedata

def _has(f, cluster):
    nd = getattr(f, "_nd", None)
    if nd is None: nd = f._nd = f.getmask("\uffff").getbbox()
    base = cluster[0]
    return f.getmask(base).getbbox() not in (None, nd) or not base.strip()

def runs(text, f):
    """split text into (font, string) runs: each grapheme (base + combining marks) goes to the
    first font in f.chain that has its base glyph; graphemes no font has (emoji) are dropped."""
    chain = getattr(f, "chain", [f])
    text = unicodedata.normalize("NFC", re.sub(r"\s+", " ", text).strip())
    clusters = []
    for c in text:
        if clusters and unicodedata.combining(c): clusters[-1] += c
        else: clusters.append(c)
    out = []
    def add(cl):
        font = next((g for g in chain if _has(g, cl)), None)
        if font is None:
            plain = unicodedata.normalize("NFKC", cl)          # 𝔳𝔦𝔫𝔱 → vint, ⓢ → s
            if plain != cl:
                for c in plain: add(c)
            return
        if out and out[-1][0] is font: out[-1][1] += cl
        else: out.append([font, cl])
    for cl in clusters: add(cl)
    while out and not out[0][1].strip(): out.pop(0)
    if out: out[0][1] = out[0][1].lstrip(); out[-1][1] = out[-1][1].rstrip()
    return [r for r in out if r[1]]

def rich_len(d, rs):
    return sum(d.textlength(t, font=g) for g, t in rs)

def rich(d, xy, text, f, fill, maxw=None, anchor_baseline=False):
    """draw text with per-glyph font fallback, truncating with an ellipsis to fit maxw."""
    rs = runs(text, f)
    if maxw and rich_len(d, rs) > maxw:
        ell = d.textlength("…", font=f)
        while rs and rich_len(d, rs) + ell > maxw:
            rs[-1][1] = rs[-1][1][:-1]
            if not rs[-1][1]: rs.pop()
        if rs: rs[-1][1] = rs[-1][1].rstrip()
        rs.append([f, "…"])
    x, y = xy
    asc = f.getmetrics()[0]
    for g, t in rs:
        d.text((x, y + asc), t, font=g, fill=fill, anchor="ls")   # shared baseline across fonts
        x += d.textlength(t, font=g)
    return x

def fit(draw, text, f, maxw):
    if draw.textlength(text, font=f) <= maxw: return text
    while text and draw.textlength(text + "…", font=f) > maxw: text = text[:-1]
    return text.rstrip() + "…"

def clean(text, f):
    notdef = f.getmask("￿").getbbox()
    out = "".join(c for c in text if not c.strip() or f.getmask(c).getbbox() not in (None, notdef))
    return re.sub(r"\s+", " ", out).strip()

def label(d, x, y, w, art_name, title, chain, ink, dim, f_a, f_t, f_c, gap=(44, 40)):
    rich(d, (x, y), art_name, f_a, ink, w)
    rich(d, (x, y + gap[0]), title, f_t, ink, w)
    d.text((x, y + gap[0] + gap[1]), chain.lower(), font=f_c, fill=dim)

# ---------- templates ----------
def t_scraps(s, imgdir, rng):
    """dark charcoal; each work mounted on a torn cream paper scrap, a little askew."""
    bg = (20, 18, 16); ink, dim, gold = (238, 233, 223), (138, 132, 122), (206, 172, 102)
    c = grain((W, H), bg, 5, seed=s["no"]).convert("RGBA"); d = ImageDraw.Draw(c)
    d.text((120, 78), "juujuu collects", font=F("serif", 92), fill=ink)
    d.text((124, 200), s["theme"], font=F("type", 32), fill=dim)
    PW, PH, GAP, X0, Y0 = 600, 780, 120, 150, 300
    rots = rng.uniform(-1.6, 1.6, 3)
    for k, w in enumerate(s["works"]):
        x = X0 + k * (PW + GAP)
        art = load_art(w, imgdir, PW, PH)
        sc = scrap(PW + 56, PH + 56, rng, (231, 224, 210), seed=s["no"] * 10 + k)
        sc.paste(art, (30 + 28, 30 + 28))
        sc = rotate(sc, rots[k])
        shadow_paste(c, sc, (x - 58 - (sc.width - (PW + 116)) // 2, Y0 - 58 - (sc.height - (PH + 116)) // 2), (6, 12), 14, 0.65)
        label(d, x - 2, Y0 + PH + 58, PW, w["artist"], w["title"], w["chain"], ink, dim,
              F("type-b", 30), F("serif-i", 40), F("type", 24), gap=(42, 52))
    d.text((W - 120, H - 64), VAULT, font=F("type", 26), fill=dim, anchor="rs")
    return c

def t_newsprint(s, imgdir, rng):
    """warm newsprint ground; the works themselves torn out, with white fibre edges."""
    bg = (233, 228, 218); ink, dim, red = (28, 26, 23), (118, 112, 102), (150, 58, 40)
    c = grain((W, H), bg, 7, seed=s["no"]).convert("RGBA"); d = ImageDraw.Draw(c)
    d.text((120, 84), "juujuu collects", font=F("serif", 96), fill=ink)
    d.text((124, 196), s["theme"], font=F("serif-i", 44), fill=dim)
    d.line([(120, 268), (W - 120, 268)], fill=(190, 183, 170), width=2)
    PW, PH, GAP, X0, Y0 = 620, 800, 90, 135, 330
    for k, w in enumerate(s["works"]):
        x = X0 + k * (PW + GAP)
        art = load_art(w, imgdir, PW, PH)
        lay = rotate(torn_art(art, rng, amp=9, fringe=(3, 12)), rng.uniform(-.9, .9))
        shadow_paste(c, lay, (x - 24 - (lay.width - PW - 48) // 2, Y0 - 24 - (lay.height - PH - 48) // 2), (3, 6), 8, 0.28)
        label(d, x, Y0 + PH + 44, PW, w["artist"], w["title"], w["chain"], ink, dim,
              F("serif", 40), F("serif-i", 34), F("type", 23), gap=(44, 44))
    d.text((W - 120, H - 60), VAULT, font=F("type", 26), fill=dim, anchor="rs")
    return c

def t_tape(s, imgdir, rng):
    """near-black; clean prints held up with masking tape, hung at slightly uneven heights."""
    bg = (16, 16, 15); ink, dim, gold = (236, 232, 224), (128, 124, 117), (212, 175, 95)
    c = grain((W, H), bg, 4, seed=s["no"]).convert("RGBA"); d = ImageDraw.Draw(c)
    d.text((120, 96), "juujuu collects", font=F("inter", 60), fill=ink)
    d.text((122, 178), s["theme"], font=F("serif-i", 46), fill=dim)
    PW, PH, GAP, X0 = 620, 800, 90, 135
    ys = [312, 290, 324]; rots = [-.8, .5, -.3]
    for k, w in enumerate(s["works"]):
        x, y = X0 + k * (PW + GAP), ys[k]
        art = load_art(w, imgdir, PW, PH).convert("RGBA")
        art = rotate(art, rots[k])
        shadow_paste(c, art, (x, y), (5, 10), 12, 0.7)
        for tx, ang in ((x - 30, 38 + rng.uniform(-6, 6)), (x + PW - 120, -38 + rng.uniform(-6, 6))):
            tp = rotate(tape(150, 46, rng), ang)
            c.alpha_composite(tp, (int(tx), y - 22))
        label(d, x, 1172, PW, w["artist"], w["title"], w["chain"], ink, dim,
              F("type-b", 29), F("serif-i", 38), F("type", 23), gap=(40, 50))
    d.text((W - 120, H - 62), VAULT, font=F("type", 25), fill=dim, anchor="rs")
    return c

def t_band(s, imgdir, rng):
    """dark; clean works, and one torn strip of paper carrying the series name like a label."""
    bg = (14, 14, 14); ink, dim = (236, 232, 224), (132, 128, 120)
    c = grain((W, H), bg, 4, seed=s["no"]).convert("RGBA"); d = ImageDraw.Draw(c)
    fa, fb = F("serif", 74), F("serif-i", 52)
    w1 = d.textlength("juujuu collects", font=fa); w2 = d.textlength(f"— {s['theme']}", font=fb)
    strip = scrap(int(70 + w1 + 30 + w2 + 70), 120, rng, (234, 228, 214), m=26, amp=7, seed=s["no"] * 7)
    sd = ImageDraw.Draw(strip)
    sd.text((70, 88), "juujuu collects", font=fa, fill=(26, 24, 21), anchor="ls")
    sd.text((70 + w1 + 30, 86), f"— {s['theme']}", font=fb, fill=(105, 98, 88), anchor="ls")
    strip = rotate(strip, -1.2)
    shadow_paste(c, strip, (92, 70), (4, 8), 10, 0.6)
    PW, PH, GAP, X0, Y0 = 640, 820, 80, 120, 300
    for k, w in enumerate(s["works"]):
        x = X0 + k * (PW + GAP)
        art = load_art(w, imgdir, PW, PH)
        c.paste(art, (x, Y0))
        label(d, x, Y0 + PH + 34, PW, w["artist"], w["title"], w["chain"], ink, dim,
              F("type-b", 28), F("serif-i", 38), F("type", 23), gap=(40, 50))
    d.text((W - 120, H - 62), VAULT, font=F("type", 25), fill=dim, anchor="rs")
    return c

TEMPLATES = {"scraps": t_scraps, "newsprint": t_newsprint, "tape": t_tape, "band": t_band}

def main():
    imgdir, out, tname = sys.argv[1:4]; only = {int(a) for a in sys.argv[4:]}
    os.makedirs(out, exist_ok=True)
    for s in json.load(open(os.path.join(HERE, "sets.json"))):
        if only and s["no"] not in only: continue
        rng = np.random.default_rng(s["no"] * 101 + len(tname))
        img = TEMPLATES[tname](s, imgdir, rng).convert("RGB")
        p = os.path.join(out, f"{tname}-no-{s['no']:02d}.png"); img.save(p, optimize=True); print(p)

if __name__ == "__main__": main()
