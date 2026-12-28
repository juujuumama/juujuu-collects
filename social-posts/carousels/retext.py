"""Re-set the text panel of the 2026-shows + art-and-tools carousels in the newer fonts
(Instrument Serif + Courier Prime, as in favorite-collages-2026). Originals are in git (668dfa7).
usage: python3 -I retext.py"""
import os, subprocess, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); F = "/home/user/juujuu-collects/fonts/"
W, H = 1080, 1350; INK = (30, 26, 40); BODY = (60, 54, 66); GREY = (110, 100, 110)
SER = lambda s: ImageFont.truetype(F + "instrument-serif-latin-400-normal.woff2", s)
SERI = lambda s: ImageFont.truetype(F + "instrument-serif-latin-400-italic.woff2", s)
MONO = lambda s: ImageFont.truetype(F + "courier-prime-latin-400-normal.woff2", s)
# headline: words wrapped in *...* are set in italic (they were underlined in the old design)
SLIDES = {
 "2026-shows": [
  ("last year my art traveled *around the world.*", "a few highlights from 2026 — from a summit in tokyo to the uk's busiest airport to my hometown.", "swipe →"),
  ("my work went to *tokyo, japan.*", "ai psychosis summit ii: angel wings, at miyashita park in shibuya with neort. i showed crystal republic general assembly.", "crystal republic general assembly · shibuya, tokyo"),
  ("festival of flight took over *heathrow* in london, uk.", "a large-format digital display at the uk's busiest airport, seen by millions of travellers all summer.", "festival of flight · heathrow airport"),
  ("then *italy,* at a symposium on electronic arts.", "algorithmic narratives at senseable, villa genoese zerbi — with my generative video, midjourney medical.", "midjourney medical · generative video, 2026"),
  ("my first time at *the canal street show.*", "vol. 6: beyond the veil at lume studios, where my piece department of nothing played on one of the screens.", "department of nothing · 393 broadway"),
  ("algorithmic bloom went *big* in philly.", "root 2 fruit festival, 3rd annual, at cira green — curated by forbidden fruit.", "algorithmic bloom · cira green"),
  ("my first exhibition in *my hometown.*", "code girl at pictorial foundation artspace — it's my world as a 36 × 54 in print, part of upstate art weekend.", "it's my world · signed first-edition print"),
  ("next stop: *barcelona,* march 2027.", "the ai design awards 2026 winners' exhibition at palau dalmases. see every show at juujuumama.art.", "link in bio")],
 "art-and-tools": [
  ("hi, i'm sierra renee. i make art a lot of *different ways.*", "i go by juujuumama — a multidisciplinary artist from the hudson valley, rooted in afrofuturism + surrealism. here's every medium and tool i use.", "swipe →"),
  ("it all starts with *paper.*", "i've been cutting and gluing since i was a kid — vintage magazines, found paper, tiny miniature collages.", "scissors · glue · found paper"),
  ("then there's *paint.*", "acrylic, oil pastel and mixed media on canvas — most of it still lives on the walls at home.", "acrylic · oil pastel · canvas"),
  ("i train *my own ai models* on my own imagery.", "so the machine learns from my hand — not someone else's.", "p(ai)nted · juujuucollage · cut from elsewhere · neon dreamscape"),
  ("i build *worlds* in midjourney.", "surreal, jewel-toned, afrofuturist — and always centered on blackness.", "midjourney · the crystal republic · pretty things"),
  ("i built *juujuu scrap* for digital collage.", "it turns found paper into new work with halftone, riso, photocopy and torn edges.", "juujuu scrap · free in your browser"),
  ("*juujuu mosh* is my glitch studio.", "palettes from my distortion studies, plus torn paper, glitter paint and stone textures — out as gifs + video.", "juujuu mosh · stills, gifs + video"),
  ("i *overpaint* in juujuu scribble.", "asemic writing, stamps, pen and palette knife — saved as a time-lapse. juujuu xxl gets it print-ready.", "juujuu scribble · juujuu xxl"),
  ("sometimes the work becomes *fashion* or a *character.*", "like my robbin hood collection — or billie the blue yeti.", "ai fashion · original characters"),
  ("one practice. many tools. all rooted in *afrofuturism* + memory.", "see the work and try the tools for free at juujuumama.art", "link in bio")]}
FILES = {"2026-shows": "juujuumama-2026-shows-%02d.jpg", "art-and-tools": "juujuumama-carousel-%02d.jpg"}

def original(folder, fn):
    b = subprocess.run(["git", "-C", D, "show", f"668dfa7:social-posts/carousels/{folder}/{fn}"], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert("RGB")

def panel_top(im):
    a = np.asarray(im).astype(int); cream = a[1300, 540]
    for y in range(780, 1000):
        if np.abs(a[y] - cream).max(axis=1).max() < 18: return y + 4, tuple(int(v) for v in cream)
    return 900, tuple(int(v) for v in cream)

def headline(d, text, y, maxw, size=86):
    words = []
    for i, part in enumerate(text.split("*")):
        words += [(w, i % 2 == 1) for w in part.split()]
    lines, cur, cw = [], [], 0
    for w, it in words:
        f = SERI(size) if it else SER(size); ww = d.textlength(w + " ", font=f)
        if cur and cw + d.textlength(w, font=f) > maxw: lines.append(cur); cur, cw = [], 0
        cur.append((w, it)); cw += ww
    lines.append(cur)
    for line in lines:
        x = 70
        for w, it in line:
            f = SERI(size) if it else SER(size); d.text((x, y), w, font=f, fill=INK); x += d.textlength(w + " ", font=f)
        y += round(size * 1.0)
    return y

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > maxw: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]

for folder, slides in SLIDES.items():
    n = len(slides)
    for i, (head, body, label) in enumerate(slides, 1):
        fn = FILES[folder] % i; im = original(folder, fn); top, cream = panel_top(im)
        d = ImageDraw.Draw(im); d.rectangle((0, top, W, H), fill=cream)
        y = headline(d, head, top + 24, W - 140)
        for k, l in enumerate(wrap(d, body, SER(42), W - 140)): d.text((70, y + 30 + k * 50), l, font=SER(42), fill=BODY)
        lab = wrap(d, label, MONO(24), 560)
        for k, l in enumerate(lab):
            yy = H - 72 - (len(lab) - 1 - k) * 30
            if l.endswith("→"):  # Courier Prime has no arrow glyph
                l = l[:-1].rstrip(); d.text((70, yy), l, font=MONO(24), fill=GREY)
                d.text((70 + d.textlength(l + " ", font=MONO(24)), yy - 2), "→", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 22), fill=GREY)
            else: d.text((70, yy), l, font=MONO(24), fill=GREY)
        d.text((W - 70, H - 72), f"@juujuumama · {i:02d}/{n:02d}", font=MONO(24), fill=GREY, anchor="ra")
        im.save(os.path.join(D, folder, fn), quality=93)
print("ok")
