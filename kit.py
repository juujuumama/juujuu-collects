"""juujuu collects: daily post kit.

  python3 kit.py next                 # number of the next set still to be drafted
  python3 kit.py render <no> [cache]  # render cards/<theme>.jpg + captions for one set
  python3 kit.py payload <no> <commit_sha> <alt_text_file>   # buffer create_post args (x + bluesky)
  python3 kit.py drafted <no> <x_post_id> <bluesky_post_id>  # log drafts + posted works

render picks a template from the works' colours (unless the set names one with "template"),
writes cards/<theme>.jpg (X + Bluesky safe, under 950 KB) and cards/<theme>.json with the
x and bluesky captions, the reply, the template used and the public image url.
sets keep a "no" internally for ordering only; it never appears on a card or in a post.
"""
import colorsys, io, json, os, re, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import templates as T
from make_cards import fetch

REPO_RAW = "https://raw.githubusercontent.com/juujuumama/juujuu-collects/main"
VAULT = "thevault.art/c/juujuumama"
MAX_BYTES = 950_000

def load_sets():
    return json.load(open(os.path.join(HERE, "sets.json")))

def save_sets(sets):
    json.dump(sets, open(os.path.join(HERE, "sets.json"), "w"), indent=1, ensure_ascii=False)

def mood(s, cache):
    """mean value (brightness) and saturation across the set's three works."""
    vs, ss = [], []
    for w in s["works"]:
        im = Image.open(fetch(w, cache)); im.seek(0)
        px = list(im.convert("RGB").resize((40, 40)).getdata())
        hsv = [colorsys.rgb_to_hsv(*[c / 255 for c in p]) for p in px]
        vs.append(sum(h[2] for h in hsv) / len(hsv)); ss.append(sum(h[1] for h in hsv) / len(hsv))
    return sum(vs) / 3, sum(ss) / 3

def pick_template(s, cache, previous=None):
    """dark or moody work sits best on light newsprint; bright, saturated work on a dark,
    clean ground (band / tape); everything in between on paper scraps. never repeat the
    previous day's template when another one fits."""
    v, sat = mood(s, cache)
    if v < 0.36:            fits = ["newsprint", "scraps"]
    elif sat < 0.15:        fits = ["newsprint", "tape"]
    elif sat > 0.48:        fits = ["band", "tape"]
    else:                   fits = ["scraps", "tape", "band"]
    for t in fits:
        if t != previous: return t
    return fits[0]

def overrides():
    p = os.path.join(HERE, "handles.json")
    return json.load(open(p)) if os.path.exists(p) else {}

def resolved(w, platform):
    """handle to tag, or None. a confirmed entry in handles.json wins over the vault link."""
    o = overrides().get(w["artist"], {})
    if platform in o: return o[platform]
    return w.get("x") if platform == "x" else w.get("bsky")

def plain(name):
    import unicodedata
    return unicodedata.normalize("NFKC", name).lower()          # 𝔳𝔦𝔫𝔱𝔞𝔤𝔢 → vintage

def handle_x(w):
    h = resolved(w, "x")
    return f"@{h.lower()}" if h else plain(w["artist"])      # no handle: plain username, no tag

def handle_bsky(w):
    h = resolved(w, "bluesky")
    return f"@{h.lower()}" if h else plain(w["artist"])

HEADER = "juujuu collects: a selection from my vault of over 4,000 artworks collected onchain 🔒"
REPLY = f"see my full collection → {VAULT}"

def caption(s, platform):
    """main post text; the vault link goes in the reply (REPLY)."""
    h = handle_x if platform == "x" else handle_bsky
    lines = [HEADER, ""]
    if s.get("today"): lines += [f"today's theme: {s['today']}", ""]
    return "\n".join(lines + [f"\"{w['title'].lower()}\" by {h(w)}" for w in s["works"]])

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s["theme"].lower()).strip("-")

def save_jpeg(img, path):
    for q in (92, 88, 84, 80, 76, 72):
        buf = io.BytesIO(); img.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
        if buf.tell() <= MAX_BYTES: break
    open(path, "wb").write(buf.getvalue())
    return buf.tell(), q

def render(no, cache):
    import numpy as np
    sets = load_sets(); s = next(x for x in sets if x["no"] == no)
    prev = next((x.get("template") for x in sets if x["no"] == no - 1), None)
    tname = s.get("template") or pick_template(s, cache, prev)
    rng = np.random.default_rng(no * 101 + len(tname))
    img = T.TEMPLATES[tname](s, cache, rng).convert("RGB")
    os.makedirs(os.path.join(HERE, "cards"), exist_ok=True)
    jpg = os.path.join(HERE, "cards", f"{slug(s)}.jpg")
    size, q = save_jpeg(img, jpg)
    meta = {"no": no, "theme": s["theme"], "template": tname,
            "image_url": f"{REPO_RAW}/cards/{slug(s)}.jpg",
            "caption_x": caption(s, "x"), "caption_bluesky": caption(s, "bluesky"), "reply": REPLY,
            "untagged_on_x": [w["artist"] for w in s["works"] if not resolved(w, "x")],
            "x_handles_from_vault_unconfirmed": [f'{w["artist"]} → @{w["x"]}' for w in s["works"]
                                                 if w.get("x") and "x" not in overrides().get(w["artist"], {})]}
    json.dump(meta, open(os.path.join(HERE, "cards", f"{slug(s)}.json"), "w"), indent=1, ensure_ascii=False)
    s["template"] = tname; save_sets(sets)
    print(json.dumps({**meta, "bytes": size, "jpeg_quality": q, "bluesky_chars": len(meta["caption_bluesky"])}, ensure_ascii=False, indent=1))

def mark_drafted(no, x_id, bsky_id):
    """record the buffer drafts and add the set's works to posted.json so they never repeat."""
    import datetime
    sets = load_sets(); s = next(x for x in sets if x["no"] == no)
    s["status"] = "drafted"; s["buffer"] = {"x": x_id, "bluesky": bsky_id}
    save_sets(sets)
    lp = os.path.join(HERE, "posted.json")
    led = json.load(open(lp)) if os.path.exists(lp) else {}
    for w in s["works"]:
        led[w["token"]] = {"artist": w["artist"], "title": w["title"], "theme": s["theme"],
                           "drafted": datetime.date.today().isoformat()}
    json.dump(led, open(lp, "w"), indent=1, ensure_ascii=False)

CHANNELS = {"x": ("6b0dd2028541f09ecbfb87ed", "twitter"), "bluesky": ("6b0dd2f78541f09ecbfb8ff8", "bluesky")}

def payload(no, sha, alt):
    """exact create_post arguments for both channels: a 2-post thread, card on post 1,
    vault link in the reply, saved as a draft. the image url is pinned to commit `sha`."""
    sets = load_sets(); s = next(x for x in sets if x["no"] == no)
    url = f"https://raw.githubusercontent.com/juujuumama/juujuu-collects/{sha}/cards/{slug(s)}.jpg"
    asset = [{"image": {"url": url, "metadata": {"altText": alt}}}]
    out = {}
    for plat, (cid, meta_key) in CHANNELS.items():
        text = caption(s, plat)
        out[plat] = {"channelId": cid, "schedulingType": "automatic", "saveToDraft": True,
                     "text": text, "assets": asset,
                     "metadata": {meta_key: {"thread": [{"text": text, "assets": asset}, {"text": REPLY}]}}}
    print(json.dumps(out, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "payload":
        payload(int(sys.argv[2]), sys.argv[3], open(sys.argv[4]).read().strip()); sys.exit()
    if cmd == "next":
        print(next((s["no"] for s in load_sets() if s.get("status", "planned") == "planned"), "none"))
    elif cmd == "drafted":
        mark_drafted(int(sys.argv[2]), sys.argv[3], sys.argv[4])
    elif cmd == "render":
        render(int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "cache"))
