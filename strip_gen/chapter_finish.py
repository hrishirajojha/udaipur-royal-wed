import json, os, sys
import numpy as np
from PIL import Image

SRC = "/app/strip_gen/out/chapters"
PUB = "/app/frontend/public/chapters"
REV = "/app/frontend/public/strip-review/chapters"
os.makedirs(PUB, exist_ok=True)
os.makedirs(REV, exist_ok=True)

# name: (source, max height, width cap, keyed-from-magenta?)
SPEC = {
    "urn": ("urn-a.cut.png", 900, 900, False),
    "dhol": ("dhol-a.cut.png", 760, 900, False),
    "disco": ("disco-a.cut.png", 700, 700, False),
    "car": ("car-a.cut.png", 900, 1100, False),
    "palace": (sys.argv[1] if len(sys.argv) > 1 else "palace-b.png", 1000, 1400, True),
}


def key_magenta(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = np.minimum(r, b) - g
    alpha = 1 - np.clip((m - 70) / 110, 0, 1)
    return alpha


def clean(a, alpha):
    # Despill magenta fringes: pull red/blue toward green where they dominate.
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    spill = np.clip(np.minimum(r, b) - g - 20, 0, None)
    k = np.clip(spill / 120, 0, 1) * (alpha < 0.999)
    a[..., 0] = r - spill * 0.7 * k
    a[..., 2] = b - spill * 0.9 * k
    return a


def main():
    out = {}
    for name, (src, maxh, maxw, keyed) in SPEC.items():
        im = Image.open(f"{SRC}/{src}").convert("RGBA")
        a = np.asarray(im).astype(np.float32)
        alpha = a[..., 3] / 255
        alpha = np.minimum(alpha, key_magenta(a))
        if keyed:
            h = a.shape[0]
            # The lake keeps full opacity below the waterline.
            alpha[int(h * 0.62):] = 1
            # Nano Banana painted a hazy duplicate palace band in the sky (rows 10-21%); drop it above the real dome line.
            alpha[: int(h * 0.226)] = 0
            # Pass 1b: drop the faint dark haze left between the domes, keep the lit stone.
            t0, t1 = int(h * 0.226), int(h * 0.33)
            lum = a[t0:t1, :, :3].mean(-1)
            alpha[t0:t1] *= np.clip((lum - 95) / 55, 0, 1)
        a = clean(a, alpha)
        a[..., 3] = np.round(alpha * 255)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
        s = min(maxh / im.height, maxw / im.width, 1)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        im.save(f"{PUB}/{name}.webp", quality=84, method=6)
        im.save(f"{REV}/{name}.png")
        out[name] = {"size": list(im.size), "kb": round(os.path.getsize(f"{PUB}/{name}.webp") / 1024)}
    print(json.dumps(out))


if __name__ == "__main__":
    main()
