import asyncio, io, json, os, sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
U = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com") + "/?guest=Priya"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/sec"
SLUGS = ["haldi", "mehendi", "sangeet", "wedding", "reception"]
def lum(c):
    c = np.asarray(c, float) / 255; c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
def hexrgb(h):
    h = h.strip().lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)])
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        os.makedirs(OUT, exist_ok=True)
        for H in (844, 900):
            ctx = await b.new_context(viewport={"width": 390, "height": H}, is_mobile=True, has_touch=True, device_scale_factor=1); pg = await ctx.new_page()
            await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(3000)
            if H == 844:
                await pg.screenshot(path=f"{OUT}/opening.jpg", type="jpeg", quality=78)
                L = await pg.evaluate("window.__invite.layout()")
                print("layout", {k: round(v) for k, v in L.items() if isinstance(v, (int, float))})
                for name, y in (("palace-dome", L["offset"] - 60), ("palace-facade", L["offset"] + 520), ("palace-fountain", L["offset"] + 1050), ("palace-carpet", L["carpet"] - H + 60)):
                    await pg.evaluate(f"window.scrollTo(0,{int(y)})"); await pg.wait_for_timeout(900)
                    await pg.screenshot(path=f"{OUT}/{name}.jpg", type="jpeg", quality=78)
            bg = await pg.evaluate("Object.fromEntries([...document.querySelectorAll('.chapter')].map(c => [c.id.replace('chapter-', ''), getComputedStyle(c).getPropertyValue('--ch-bg')]))")
            res = {}
            for i, s in enumerate(SLUGS):
                top = await pg.evaluate(f"Math.round(document.getElementById('chapter-{s}').getBoundingClientRect().top + scrollY)")
                await pg.evaluate(f"window.scrollTo(0,{top})"); await pg.wait_for_timeout(1300)
                png = await pg.screenshot()
                if H == 844: Image.open(io.BytesIO(png)).convert("RGB").save(f"{OUT}/chapter-ch-{s}.jpg", quality=78)
                a = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)[-80:]
                own = hexrgb(bg[s]); nxt = hexrgb(bg[SLUGS[i + 1]]) if i + 1 < len(SLUGS) else hexrgb("#141C4A")
                flat = []
                for r in range(80):
                    row = a[r]; sd = row.std(0).mean(); m = row.mean(0)
                    if sd < 6 and np.abs(m - own).max() > 40 and np.abs(m - nxt).max() > 40: flat.append((r, m.round().astype(int).tolist()))
                res[s] = len(flat) if not flat else [len(flat), flat[:2]]
            print(H, "foreign flat rows in bottom 80px:", json.dumps(res))
            if H == 844:
                ftop = await pg.evaluate("Math.round(document.querySelector('[data-testid=finale]').getBoundingClientRect().top + scrollY)")
                await pg.evaluate(f"window.scrollTo(0,{ftop})"); await pg.wait_for_timeout(1200)
                await pg.screenshot(path=f"{OUT}/finale.jpg", type="jpeg", quality=78)
                await pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); await pg.wait_for_timeout(1200)
                r = await pg.evaluate("(() => { const e = document.querySelector('[data-testid=closing-line]'); const b = e.getBoundingClientRect(); return [b.left, b.top, b.width, b.height, getComputedStyle(e).color] })()")
                png = await pg.screenshot(); im = Image.open(io.BytesIO(png)).convert("RGB"); im.save(f"{OUT}/finale-closing.jpg", quality=78)
                x0, y0, w, h, col = r; box = np.asarray(im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h)))).reshape(-1, 3).astype(int)
                tc = np.array([232, 185, 90])  # darkest stop of the gold text gradient
                bgp = box[(np.abs(box - tc).max(1) > 70) & (np.abs(box - [255, 241, 193]).max(1) > 70)]
                Lt = lum(tc); Lb = lum(bgp); cr = (np.maximum(Lt, Lb) + 0.05) / (np.minimum(Lt, Lb) + 0.05)
                print("closing contrast vs its background pixels: median", round(float(np.median(cr)), 2), "5th pct", round(float(np.percentile(cr, 5)), 2), "min", round(float(cr.min()), 2))
                await pg.evaluate("document.querySelector('[data-testid=finale]').scrollIntoView()"); await pg.wait_for_timeout(600)
                await pg.fill("[data-testid=wish-input]", "Many happy years"); await pg.click("[data-testid=release-lantern-button]")
                await pg.wait_for_selector("[data-testid=share-download-button]:not([disabled])", timeout=15000); await pg.wait_for_timeout(800)
                print("after share card: canvases", await pg.evaluate("document.querySelectorAll('canvas').length"), "card img", await pg.evaluate("(() => { const i = document.querySelector('[data-testid=share-card-image]'); return i && [i.naturalWidth, i.naturalHeight, i.complete] })()"))
                await pg.evaluate("document.querySelector('[data-testid=share-card]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(600)
                await pg.screenshot(path=f"{OUT}/finale-share-card.jpg", type="jpeg", quality=78)
            await ctx.close()
        await b.close()
asyncio.run(main())
