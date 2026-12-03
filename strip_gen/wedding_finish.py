import numpy as np
from PIL import Image, ImageFilter
SRC = "out/chapters"; PUB = "/app/frontend/public/chapters/wedding"; REV = "/app/frontend/public/strip-review/chapters"
def load(k):
    a = np.asarray(Image.open(f"{SRC}/{k}-a.cut.png").convert("RGBA")).astype(float)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    spill = np.clip(np.minimum(r, b) - g - 10, 0, None)
    k_ = np.clip(spill / 100, 0, 1)
    a[..., 0] = r - spill * 0.75 * k_; a[..., 2] = b - spill * 0.95 * k_
    al = np.where(al < 12, 0, al); a[..., 3] = al
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGBA")
    return im.crop(im.getbbox())
def fit(im, w):
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width > w else im
def blur(im, r):
    # premultiplied blur so edges don't pick up dark fringes
    a = np.asarray(im).astype(float); al = a[..., 3:4] / 255
    pm = Image.fromarray(np.clip(np.concatenate([a[..., :3] * al, a[..., 3:4]], -1), 0, 255).astype("uint8"), "RGBA").filter(ImageFilter.GaussianBlur(r))
    b = np.asarray(pm).astype(float); al2 = np.maximum(b[..., 3:4] / 255, 1e-3)
    return Image.fromarray(np.clip(np.concatenate([b[..., :3] / al2, b[..., 3:4]], -1), 0, 255).astype("uint8"), "RGBA")
out = {}
for k, name in (("weddhol", "dhol"), ("trumpet", "trumpet")):
    im = load(k)
    d = fit(im, 640); d.save(f"{PUB}/{name}.webp", quality=80, method=6)
    m = blur(fit(im, 420), 2.2); m.save(f"/app/frontend/public/chapters/m/wedding/{name}.webp", quality=84, method=6)
    fit(im, 700).save(f"{REV}/wedding-{name}.png")
    out[name] = (d.size, m.size)
im = load("pigeons"); a = np.asarray(im)[..., 3]
cols = a.max(0) > 20; runs = []; s = None
for x, c in enumerate(list(cols) + [False]):
    if c and s is None: s = x
    if not c and s is not None:
        if x - s > 40: runs.append((s, x))
        s = None
frames = [im.crop((x0, 0, x1, im.height)) for x0, x1 in runs[:3]]
frames = [f.crop(f.getbbox()) for f in frames]
W = max(f.width for f in frames); H = max(f.height for f in frames)
cell = 180; sc = cell / max(W, H)
sheet = Image.new("RGBA", (cell * 3, cell), (0, 0, 0, 0))
for i, f in enumerate(frames):
    f2 = f.resize((round(f.width * sc), round(f.height * sc)), Image.LANCZOS)
    sheet.paste(f2, (i * cell + (cell - f2.width) // 2, (cell - f2.height) // 2), f2)
sheet.save(f"{PUB}/pigeons.webp", quality=86, method=6); sheet.save(f"{REV}/wedding-pigeons.png")
out["pigeons"] = (len(runs), sheet.size)
print(out)
