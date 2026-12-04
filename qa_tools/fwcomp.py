import json, subprocess, sys
from collections import deque
import numpy as np
from PIL import Image

FF = open("/tmp/fw/ff").read().strip()
cfg = json.load(open(sys.argv[1]))
W, H, FPS = cfg["w"], cfg["h"], cfg["fps"]
N = int(round(cfg["dur"] * FPS))
src = subprocess.Popen([FF, "-loglevel", "error", "-i", cfg["src"], "-vf", cfg.get("pre", "") + f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
out = subprocess.Popen([FF, "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "8", "-preset", "medium", "-pix_fmt", "yuv444p", cfg["out"]], stdin=subprocess.PIPE)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def smooth(d, r0, r1):
    t = np.clip((d - r0) / (r1 - r0), 0, 1)
    return t * t * (3 - 2 * t)

# keep = 1 except inside the natural pair zones (circle plus the launch column below it)
keep = np.ones((H, W), np.float32)
for zx, zy, zr in cfg["pair_zones"]:
    cx, cy, r = zx * W, zy * H, zr * W
    d = np.hypot(xx - cx, np.maximum(cy - yy, 0))
    keep *= smooth(d, r, r * 1.35)
cx, cy = cfg["centre"][0] * W, cfg["centre"][1] * H
window = 1 - smooth(np.hypot(xx - cx, yy - cy), cfg["window"][0] * W, cfg["window"][1] * W)
MF = cfg.get("mask_from", 0)
def keep_at(t):
    r = min(1, max(0, (t - MF) / 0.25))
    return (1 - (1 - keep) * r)[..., None]
win3 = window[..., None]
shift = int(round(cfg.get("shift_up", 0) * H))

def place(frame, px, py, s, flip, rot=0):
    # affine map output pixel -> source pixel: rotate, scale, optional mirror, centred on the main burst
    f, co, si = (-1 if flip else 1), np.cos(np.radians(rot)), np.sin(np.radians(rot))
    a, b, d, e = f * co / s, f * si / s, -si / s, co / s
    c, g = cx - a * px * W - b * py * H, cy - d * px * W - e * py * H
    return np.asarray(Image.fromarray(frame).transform((W, H), Image.AFFINE, (a, b, c, d, e, g), resample=Image.BICUBIC), np.float32) / 255

buf = deque(maxlen=64)
fade_n = int(cfg["fade"] * FPS)
for i in range(N):
    raw = src.stdout.read(W * H * 3)
    if len(raw) < W * H * 3:
        raw = buf[-1].tobytes()
    fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
    buf.append(fr)
    a = fr.astype(np.float32) / 255 * keep_at(i / FPS)
    if shift:
        a = np.concatenate([a[shift:], np.zeros((shift, W, 3), np.float32)])
    acc = 1 - a
    for px, py, s, delay, flip, *rot in cfg["copies"]:
        k = i - int(round(delay * FPS))
        if k < 0 or len(buf) <= (i - k):
            continue
        sf = buf[-1 - (i - k)]
        masked = (sf.astype(np.float32) * win3 * keep_at(k / FPS)).astype(np.uint8)
        acc *= 1 - place(masked, px, py, s, flip, *rot) * cfg.get("copy_gain", 1)
    o = 1 - acc
    if i >= N - fade_n:
        o *= (N - i) / (fade_n + 1)
    out.stdin.write((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
out.stdin.close(); out.wait(); src.kill()
print("wrote", cfg["out"], N, "frames")
