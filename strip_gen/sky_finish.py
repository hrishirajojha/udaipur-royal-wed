import json, os
import numpy as np
from PIL import Image

SRC = "/app/strip_gen/out/sky/sky-a.png"
PUB = "/app/frontend/public/sky"
REV = "/app/frontend/public/strip-review/sky"
os.makedirs(PUB, exist_ok=True)
os.makedirs(REV, exist_ok=True)
strip = np.asarray(Image.open("/app/frontend/public/strip/strip-01.webp").convert("RGB")).astype(np.float32)
STRIP_ROWS = strip.mean(1)  # mean colour per art row of the strip's painted sky
PEEK, TIP = 0.02, 0.84  # CONFIG.strip.domePeek / domeTip


def art_row(h, vw, vh, phone):
    k = (vw * (2 if phone else 1)) / 1792
    tile = 1344 * k
    off = vh * (1 - PEEK) - TIP * tile
    off = off if phone else min(0, off)
    return (h * vh - off) / k


def match(a, view, phone):
    # REQ-401: pull each plate row toward the strip sky colour at the same screen height, so the feathered seam has no colour step.
    vw, vh = view
    H, W = a.shape[:2]
    shown = max(vw / W, vh / H)  # object-fit: cover, anchored at the bottom
    out = a.copy()
    for y in range(H):
        h = 1 - (H - y) * shown / vh
        w = np.clip((h - 0.40) / 0.40, 0, 1)
        w = w * w * (3 - 2 * w)
        if w <= 0:
            continue
        r = int(np.clip(art_row(h, vw, vh, phone), 0, 1340))
        row = out[y]
        mean = row.mean(0)
        row = mean + (row - mean) * (1 - 0.6 * w)
        out[y] = row + (STRIP_ROWS[r] - mean) * w
    return out


im = Image.open(SRC).convert("RGB")
W, H = im.size
d = im.crop((0, H - round(W * 10 / 16), W, H)).resize((1920, 1200), Image.LANCZOS)
pw = round(H * 9 / 16)
p = im.crop(((W - pw) // 2, 0, (W - pw) // 2 + pw, H)).resize((1080, 1920), Image.LANCZOS)
rep = {}
for name, img, view, phone in (("sky-desktop", d, (1470, 800), False), ("sky-phone", p, (390, 844), True)):
    a = match(np.asarray(img).astype(np.float32), view, phone)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    out.save(f"{PUB}/{name}.webp", quality=90, method=6)
    out.save(f"{REV}/{name}.jpg", quality=90)
    rep[name] = {"size": list(out.size), "kb": round(os.path.getsize(f"{PUB}/{name}.webp") / 1024)}
im.save(f"{REV}/raw-sky-a.jpg", quality=88)
Image.open("/app/strip_gen/out/sky/sky-b.png").convert("RGB").save(f"{REV}/raw-sky-b.jpg", quality=88)
print(json.dumps(rep))
