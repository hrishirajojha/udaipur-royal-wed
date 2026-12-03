import json, os
import numpy as np
from PIL import Image
from chapter_finish import key_magenta, clean

SRC = "/app/strip_gen/out/bgs"
PUB = "/app/frontend/public/chapters/bg"
REV = "/app/frontend/public/strip-review/chapter-bgs"
os.makedirs(PUB, exist_ok=True)
os.makedirs(REV, exist_ok=True)

# Chapter colour each backdrop is held to (Sangeet: plum mixed 70/30 from Midnight and Rani Pink).
BASE = {"haldi": "#E8B400", "mehendi": "#4F6B2A", "sangeet": "#422043", "wedding": "#9E1B32", "reception": "#141C4A"}
SPREAD = 0.2  # REQ-355: 95% of backdrop pixels within about 20% lightness of the chapter colour
# out name: (source, max w, max h, pull toward chapter colour)
SIDES = {
    "side-haldi": ("side-haldi-a.cut.png", 700, 1100, "haldi", 0.12),
    "side-mehendi": ("side-mehendi-b.cut.png", 900, 900, "mehendi", 0.12),
    "side-sangeet": ("side-sangeet-a.cut.png", 620, 1100, "sangeet", 0.0),
    "side-wedding": ("side-wedding-a.cut.png", 1920, 820, "wedding", 0.22),
    "boat": ("side-reception-b.cut.png", 520, 400, None, 0.0),
}


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def light(a):
    return (a.max(-1) + a.min(-1)) / 510


def hold(a, base):
    b = rgb(base)
    lb = light(b[None, None])[0, 0]
    dev = np.abs(light(a) - lb)
    p95 = float(np.percentile(dev, 95))
    k = min(1.0, SPREAD / max(p95, 1e-3))
    out = b + (a - b) * k
    return out, {"p95_before": round(p95, 3), "k": round(k, 3), "p95_after": round(float(np.percentile(np.abs(light(out) - lb), 95)), 3)}


def main():
    rep = {}
    for slug, base in BASE.items():
        im = Image.open(f"{SRC}/bg-{slug}-a.png").convert("RGB")
        s = max(1920 / im.width, 1080 / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        l, t = (im.width - 1920) // 2, (im.height - 1080) // 2
        im = im.crop((l, t, l + 1920, t + 1080))
        a = np.asarray(im).astype(np.float32)
        if slug == "reception":
            # The sky came back as lighter vertical paper panels: divide out the column profile measured in the plain sky rows.
            sky = a[: int(1080 * 0.33)]
            prof = sky.mean(0) / sky.mean((0, 1))
            prof = np.clip(prof, 0.6, 1.6)
            fade = np.clip((0.72 - np.arange(1080) / 1080) / 0.14, 0, 1)[:, None, None]
            a = a / (1 + (prof[None] - 1) * fade)
            # The panel's two vertical edges also run down through the horizon glow: find them and level each row across them.
            g = np.abs(np.diff(a[:760].sum(2), axis=1)).sum(0)
            x1 = 400 + int(np.argmax(g[400:800]))
            x2 = 1120 + int(np.argmax(g[1120:1520]))
            d1s, d2s = [], []
            for y in range(0, 1080):
                row = a[y]
                d1s.append(np.median(row[x1 - 10:x1 - 2], 0) - np.median(row[x1 + 3:x1 + 11], 0))
                d2s.append(np.median(row[x2 + 3:x2 + 11], 0) - np.median(row[x2 - 10:x2 - 2], 0))
            k = np.ones(61) / 61
            sm = lambda d: np.stack([np.convolve(np.pad(np.array(d)[:, c], 30, mode="edge"), k, "valid") for c in range(3)], 1)
            d1s, d2s = sm(d1s), sm(d2s)
            # full levelling in the sky, easing out before the hills so no row gets its own offset
            wy = np.clip((720 - np.arange(1080)) / 100, 0, 1)[:, None]
            t = np.linspace(0, 1, x2 - x1 + 6)[None, :, None]
            corr = (d1s[:, None] * (1 - t) + d2s[:, None] * t) * wy[:, :, None]
            ramp = np.ones(x2 - x1 + 6)
            ramp[:6] = np.linspace(0, 1, 6)
            ramp[-6:] = np.linspace(1, 0, 6)
            a[:, x1 - 2:x2 + 4] += corr * ramp[None, :, None]
            # and paint out the 1-2px seam lines themselves
            for x in (x1, x2):
                L, R = a[:820, x - 7], a[:820, x + 7]
                for j, xx in enumerate(range(x - 6, x + 7)):
                    f = (j + 1) / 14
                    a[:820, xx] = L * (1 - f) + R * f
            print("panel edges", x1, x2)
        a, info = hold(a, base)
        out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        out.save(f"{PUB}/{slug}.webp", quality=70, method=6)
        out.save(f"{REV}/{slug}.jpg", quality=90)
        rep[slug] = {**info, "size": [1920, 1080], "kb": round(os.path.getsize(f"{PUB}/{slug}.webp") / 1024)}
    for name, (src, mw, mh, tone, pull) in SIDES.items():
        im = Image.open(f"{SRC}/{src}").convert("RGBA")
        a = np.asarray(im).astype(np.float32)
        alpha = np.minimum(a[..., 3] / 255, key_magenta(a))
        a = clean(a, alpha)
        if tone:
            b = rgb(BASE[tone])
            a[..., :3] = a[..., :3] + (b - a[..., :3]) * pull
        a[..., 3] = np.round(alpha * 255)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
        s = min(mw / im.width, mh / im.height, 1)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        im.save(f"{PUB}/{name}.webp", quality=80, method=6)
        im.save(f"{REV}/{name}.png")
        rep[name] = {"size": list(im.size), "kb": round(os.path.getsize(f"{PUB}/{name}.webp") / 1024)}
    rep["total_kb"] = sum(v["kb"] for v in rep.values() if isinstance(v, dict))
    print(json.dumps(rep))


if __name__ == "__main__":
    main()
