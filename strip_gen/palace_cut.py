import json, os
import numpy as np
from PIL import Image
from chapter_finish import key_magenta, clean

# Reception palace re-cut: birefnet silhouette for the building, the lake kept separately, both ends faded wide.
SRC = "/app/strip_gen/out/chapters"
raw = Image.open(f"{SRC}/palace-b.png").convert("RGBA")
cut = Image.open(f"{SRC}/palace-b.cut.png").convert("RGBA").resize(raw.size, Image.LANCZOS)
a = np.asarray(raw).astype(np.float32)
h, w = a.shape[:2]
top, water = int(h * 0.226), int(h * 0.62)

alpha = np.asarray(cut.getchannel("A")).astype(np.float32) / 255
alpha = np.minimum(alpha, key_magenta(a))
alpha[:top] = 0
# Any leftover sky/haze inside the silhouette: dim, low-saturation pixels close to the night indigo go transparent.
rgb = a[..., :3]
lum = rgb.mean(-1)
sat = rgb.max(-1) - rgb.min(-1)
haze = np.clip((110 - lum) / 40, 0, 1) * np.clip((70 - sat) / 40, 0, 1)
alpha[top:water] *= 1 - haze[top:water]
# Lake: full opacity below the waterline, fading gently at the bottom.
yy = np.arange(h)[:, None]
lake = np.clip((h - yy) / (h * 0.16), 0, 1)
alpha[water:] = lake[water:]
# Wide horizontal fades (18% of the width each side) for the building and the water alike.
xx = np.arange(w)[None, :]
edge = int(w * 0.18)
fx = np.clip(np.minimum(xx, w - 1 - xx) / edge, 0, 1)
fx = fx * fx * (3 - 2 * fx)
alpha *= fx
a = clean(a, alpha)
a[..., 3] = np.round(alpha * 255)
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
im = im.crop((0, top, w, h))
s = min(1000 / im.height, 1400 / im.width, 1)
im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
im.save("/app/frontend/public/chapters/palace.webp", quality=84, method=6)
im.save("/app/frontend/public/strip-review/chapters/palace.png")
print(json.dumps({"size": im.size, "kb": round(os.path.getsize("/app/frontend/public/chapters/palace.webp") / 1024)}))
