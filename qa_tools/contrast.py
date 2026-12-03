import json, sys
import numpy as np
from PIL import Image
# Usage: contrast.py results.json  -> WCAG contrast of the ink against the painted backdrop behind each text line
def lum(a):
    a = a / 255.0
    a = np.where(a <= 0.03928, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
res = json.load(open(sys.argv[1]))
out = {}
for key, r in res.items():
    for slug, c in r["chapters"].items():
        tag = f"{key}-{slug}"
        im = np.asarray(Image.open(f"/tmp/qa_pass1b_bg/{tag}.png").convert("RGB")).astype(np.float32)
        ink = lum(np.array(c["text"][-1]["ink"], np.float32)[None, None])[0, 0]
        rows = {}
        for t in c["text"][:-1]:
            x, y, w, h = t["box"]
            L = lum(im[max(0, y):y + h, max(0, x):x + w])
            cr = (np.maximum(L, ink) + 0.05) / (np.minimum(L, ink) + 0.05)
            rows[t["t"]] = {"mean": round(float(cr.mean()), 2), "p5": round(float(np.percentile(cr, 5)), 2)}
        out[tag] = rows
print(json.dumps(out))
