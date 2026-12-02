"""Procedural placeholder strip: same size and tile layout as the real painted strip."""
import io, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, T, N = 1792, 1344, 5
H = T * N
OUT = "/app/frontend/public/strip-placeholder"
TEAL = (15, 94, 90)
random.seed(7)
os.makedirs(OUT, exist_ok=True)


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def grad(stops, y):
    for (y0, c0), (y1, c1) in zip(stops, stops[1:]):
        if y <= y1:
            return lerp(c0, c1, (y - y0) / max(1, y1 - y0))
    return stops[-1][1]


img = Image.new("RGB", (W, H))
px = np.zeros((H, W, 3), np.uint8)
sky = [(0, (20, 24, 66)), (int(0.45 * T), (52, 40, 96)), (int(0.8 * T), (176, 92, 120)), (int(1.15 * T), (226, 140, 118)), (int(1.7 * T), (240, 176, 120))]
for y in range(int(3.0 * T)):
    px[y, :] = grad(sky, y)
img = Image.fromarray(px)

clouds = Image.new("RGBA", (W, int(1.8 * T)), (0, 0, 0, 0))
cd = ImageDraw.Draw(clouds)
for _ in range(26):
    cx, cy = random.randint(-200, W + 200), random.randint(int(0.15 * T), int(1.25 * T))
    w, h = random.randint(380, 900), random.randint(26, 60)
    col = grad([(0, (120, 70, 120)), (T, (246, 168, 150))], cy) + (random.randint(70, 130),)
    cd.ellipse((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2), fill=col)
img.paste(clouds.filter(ImageFilter.GaussianBlur(18)), (0, 0), clouds.filter(ImageFilter.GaussianBlur(18)))

d = ImageDraw.Draw(img)
IVORY, SAND, GOLD, GOLD_D, AMBER, ROSE, MARI, RED = (240, 226, 200), (214, 182, 140), (222, 178, 82), (168, 120, 48), (255, 196, 110), (196, 70, 104), (240, 160, 50), (128, 24, 40)
cx = W // 2


def dome(x, base, r, h):
    d.ellipse((x - r, base - h, x + r, base + h * 0.25), fill=GOLD)
    d.polygon([(x - r * 0.18, base - h * 0.92), (x, base - h - r * 0.9), (x + r * 0.18, base - h * 0.92)], fill=GOLD)
    d.line((x, base - h - r * 0.9, x, base - h - r * 1.5), fill=GOLD_D, width=max(3, int(r * 0.05)))
    d.ellipse((x - r * 0.08, base - h - r * 1.25, x + r * 0.08, base - h - r * 1.1), fill=GOLD)
    d.arc((x - r, base - h, x + r, base + h * 0.25), 200, 340, fill=(255, 226, 150), width=max(2, int(r * 0.05)))


def pavilion(x, top, w, h):
    d.rectangle((x - w // 2, top, x + w // 2, top + h), fill=IVORY)
    n = 3
    for i in range(n):
        ax = x - w // 2 + (i + 0.5) * w / n
        aw = w / n * 0.62
        d.rectangle((ax - aw / 2, top + h * 0.35, ax + aw / 2, top + h * 0.95), fill=AMBER)
        d.ellipse((ax - aw / 2, top + h * 0.2, ax + aw / 2, top + h * 0.5), fill=AMBER)
    d.rectangle((x - w // 2 - 14, top - 10, x + w // 2 + 14, top + 8), fill=SAND)


# Crown: central dome and cupolas, tips start at 0.75T
base_c = int(1.18 * T)
for sx, r, h, pt in [(-0.27, 120, 120, 0.06), (0.27, 120, 120, 0.06), (-0.14, 150, 150, 0.0), (0.14, 150, 150, 0.0)]:
    x = int(cx + sx * W)
    dome(x, base_c + int(pt * T) + 40, r, h)
    pavilion(x, base_c + int(pt * T) + 60, int(r * 1.9), 260)
dome(cx, base_c - 40, 260, 300)
pavilion(cx, base_c - 20, 560, 330)

# Parapet and facade
top_f = int(1.55 * T)
d.rectangle((int(0.08 * W), top_f, int(0.92 * W), int(3.0 * T)), fill=IVORY)
d.rectangle((int(0.06 * W), top_f - 30, int(0.94 * W), top_f + 10), fill=SAND)
for k in range(28):
    x = int(0.07 * W + k * 0.86 * W / 27)
    d.rectangle((x - 10, top_f - 70, x + 10, top_f - 30), fill=SAND)
rows = 7
for r_ in range(rows):
    y0 = top_f + 80 + r_ * int(0.19 * T)
    d.rectangle((int(0.08 * W), y0 - 26, int(0.92 * W), y0 - 12), fill=SAND)
    for i in range(14):
        x = int(0.12 * W + i * 0.76 * W / 13)
        d.rectangle((x - 30, y0 + 40, x + 30, y0 + 150), fill=AMBER)
        d.ellipse((x - 30, y0 + 10, x + 30, y0 + 70), fill=AMBER)
    for i in range(13):
        x0 = int(0.12 * W + i * 0.76 * W / 13)
        x1 = int(0.12 * W + (i + 1) * 0.76 * W / 13)
        d.arc((x0, y0 - 40, x1, y0 + 30), 20, 160, fill=MARI, width=12)
        d.arc((x0, y0 - 30, x1, y0 + 36), 30, 150, fill=ROSE, width=6)
# Gateway at bottom centre of tile 3
gw, gt = 300, int(2.45 * T)
d.rectangle((cx - gw - 40, gt - 80, cx + gw + 40, int(3.0 * T)), fill=SAND)
d.ellipse((cx - gw, gt - 160, cx + gw, gt + 260), fill=RED)
d.rectangle((cx - gw, gt + 50, cx + gw, int(3.0 * T)), fill=RED)
d.rectangle((cx - 30, gt - 120, cx + 30, int(3.0 * T)), fill=(255, 210, 140))

# Courtyard floor (perspective marble), arcades, fountain
floor = [(int(3.0 * T), (196, 160, 132)), (int(4.0 * T), (226, 204, 182))]
fl = np.array(img)
for y in range(int(3.0 * T), int(4.8 * T)):
    fl[y, :] = grad(floor, y)
img = Image.fromarray(fl)
d = ImageDraw.Draw(img)
for i in range(-14, 15):
    d.line((cx + i * 40, int(3.0 * T), cx + i * 240, int(4.3 * T)), fill=(205, 176, 150), width=3)
for side in (-1, 1):
    for j in range(5):
        y = int(3.05 * T + j * 0.18 * T)
        x = cx + side * int(0.36 * W + j * 0.04 * W)
        d.rectangle((x - 70, y, x + 70, y + 230), fill=IVORY)
        d.rectangle((x - 46, y + 70, x + 46, y + 230), fill=AMBER)
        d.ellipse((x - 46, y + 30, x + 46, y + 110), fill=AMBER)
fy = int(3.55 * T)
for w_, h_, y_ in [(520, 90, fy + 120), (330, 60, fy - 20), (190, 40, fy - 140)]:
    d.ellipse((cx - w_, y_ - h_, cx + w_, y_ + h_), fill=IVORY)
    d.ellipse((cx - w_ + 26, y_ - h_ + 14, cx + w_ - 26, y_ + h_ - 18), fill=(122, 176, 180))
d.rectangle((cx - 24, fy - 200, cx + 24, fy + 120), fill=IVORY)
for _ in range(70):
    a, rr = random.random() * 6.28, random.random()
    x, y = cx + int(np.cos(a) * 460 * rr), fy + 120 + int(np.sin(a) * 70 * rr)
    d.ellipse((x - 6, y - 4, x + 6, y + 4), fill=ROSE)

# Carpet runway widening toward the viewer, then flat teal
c0, c1 = int(3.75 * T), int(4.75 * T)
for y in range(c0, int(5.0 * T)):
    t = min(1, (y - c0) / (c1 - c0))
    half = int(160 + t * 0.62 * W)
    border = max(6, int(6 + t * 16))
    if y < c1:
        d.line((cx - half - border, y, cx + half + border, y), fill=GOLD)
    d.line((cx - half, y, cx + half, y), fill=TEAL)
arr = np.array(img).astype(np.float32)
# Edges fall into shadow, then feather everything into exact teal for the bottom 25% of tile 5
for y in range(int(4.3 * T), H):
    t = (y - 4.3 * T) / (0.45 * T)
    t = max(0.0, min(1.0, t))
    t = t * t * (3 - 2 * t)
    arr[y] = arr[y] * (1 - t) + np.array(TEAL, np.float32) * t
img = Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8))
img = img.filter(ImageFilter.GaussianBlur(1.2))
a = np.array(img)
a[int(4.75 * T):] = TEAL
img = Image.fromarray(a)
assert (np.array(img)[int(4.75 * T):] == TEAL).all()

limits = [300_000] + [450_000] * 4
for n in range(N):
    tile = img.crop((0, n * T, W, (n + 1) * T))
    for q in range(84, 30, -6):
        b = io.BytesIO()
        if n == N - 1:
            tile.save(b, "WEBP", lossless=True, quality=100, method=6)
        else:
            tile.save(b, "WEBP", quality=q, method=6)
        if b.tell() < limits[n]:
            break
    open(f"{OUT}/strip-{n + 1:02d}.webp", "wb").write(b.getvalue())
    print(n + 1, b.tell(), q)
img.resize((W // 8, H // 8)).save("/app/strip_gen/out/placeholder_small.jpg", quality=80)
