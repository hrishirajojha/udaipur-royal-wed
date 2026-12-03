import sys, json
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
H = a.shape[0]
c = a[:, 880:912].mean(1)
out = {"H": H}
for y in range(200, 3000):
    if c[y][0] - c[y][2] > 40:
        out["finial_top"] = y; break
for y in range(int(0.6 * H), H):
    if c[y][1] - c[y][0] > 25 and c[y][2] - c[y][0] > 25:
        out["carpet_start"] = y; break
g = a.mean(axis=2)
def axis(y0, y1):
    band = g[y0:y1]; best = None
    for cc in range(846, 947):
        w = min(cc, 1792 - cc) - 1
        e = np.abs(band[:, cc - w:cc][:, ::-1] - band[:, cc + 1:cc + 1 + w]).mean()
        if best is None or e < best[0]: best = (e, cc)
    return best[1] + 0.5 - 896
out["axis"] = {n: axis(int(f0 * H), int(f1 * H)) for n, (f0, f1) in {"crown": (0.16, 0.37), "facade": (0.40, 0.60), "fountain": (0.62, 0.78), "carpet": (0.80, 0.95)}.items()}
print(json.dumps(out))
