"""tezos tuesday recap card: a grid of collected works, sorted by color.

usage: python3 recap_card.py <theme> <works.json> <out_prefix> [per_card=9] [kicker]
works.json: [{"file": path, "name": title, "artist": name}, ...]
Works are ordered automatically by color (or kept as listed with a 6th arg "keep") and split into cards of per_card,
3 columns each. Writes <out_prefix>-1.jpg, -2.jpg, ... and <out_prefix>-order.json.
"""
import sys, os, json, colorsys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from templates import F, grain, shadow_paste, rotate, tape, fit

PAPER, PINK, BLUE, INK, DIM = (241, 233, 216), (212, 70, 128), (38, 78, 170), (28, 24, 22), (120, 110, 100)
W, COLS, TILE, GAP, LABEL = 2000, 3, 520, 70, 118


def feats(path):
    im = Image.open(path).convert("RGB").resize((64, 64))
    a = np.asarray(im, dtype=np.float32).reshape(-1, 3) / 255
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in a])
    w = hsv[:, 1] * hsv[:, 2] + 1e-6
    ang = hsv[:, 0] * 2 * np.pi
    h = (np.arctan2((np.sin(ang) * w).sum(), (np.cos(ang) * w).sum()) / (2 * np.pi)) % 1
    vivid = float(w.mean()) + 0.25 * float(hsv[:, 2].mean())   # colorful + bright scores high
    return dict(hue=float((h + 0.95) % 1), chroma=float(w.mean()), light=float(hsv[:, 2].mean()), vivid=vivid)


def order(works, per):
    """vivid/bright works first, muted/dark last; within each card, hue gradient, greys at the end."""
    for w in works: w.update(feats(w["file"]))
    works.sort(key=lambda w: -w["vivid"])
    groups = [works[i:i + per] for i in range(0, len(works), per)]
    for g in groups:
        g.sort(key=lambda w: (w["chroma"] < 0.08, w["hue"] if w["chroma"] >= 0.08 else -w["light"]))
    return groups


def clean_name(n):
    n = "".join(ch for ch in n if ord(ch) < 0x2000).strip(" '@")
    return n


def cover(im, w, h):
    im = im.convert("RGB"); s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def card(theme, works, out, idx, total, kicker):
    # 2 or 4 works: a 2-column grid with bigger tiles, so the card has no dead space
    cols, tile, gap = (2, 780, 110) if len(works) in (2, 4) else (COLS, TILE, GAP)
    rows = (len(works) + cols - 1) // cols
    top = 400
    H = top + rows * (tile + LABEL) + (rows - 1) * (gap - 40) + 150
    H = max(H, int(W * 1.25)) if rows == 3 else H
    rng = np.random.default_rng(idx * 13 + 5)
    c = grain((W, H), PAPER, 9, seed=idx + 3).convert("RGBA")
    d = ImageDraw.Draw(c)
    x0 = 130
    d.text((x0, 70), "tezos tuesday", font=F("serif-i", 130), fill=PINK)
    f = F("serif-i", 150)
    tx = W - 130 - int(d.textlength(theme.upper(), font=f))
    d.text((tx, 60), theme.upper(), font=f, fill=BLUE)
    sub = kicker + (f"   ·   {idx}/{total}" if total > 1 else "")
    d.text((x0 + 4, 250), sub, font=F("type-b", 46), fill=INK)
    d.line([(x0, 325), (W - 130, 325)], fill=INK, width=3)
    gx = (W - (cols * tile + (cols - 1) * gap)) // 2
    ft, fa = F("serif-i", 40 if tile == TILE else 48), F("type", 30 if tile == TILE else 36)
    for i, wk in enumerate(works):
        r, col = divmod(i, cols)
        # center a short last row
        n_in_row = min(cols, len(works) - r * cols)
        ox = gx + (cols - n_in_row) * (tile + gap) // 2
        x = ox + col * (tile + gap)
        y = top + r * (tile + LABEL + gap - 40)
        # whole artwork, no crop: fit inside the tile box, centered, bottom-aligned to the label
        src = Image.open(wk["file"]).convert("RGB")
        s = min(tile / src.width, tile / src.height)
        art = src.resize((max(1, int(src.width * s)), max(1, int(src.height * s))), Image.LANCZOS)
        fr = Image.new("RGBA", (art.width + 24, art.height + 24), (250, 247, 240, 255))
        fr.paste(art, (12, 12))
        ax, ay = x + (tile - art.width) // 2, y + (tile - art.height)
        deg = float(rng.uniform(-1.4, 1.4))
        shadow_paste(c, rotate(fr, deg), (ax - 12, ay - 12), offset=(4, 8), blur=9, opacity=0.35)
        if rng.random() < 0.55:
            c.alpha_composite(rotate(tape(130, 40, rng), float(rng.uniform(-25, 25))), (ax + art.width // 2 - 65, ay - 30))
        d = ImageDraw.Draw(c)
        t = fit(d, f"“{wk['name'].lower()}”", ft, tile)
        d.text((x, y + tile + 26), t, font=ft, fill=INK)
        d.text((x + 2, y + tile + (78 if tile == TILE else 88)), fit(d, clean_name(wk["artist"]).lower(), fa, tile), font=fa, fill=DIM)
    d.text((W - 130, H - 70), "juujuumama.art", font=F("type", 28), fill=DIM, anchor="rs")
    c.convert("RGB").save(out, "JPEG", quality=92, optimize=True)


def main(theme, works_json, prefix, per=9, kicker="collected from the open call", keep=False):
    works = json.load(open(works_json))
    groups = [works[i:i + per] for i in range(0, len(works), per)] if keep else order(works, per)
    for i, g in enumerate(groups, 1):
        card(theme, g, f"{prefix}-{i}.jpg", i, len(groups), kicker)
        print(f"{prefix}-{i}.jpg")
    json.dump([[w["name"] for w in g] for g in groups], open(f"{prefix}-order.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[2], int(a[3]) if len(a) > 3 else 9, a[4] if len(a) > 4 else "collected from the open call", len(a) > 5 and a[5] == "keep")
