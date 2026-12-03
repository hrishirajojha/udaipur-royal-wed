import numpy as np
from PIL import Image, ImageDraw, ImageFilter
a = np.asarray(Image.open("out/chapters/car-a.cut.png").convert("RGBA")).astype(float)
r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
spill = np.clip(np.minimum(r, b) - g - 10, 0, None); k = np.clip(spill / 100, 0, 1)
a[..., 0] = r - spill * 0.75 * k; a[..., 2] = b - spill * 0.95 * k; a[..., 3] = np.where(al < 12, 0, al)
car = Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGBA"); car = car.crop(car.getbbox())
cw, ch = car.size; px, py = round(cw * 0.08), round(ch * 0.08)
W, H = cw + 2 * px, ch + 2 * py
out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
# soft painted contact shadow under the tyres: dark, blurred, a little wider than the car
sh = Image.new("L", (W, H), 0); d = ImageDraw.Draw(sh)
cy = py + ch - round(ch * 0.012); rx = round(cw * 0.54); ry = round(ch * 0.045)
d.ellipse((W / 2 - rx, cy - ry, W / 2 + rx, cy + ry), fill=150)
sh = sh.filter(ImageFilter.GaussianBlur(round(ch * 0.02)))
shadow = Image.new("RGBA", (W, H), (28, 6, 12, 0)); shadow.putalpha(sh)
out.alpha_composite(shadow); out.alpha_composite(car, (px, py))
out.save("out/chapters/car-v3.png")
desk = out.resize((1200, round(1200 * H / W)), Image.LANCZOS); desk.save("/app/frontend/public/chapters/car.webp", quality=84, method=6)
ph = out.resize((828, round(828 * H / W)), Image.LANCZOS); ph.save("/app/frontend/public/chapters/m/car.webp", quality=82, method=6)
# verify bands outside the shadow ellipse
A = np.asarray(desk)[..., 3].astype(int); h, w = A.shape
yy, xx = np.mgrid[0:h, 0:w]; s = 1200 / W
ell = ((xx - w / 2) / (rx * s * 1.25)) ** 2 + ((yy - cy * s) / (ry * s * 3.2)) ** 2 <= 1
bot = A[int(h * 0.95):]; botm = ell[int(h * 0.95):]
print("size", desk.size, ph.size, "bottom5% max alpha outside shadow", int(bot[~botm].max()), "| left5%", int(A[:, :int(w * 0.05)].max()), "right5%", int(A[:, int(w * 0.95):].max()), "top5%", int(A[:int(h * .05)].max()))
L = A[:, :int(w * 0.05)][~ell[:, :int(w * 0.05)]]; R = A[:, int(w * 0.95):][~ell[:, int(w * 0.95):]]
print("left5% outside shadow", int(L.max()), "right5% outside shadow", int(R.max()))
def checker(im, sz):
    im = im.resize(sz, Image.LANCZOS); c = Image.new("RGBA", sz, (255, 255, 255, 255)); dd = ImageDraw.Draw(c)
    for y in range(0, sz[1], 16):
        for x in range(0, sz[0], 16):
            if (x // 16 + y // 16) % 2: dd.rectangle((x, y, x + 15, y + 15), fill=(200, 200, 200, 255))
    c.alpha_composite(im); return c
old = Image.open("/app/strip_gen/out/car-old.webp") if __import__("os").path.exists("/app/strip_gen/out/car-old.webp") else None
