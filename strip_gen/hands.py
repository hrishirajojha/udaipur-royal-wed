import json, re, sys
import numpy as np
import vtracer
from PIL import Image, ImageDraw, ImageFilter

SRC = "/app/strip_gen/out/worlds/hands-a.png"
TMP = "/app/strip_gen/out/worlds"
OUT = "/app/frontend/public/chapters/palm.json"
W = 1400


def points(d):
    toks = re.findall(r"[MmCcLlSsQqZzHhVv]|-?(?:\d+\.?\d*|\.\d+)", d)
    pts, cur, start, cmd, i = [], [0.0, 0.0], [0.0, 0.0], None, 0
    size = {"m": 2, "l": 2, "c": 6, "s": 4, "q": 4, "h": 1, "v": 1}
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                cur = start[:]
            continue
        n = size[cmd.lower()]
        vals = [float(v) for v in toks[i:i + n]]
        i += n
        rel = cmd.islower()
        if cmd.lower() == "h":
            cur = [cur[0] + vals[0] if rel else vals[0], cur[1]]
        elif cmd.lower() == "v":
            cur = [cur[0], cur[1] + vals[0] if rel else vals[0]]
        else:
            for j in range(0, n, 2):
                pts.append([cur[0] + vals[j], cur[1] + vals[j + 1]] if rel else [vals[j], vals[j + 1]])
            cur = pts[-1][:]
        if cmd in "Mm":
            start = cur[:]
            cmd = "l" if rel else "L"
        pts.append(cur[:])
    return pts


def trace(mask, name):
    Image.fromarray(np.where(mask, 0, 255).astype(np.uint8)).convert("RGB").save(f"{TMP}/{name}.png")
    cfg = vtracer.Config.bw()
    cfg.filter_speckle, cfg.path_precision, cfg.mode = 6, 1, "spline"
    cfg.convert_file(f"{TMP}/{name}.png", f"{TMP}/{name}.svg")
    svg = open(f"{TMP}/{name}.svg").read()
    out = []
    for d in re.findall(r'<path d="([^"]+)"', svg):
        pts = points(d)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        out.append({"d": d.strip(), "box": [round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))]})
    return out


def main():
    im = Image.open(SRC).convert("L")
    H = round(W * im.height / im.width)
    im = im.resize((W, H), Image.LANCZOS).crop((0, 0, W // 2, H))
    W2 = im.width
    ink = np.asarray(im) < 140
    # Close the forearms at the bottom edge, then flood the background from the top.
    closed = Image.fromarray(np.where(ink, 0, 255).astype(np.uint8))
    ImageDraw.Draw(closed).rectangle((0, H - 3, W2, H), fill=0)
    closed = closed.filter(ImageFilter.MinFilter(3))
    ImageDraw.floodfill(closed, (2, 2), 128)
    ImageDraw.floodfill(closed, (W2 - 3, 2), 128)
    ImageDraw.floodfill(closed, (W2 - 3, H // 2), 128)
    bg = np.asarray(closed) == 128
    hand = ~bg
    hand_img = Image.fromarray(np.where(hand, 255, 0).astype(np.uint8)).filter(ImageFilter.MinFilter(15))
    inner = np.asarray(hand_img) > 0
    pattern = ink & inner
    outline = ink & ~inner
    sil = trace(hand, "sil")
    out_lines = trace(outline, "outline")
    pat = trace(pattern, "pattern")
    json.dump({"w": W2, "h": H, "sil": sil, "outline": out_lines, "pattern": pat}, open(f"{TMP}/hands-raw.json", "w"))
    print(W, H, len(sil), len(out_lines), len(pat), sum(len(p["d"]) for p in pat))




GROUPS = ["caps", "paisleys", "floral", "feathers", "vines"]


def classify(sl, area):
    y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
    sol = area / ((x1 - x0) * (y1 - y0))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if sol >= 0.5 and area >= 2500:
        return "caps"
    if y0 >= 1080:
        return "vines"
    if 740 <= cy <= 1090 and (280 <= cx <= 460 or 960 <= cx <= 1140):
        return "feathers"
    if area >= 8000 or (cy > 560 and 380 <= cx <= 1020):
        return "floral"
    return "paisleys"


def split(d):
    return [("M" + p).strip() for p in d.split("M") if p.strip()]


def plen(d):
    pts = points(d)
    return sum(((pts[i][0] - pts[i - 1][0]) ** 2 + (pts[i][1] - pts[i - 1][1]) ** 2) ** 0.5 for i in range(1, len(pts)))


def build():
    import scipy.ndimage as nd
    raw = json.load(open(f"{TMP}/hands-raw.json"))
    m = np.asarray(Image.open(f"{TMP}/pattern.png").convert("L")) < 128
    lab, n = nd.label(m, structure=np.ones((3, 3)))
    objs = nd.find_objects(lab)
    areas = nd.sum(m, lab, range(1, n + 1))
    groups = []
    for g in GROUPS:
        ids = [i + 1 for i in range(n) if areas[i] >= 12 and classify(objs[i], areas[i]) == g]
        paths = trace(np.isin(lab, ids), f"g-{g}")
        subs = []
        for ci, p in enumerate(paths):
            for sd in split(p["d"]):
                pts = points(sd)
                xs, ys = [q[0] for q in pts], [q[1] for q in pts]
                subs.append({"d": sd, "c": ci, "len": max(1.0, plen(sd)), "x": (min(xs) + max(xs)) / 2, "y": (min(ys) + max(ys)) / 2})
        if g == "caps":
            subs.sort(key=lambda s: (s["x"] > 700, s["x"] if s["x"] < 700 else -s["x"], s["y"]))
        elif g == "floral":
            subs.sort(key=lambda s: abs(s["x"] - 700) * 0.6 + abs(s["y"] - 700))
        elif g == "feathers":
            subs.sort(key=lambda s: (s["x"] - 369 if s["x"] < 700 else s["x"] - 1050) ** 2 + (s["y"] - 911) ** 2)
        else:
            subs.sort(key=lambda s: s["y"])
        total = sum(s["len"] ** 0.7 for s in subs)
        acc, out = 0.0, []
        for s in subs:
            w = s["len"] ** 0.7 / total
            st = acc * 0.82
            out.append([s["d"], round(st, 4), round(min(1.0, st + max(w * 2.5, 0.14)), 4), s["c"]])
            acc += w
        comps = []
        for ci, p in enumerate(paths):
            ends = [o[2] for o in out if o[3] == ci]
            comps.append([p["d"], round(max(ends) if ends else 1.0, 4)])
        groups.append({"name": g, "strokes": [o[:3] for o in out], "fills": comps})
        print(g, len(paths), len(out))
    data = {"w": raw["w"], "h": raw["h"], "sil": [p["d"] for p in raw["sil"]], "outline": [p["d"] for p in raw["outline"]], "groups": groups}
    import os
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(data, open(OUT, "w"), separators=(",", ":"))
    print(OUT, os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    main() if "raw" in sys.argv else build()
