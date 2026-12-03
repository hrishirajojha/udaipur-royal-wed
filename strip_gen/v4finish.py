import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from chapter_finish import key_magenta, clean
D = "/app/strip_gen/out/v4"
P = "/app/frontend/public/chapters"

def finish(raw, cut):
    rgb = np.asarray(Image.open(raw).convert("RGB")).astype(float)
    al = np.asarray(Image.open(cut).getchannel("A")).astype(float) / 255
    al = np.minimum(al, key_magenta(rgb))
    rgb = clean(rgb, al)
    al = np.where(al < 0.05, 0, al)
    return np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8)

def save(im, path, w):
    im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)
    im.save(path, "WEBP", quality=88, method=6, exact=True)
    return im.size

# New car: 1600 master (car = centre 65%), web asset = tight crop with 3% padding
car = Image.fromarray(finish(f"{D}/car-c.png", f"{D}/car-c-cut.png"))
bb = car.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
c = car.crop(bb); cw = int(1600 * 0.65); ch = round(cw * c.height / c.width)
m = Image.new("RGBA", (1600, 1600)); m.alpha_composite(c.resize((cw, ch), Image.LANCZOS), ((1600 - cw) // 2, (1600 - ch) // 2)); m.save(f"{D}/car-v4-master.png")
px, pb = round(c.width * 0.03), round(c.height * 0.02)
web = Image.new("RGBA", (c.width + 2 * px, c.height + px + pb)); web.alpha_composite(c, (px, px)); web.save(f"{D}/car-v4-web.png")
print("car", save(web, f"{P}/car.webp", 1200), save(web, f"{P}/m/car.webp", 828))

# Petal heap: the lower mound only; a soft dome-shaped mask removes the upper mound.
h = finish(f"{D}/mound-a.png", f"{D}/mound-a-cut.png")
H, W = h.shape[:2]
x = np.arange(W)[None, :]; y = np.arange(H)[:, None]
curve = 566 + ((x - 1597) / 700.0) ** 2 * 60
fade = np.clip((y - curve) / 14.0, 0, 1)
h[..., 3] = (h[..., 3] * fade).astype(np.uint8)
hi = Image.fromarray(h); hb = hi.getbbox(); hi = hi.crop(hb); hi.save(f"{D}/heap-web.png")
print("heap", hb, save(hi, f"{P}/wedding/petal-heap.webp", 900), save(hi, f"{P}/m/wedding/petal-heap.webp", 520))

# Aisle runner: top 18% fades out behind the car; bottom stays solid.
a = finish(f"{D}/aisle-a.png", f"{D}/aisle-cut.png")
a[-60:, :, 3] = np.maximum(a[-60:, :, 3], (a[-60:, :, :3].sum(-1) > 0) * 255).astype(np.uint8)
ai = Image.fromarray(a)
print("aisle", save(ai, f"{P}/wedding/aisle.webp", 1600), save(ai, f"{P}/m/wedding/aisle.webp", 900))
