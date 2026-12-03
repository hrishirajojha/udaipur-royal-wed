import io, os
from PIL import Image, ImageChops, ImageStat

OUT = "/app/strip_gen/out"
REV = "/app/frontend/public/strip-review"
os.makedirs(f"{REV}/img", exist_ok=True)
W, H, CTX = 1792, 1344, 448


def webp(im, path, limit):
    for q in range(86, 40, -4):
        b = io.BytesIO()
        im.save(b, "WEBP", quality=q, method=6)
        if b.tell() < limit:
            break
    open(path, "wb").write(b.getvalue())
    return b.tell(), q


t1 = Image.open(f"{OUT}/tile-01.png").convert("RGB")
t2 = Image.open(f"{OUT}/tile-02.png").convert("RGB")
op = Image.open(f"{OUT}/op-02opb.png").convert("RGB")
ctx_diff = ImageStat.Stat(ImageChops.difference(op.crop((0, 0, W, CTX)), t1.crop((0, H - CTX, W, H))).convert("L")).mean[0]
row_a = ImageStat.Stat(t1.crop((0, H - 4, W, H))).mean
row_b = ImageStat.Stat(t2.crop((0, 0, W, 4))).mean
print("tile2 outpaint context mean diff", round(ctx_diff, 2))
print("seam1 rows rgb", [round(x, 1) for x in row_a], [round(x, 1) for x in row_b])

sizes = {}
sizes["strip-01"] = webp(t1, f"{REV}/img/strip-01.webp", 300_000)
sizes["strip-02"] = webp(t2, f"{REV}/img/strip-02.webp", 450_000)
s = Image.new("RGB", (W, 2 * H))
s.paste(t1, (0, 0))
s.paste(t2, (0, H))
webp(s.resize((896, 1344), Image.LANCZOS), f"{REV}/img/stitched-01-02.webp", 400_000)
webp(s.crop((448, H - 300, 448 + 896, H + 300)), f"{REV}/img/seam-1-2-100pct.webp", 300_000)


def pair(prev, raw, start):
    c = Image.new("RGB", (W, 2 * H))
    c.paste(prev, (0, 0))
    c.paste(Image.open(raw).convert("RGB").crop((0, start, W, start + H)), (0, H))
    return c.resize((896, 1344), Image.LANCZOS)


rej = [
    ("rej-01a", Image.open(f"{OUT}/raw-01a.png").convert("RGB").resize((896, 672)), "Tile 1 attempt A (text-to-image, spec prompt): palace fills bottom ~45% and full width, not 'tips only'."),
    ("rej-01b", Image.open(f"{OUT}/raw-01b.png").convert("RGB").resize((896, 672)), "Tile 1 attempt B (spec prompt, new seed): same issue, architecture spans full width."),
    ("rej-01c", Image.open(f"{OUT}/raw-01c.png").convert("RGB").resize((896, 672)), "Tile 1 attempt C (spec prompt, new seed): same issue."),
    ("rej-01d", Image.open(f"{OUT}/raw-01d.png").convert("RGB").resize((896, 672)), "Tile 1 attempt D (added composition line, seed 4207): wide wing at full width, darker/greyer sky."),
    ("rej-02a", pair(t1, f"{OUT}/raw-02a.png", CTX), "Tile 2 attempt 1 (flux-2-pro/edit on grey-filled canvas): repeated the whole dome crown with a band of sky mid-facade. Rejected."),
    ("rej-02b-steer", pair(t1, f"{OUT}/raw-02opb.png", CTX), "Tile 2 attempt 2, steered variant (outpaint then flux-2-pro/edit with CROWN prompt): added a floating extra golden dome in the facade. Rejected; the un-steered outpaint of the same attempt was accepted."),
    ("rej-03a", pair(t2, f"{OUT}/op-03opa.png", CTX), "Tile 3 attempt 1 (outpaint, no prompt possible): only blank floor, with a hard pink tonal band at the seam."),
    ("rej-03a-steer", pair(t2, f"{OUT}/raw-03opa.png", CTX), "Tile 3 attempt 1, steered (outpaint then edit with COURTYARD prompt): courtyard appears behind a hard horizontal cut at the seam."),
    ("rej-03b", pair(t2, f"{OUT}/raw-03smb.png", CTX), "Tile 3 attempt 2 (edit on blurred-continuation canvas with COURTYARD prompt): fountain courtyard is good in itself, but it is a hard cut from the terrace floor. FAILED, so I stopped here."),
]
for slug, im, _ in rej:
    webp(im, f"{REV}/img/{slug}.webp", 350_000)

kb = {k: round(v[0] / 1024) for k, v in sizes.items()}
cards = "".join(f'<figure><img src="img/{s}.webp" alt="{s}" loading="lazy"><figcaption><b>{s}</b> {c}</figcaption></figure>' for s, _, c in rej)
html = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Strip review (internal)</title><style>
body{{background:#111;color:#ddd;font:15px/1.5 system-ui,sans-serif;margin:0;padding:32px;max-width:1100px}}
h1,h2{{color:#e8c77a;font-weight:500}} img{{max-width:100%;display:block;border:1px solid #333}}
figure{{margin:0 0 28px}} figcaption{{padding:6px 0;color:#bbb}} .status{{background:#3a1d1d;border-left:4px solid #d55;padding:12px 16px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:20px}}
</style></head><body>
<h1>Vihaan &amp; Tara: painted strip review (Step 1A)</h1>
<p class="status"><b>Status: STOPPED at tile 3.</b> Tiles 1 and 2 pass QC. Tile 3 failed 2 attempts (hard seam / no continuous courtyard), so tiles 3 to 5, the full 5-tile strip and the teal correction were not produced, as the brief requires. Nothing is wired into the invite.</p>
<h2>Accepted tiles</h2>
<figure><img src="img/strip-01.webp" alt="tile 1"><figcaption><b>strip-01</b> 1792x1344, {kb['strip-01']} KB. fal-ai/flux-2-pro text-to-image, seed 777.</figcaption></figure>
<figure><img src="img/strip-02.webp" alt="tile 2"><figcaption><b>strip-02</b> 1792x1344, {kb['strip-02']} KB. fal-ai/flux-2-pro/outpaint expand_bottom 1344 from the bottom 448px of tile 1 (context preserved).</figcaption></figure>
<h2>Stitched so far (tiles 1 and 2, zero gap, 50% scale)</h2>
<figure><img src="img/stitched-01-02.webp" alt="stitched"></figure>
<h2>Seam 1/2 at 100% (centre 896px, 300px each side)</h2>
<figure><img src="img/seam-1-2-100pct.webp" alt="seam 1-2"></figure>
<h2>Rejected attempts</h2><div class="grid">{cards}</div>
</body></html>"""
open(f"{REV}/index.html", "w").write(html)
print(sizes)
