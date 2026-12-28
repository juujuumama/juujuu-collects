"""Build a 1080x1920 silent reel from stills and video clips, with text overlays.
usage: python3 make_reel.py spec.json out.mp4
spec: {"segments":[{"kind":"still"|"video","src":path,"dur":s,"start":s,"text":str,"pos":"top"|"bottom"}]}
"""
import json, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FONT = "/home/user/juujuu-collects/fonts/fraunces-latin-500-italic.woff2"  # site serif (Fraunces)

def fit_vertical(im, fg_w=None, fg_top=None):
    """Fill 1080x1920: portrait images are cropped, others sit on a blurred copy of themselves.
    fg_w/fg_top (optional): shrink the image to fg_w px wide and place its top at fg_top, leaving room for text."""
    im = im.convert("RGB")
    r = im.width / im.height
    if r <= 0.62 and not fg_w:
        s = max(W / im.width, H / im.height)
        im2 = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        x, y = (im2.width - W) // 2, (im2.height - H) // 2
        return im2.crop((x, y, x + W, y + H))
    s = max(W / im.width, H / im.height)
    bg = im.resize((round(im.width * s), round(im.height * s)), Image.BILINEAR)
    x, y = (bg.width - W) // 2, (bg.height - H) // 2
    bg = bg.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.35)
    if fg_w:
        fg = im.resize((fg_w, round(im.height * fg_w / im.width)), Image.LANCZOS)
        bg.paste(fg, ((W - fg.width) // 2, fg_top if fg_top is not None else (H - fg.height) // 2))
        return bg
    fg = im.copy(); fg.thumbnail((W, H - 500), Image.LANCZOS)
    if fg.width < W: fg = fg.resize((W, round(fg.height * W / fg.width)), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return bg

def text_layer(text, pos, size=64):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if not text: return lay
    d = ImageDraw.Draw(lay); f = ImageFont.truetype(FONT, size)
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) > W - 200: lines.append(cur); cur = w
            else: cur = t
        lines.append(cur)
    lh = round(size * 1.22); bh = lh * len(lines) + 40
    y0 = pos - bh / 2 if isinstance(pos, (int, float)) else (230 if pos == "top" else H - 330 - bh)
    bw = max(d.textlength(l, font=f) for l in lines) + 80
    d.rounded_rectangle(((W - bw) / 2, y0, (W + bw) / 2, y0 + bh), 28, fill=(245, 240, 232, 235))
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + 20 + i * lh + lh / 2), l, font=f, fill=(28, 24, 22), anchor="mm")
    return lay

def still_frames(seg):
    im = Image.open(seg["src"])
    if seg.get("square"):
        a = min(im.size); cx = seg.get("cx", 0.5)
        x = round((im.width - a) * cx); im = im.crop((x, (im.height - a) // 2, x + a, (im.height - a) // 2 + a))
    base = fit_vertical(im, seg.get("fg_w"), seg.get("fg_top"))
    n = round(seg["dur"] * FPS); z0, z1 = 1.0, seg.get("zoom", 1.08)
    for i in range(n):
        z = z0 + (z1 - z0) * i / max(1, n - 1)
        cw, ch = W / z, H / z; x, y = (W - cw) / 2, (H - ch) / 2
        yield base.crop((round(x), round(y), round(x + cw), round(y + ch))).resize((W, H), Image.BILINEAR)

def video_frames(seg):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-stream_loop", "-1", "-ss", str(seg.get("start", 0)), "-t", str(seg["dur"]), "-i", seg["src"],
           "-vf", f"setpts=PTS/{seg.get('speed', 1)},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", seg["src"]], capture_output=True, text=True).stdout.strip().split(",")
    vw, vh = int(probe[0]), int(probe[1])
    bg = None
    while True:
        b = p.stdout.read(vw * vh * 3)
        if len(b) < vw * vh * 3: break
        im = Image.frombytes("RGB", (vw, vh), b)
        if seg.get("still_bg") and seg.get("fg_w"):
            # blurred background frozen on the segment's first frame; only the artwork moves
            if bg is None: bg = fit_vertical(im, seg["fg_w"], H)
            fr = bg.copy(); fg = im.resize((seg["fg_w"], round(vh * seg["fg_w"] / vw)), Image.LANCZOS)
            fr.paste(fg, ((W - fg.width) // 2, seg.get("fg_top", (H - fg.height) // 2))); yield fr
        else:
            yield fit_vertical(im, seg.get("fg_w"), seg.get("fg_top"))

def main(spec, out):
    segs = json.load(open(spec))["segments"]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                            "-preset", "medium", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for seg in segs:
        lay = text_layer(seg.get("text", ""), seg.get("pos", "bottom"), seg.get("size", 64))
        gen = still_frames(seg) if seg["kind"] == "still" else video_frames(seg)
        for fr in gen:
            fr = fr.convert("RGBA"); fr.alpha_composite(lay)
            enc.stdin.write(fr.convert("RGB").tobytes())
    enc.stdin.close(); enc.wait(); print(out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
