import asyncio, json, os, sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
ROOT = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
TAG = sys.argv[1] if len(sys.argv) > 1 else "after"
OUT = "/app/frontend/public/qa/opening"
async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for key, (w, h), mob in [("desktop", (1470, 800), False), ("mobile", (390, 844), True)]:
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
            page = await ctx.new_page()
            await page.goto(ROOT + "?guest=Priya#reception", wait_until="load")
            await page.wait_for_timeout(5000)
            pins = await page.evaluate("window.__invite.mountChapters().then(() => window.__invite.chapterPins())")
            await page.evaluate(f"window.__invite.scrollToY({pins['reception']['start'] + h * 0.42})")
            await page.wait_for_timeout(3000)
            path = f"{OUT}/recep-{TAG}-{key}.png"
            await page.screenshot(path=path)
            box = await page.evaluate("(() => { const p = document.querySelector('.ch-reception .ch-palace').getBoundingClientRect(); return [p.left, p.top, p.right, p.bottom].map(Math.round); })()")
            a = np.asarray(Image.open(path).convert("RGB")).astype(float).mean(2)
            y0, y1 = max(0, box[1]), min(h, box[3])
            band = a[y0:y1]
            col = band.mean(0)
            diff = np.abs(col[6:] - col[:-6])
            # column-difference scan, ignoring the centre 8% (spire)
            cx = w // 2
            mask = np.ones_like(diff, bool); mask[max(0, cx - int(w * 0.04) - 3): cx + int(w * 0.04) - 3] = False
            r = {"palace_box": box, "col_diff_max": round(float(diff[mask].max()), 1), "col_diff_at": int(np.argmax(np.where(mask, diff, 0)) + 3)}
            for name, x in (("left", box[0]), ("right", box[2])):
                if 4 <= x < w - 4:
                    r[f"edge_{name}_col"] = round(float(abs(band[:, x + 3].mean() - band[:, x - 3].mean())), 1)
                    r[f"edge_{name}_px_p99"] = round(float(np.percentile(np.abs(band[:, x + 3] - band[:, x - 3]), 99)), 1)
            out[key] = r
            await ctx.close()
        await b.close()
    print(json.dumps(out))
asyncio.run(main())
