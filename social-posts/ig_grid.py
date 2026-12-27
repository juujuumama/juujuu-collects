"""Render the Instagram grid preview from ig-grid.json.

    python3 ig_grid.py <out.jpg> [YYYY-MM-DD]   # date = "today" (defaults to today, ET)

Posts dated before today are marked posted; today's post is marked "today".
Newest at top left, 3 across, 3:4 tiles like the profile grid.
"""
import json, os, sys, datetime
from PIL import Image, ImageDraw, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, G = 360, 480, 4
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f = lambda s, b=False: ImageFont.truetype(BOLD if b else FONT, s)
NEXT = {"carousel": "reel", "reel": "still image", "gen": "carousel", "collage": "carousel", "open": "your pick"}  # 2027 cadence: carousel -> reel -> still

def main(out, today=None):
    today = today or (datetime.datetime.utcnow() - datetime.timedelta(hours=5)).date().isoformat()
    posts = json.load(open(os.path.join(HERE, "ig-grid.json")))["posts"]
    posts = sorted(posts, key=lambda p: p["n"], reverse=True)
    order = posts + ["last"]
    while len(order) % 3:
        order.append(None)
    rows = [order[i:i + 3] for i in range(0, len(order), 3)]
    P = Image.new("RGB", (3 * W + 2 * G + 48, 120 + len(rows) * (H + G) + 24), "white")
    d = ImageDraw.Draw(P)
    last = posts[0]
    d.text((24, 18), f"juujuumama grid · {today}", font=f(32, True), fill="black")
    d.text((24, 64), f"planned through {last['date']} · next up: {NEXT[last['type']]}", font=f(21), fill=(90, 90, 90))
    for r, row in enumerate(rows):
        for c, p in enumerate(row):
            x, y = 24 + c * (W + G), 120 + r * (H + G)
            if not isinstance(p, dict):
                d.rectangle((x, y, x + W, y + H), fill=(235, 235, 235))
                d.text((x + W / 2, y + H / 2), "your last post (reel)" if p == "last" else "older posts", font=f(22), fill=(140, 140, 140), anchor="mm")
                continue
            if p.get("image"):
                t = ImageOps.fit(Image.open(os.path.join(HERE, p["image"])).convert("RGB"), (W, H), Image.LANCZOS)
            else:
                t = Image.new("RGB", (W, H), (250, 236, 243) if p["type"] == "open" else (225, 225, 230))
                ImageDraw.Draw(t).text((W / 2, H / 2), p["title"], font=f(22, True), fill=(120, 120, 130), anchor="mm")
            td = ImageDraw.Draw(t)
            md = datetime.date.fromisoformat(p["date"]).strftime("%b %-d")
            td.rounded_rectangle((10, 10, 175, 46), 8, fill=(0, 0, 0))
            td.text((92, 28), f"IG{p['n']} · {md}", font=f(18, True), fill="white", anchor="mm")
            if p["type"] == "carousel":
                td.rectangle((W - 46, 14, W - 24, 36), outline="white", width=3); td.rectangle((W - 40, 20, W - 18, 42), outline="white", width=3)
            if p["type"] == "reel":
                td.polygon([(W - 44, 16), (W - 44, 44), (W - 20, 30)], fill="white")
            if p["date"] < today:
                lab, col = "✓ posted", (30, 120, 60)
            elif p["date"] == today:
                lab, col = ("TODAY · you post this reel" if p["type"] == "reel" else "TODAY · Buffer posts"), (200, 40, 110)
            else:
                lab, col = ("reel · you post by hand" if p["type"] == "reel" else None), (0, 0, 0)
            if p.get("status") == "suggested":
                lab, col = "suggestion · needs your ok", (120, 70, 170)
            if lab:
                td.rounded_rectangle((10, H - 46, W - 10, H - 10), 8, fill=col)
                td.text((W / 2, H - 28), lab, font=f(17, True), fill="white", anchor="mm")
            P.paste(t, (x, y))
    P.save(out, quality=85)
    print(out, P.size)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
