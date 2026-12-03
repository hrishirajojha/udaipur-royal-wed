import sys
import numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA")
a = np.asarray(im.getchannel("A")).astype(int)
H, W = a.shape
bb = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
print("raw bbox", bb, "size", (W, H))
# master: car width = 65% of a 1600 square, centred
car = im.crop(bb)
cw = int(1600 * 0.65); ch = round(cw * car.height / car.width)
car = car.resize((cw, ch), Image.LANCZOS)
m = Image.new("RGBA", (1600, 1600), (0, 0, 0, 0)); m.alpha_composite(car, ((1600 - cw) // 2, (1600 - ch) // 2)); m.save(out)
A = np.asarray(m.getchannel("A")).astype(int)
print("bottom15% max alpha", A[int(1600 * 0.85):].max(), "left10%", A[:, :160].max(), "right10%", A[:, -160:].max())
# tyre bottoms: lowest opaque pixel per column
op = A > 128
low = np.array([np.where(op[:, x])[0].max() if op[:, x].any() else -1 for x in range(1600)])
ybot = low.max(); carh = ch
cols = np.where(low > ybot - 0.10 * carh)[0]
segs = []; s = cols[0]; p = cols[0]
for c in cols[1:]:
    if c - p > 3: segs.append((s, p)); s = c
    p = c
segs.append((s, p))
for s, e in segs:
    if e - s < 15: continue
    seg = low[s:e + 1]; best = run = 1
    for i in range(1, len(seg)):
        run = run + 1 if abs(seg[i] - seg[i - 1]) == 0 else 1
        best = max(best, run)
    flat = max((seg == seg.max()).sum(), 0)
    print(f"tyre cols {s}-{e} lowest y {seg.max()} longest flat run {best}px (pixels at exact lowest row: {flat})")
