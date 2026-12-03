import io, json, os, sys
import numpy as np
from PIL import Image

TAG = sys.argv[1] if len(sys.argv) > 1 else "a"
R = "/app/frontend/public/strip-review"
OUTT = f"{R}/nb" if TAG == "a" else f"{R}/nb-{TAG}"
RAW = f"/app/strip_gen/out/nb/raw-{TAG}.png"
TEAL = np.array([15, 94, 90], np.float32)
W, T = 1792, 1344
os.makedirs(OUTT, exist_ok=True)

raw = Image.open(RAW).convert("RGB")
a = np.asarray(raw.resize((1792, round(raw.size[1] * 1792 / raw.size[0])), Image.LANCZOS)).astype(np.float32)
H = a.shape[0]
carpet_c = a[int(0.9 * H):int(0.97 * H), 600:1200].reshape(-1, 3).mean(0)

# 1) shift carpet-coloured pixels toward exact teal (keeps the weave), ramping in below the fountain
y0, ramp = int(0.74 * H), 400
rows = np.clip((np.arange(H) - y0) / ramp, 0, 1)[:, None]
dist = np.linalg.norm(a - carpet_c, axis=2)
carpetness = np.exp(-(dist ** 2) / (2 * 28.0 ** 2))
a += (TEAL - carpet_c)[None, None, :] * (rows * carpetness)[..., None]

# 2) feather everything into flat teal, then exact flat teal for the last 360 rows
flat0 = H - 360
f0 = flat0 - 520
t = np.clip((np.arange(H) - f0) / (flat0 - f0), 0, 1)
t = (t * t * (3 - 2 * t))[:, None, None]
a = a * (1 - t) + TEAL * t
a = np.clip(a + 0.5, 0, 255).astype(np.uint8)
a[flat0:] = TEAL.astype(np.uint8)
img = Image.fromarray(a)
img.save(f"/app/strip_gen/out/nb/final-{TAG}.png")

heights, sizes = [], {}
n = (H + T - 1) // T
for i in range(n):
    tile = img.crop((0, i * T, W, min(H, (i + 1) * T)))
    heights.append(tile.size[1])
    name = f"strip-{i + 1:02d}.webp"
    b = io.BytesIO()
    if i == n - 1:
        tile.save(b, "WEBP", lossless=True, quality=100, method=6)
    else:
        limit = 300_000 if i == 0 else 450_000
        for q in range(94, 30, -4):
            b = io.BytesIO()
            tile.save(b, "WEBP", quality=q, method=6)
            if b.tell() < limit:
                break
    open(f"{OUTT}/{name}", "wb").write(b.getvalue())
    sizes[name] = round(b.tell() / 1024)

last = np.asarray(Image.open(f"{OUTT}/strip-{n:02d}.webp").convert("RGB"))
flat_rows = last[last.shape[0] - 360:]
uniq = np.unique(flat_rows.reshape(-1, 3), axis=0)
img.resize((448, int(448 * H / W)), Image.LANCZOS).save(f"{OUTT}/full-preview.jpg", quality=86)
img.save(f"{OUTT}/full-1792.webp", "WEBP", quality=88, method=6)
raw.save(f"{OUTT}/raw-{raw.size[0]}x{raw.size[1]}.webp", "WEBP", quality=90, method=6)
phone = img.crop((W // 4, 0, W * 3 // 4, H)).resize((390, int(390 * H / (W / 2))), Image.LANCZOS)
phone.save(f"{OUTT}/phone-crop-390.jpg", quality=86)
print(json.dumps({"size": [W, H], "tiles": heights, "kb": sizes, "carpet_sampled": carpet_c.round(1).tolist(),
                  "flat_rows_unique": uniq.tolist(), "flat_from_row": flat0, "feather_rows": [f0, flat0]}))
