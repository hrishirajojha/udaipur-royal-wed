import asyncio, json, os
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
ROOT = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        out = {}
        for key, (w, h), mob in [("desktop", (1470, 800), False), ("mobile", (390, 844), True)]:
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
            page = await ctx.new_page()
            await page.goto(ROOT + "?guest=Priya#reception", wait_until="load")
            await page.wait_for_timeout(4000)
            r = {"landed": await page.evaluate("window.__invite.chapter()"), "y": await page.evaluate("scrollY"), "start": (await page.evaluate("window.__invite.mountChapters().then(() => window.__invite.chapterPins())"))["reception"]["start"]}
            pins = await page.evaluate("window.__invite.mountChapters().then(() => window.__invite.chapterPins())")
            await page.evaluate(f"window.__invite.scrollToY({pins['reception']['start'] + h * 0.42})")
            await page.wait_for_timeout(2500)
            path = f"/tmp/recep-{key}.png"
            await page.add_style_tag(content=".ch-reception canvas.bd-fx, .ch-rise, .bd-boats, .bd-twinkles { visibility: hidden !important }")
            await page.wait_for_timeout(300)
            await page.screenshot(path=path)
            box = await page.evaluate("(() => { const d = document.querySelector('.ch-reception .ch-dress').getBoundingClientRect(); const p = document.querySelector('.ch-reception .ch-palace').getBoundingClientRect(); return [d.bottom, p.top, p.left, p.right, p.bottom]; })()")
            a = np.asarray(Image.open(path).convert("RGB")).astype(int)
            worst = 0
            for y in range(int(box[0]) + 10, min(h - 2, int(box[4])), 6):
                row = a[y].sum(1)
                d = np.abs(row[4:] - row[:-4])
                worst = max(worst, int(np.percentile(d, 99.9)))
            r["palace_box"] = [round(v) for v in box]
            r["max_step_4px_p999"] = worst
            # vertical profile: column means of the band between dress line and roofline
            band = a[int(box[0]) + 10: int(box[1]) + 40].sum(2).mean(0)
            r["band_step_max"] = int(np.abs(band[4:] - band[:-4]).max())
            out[key] = r
            await ctx.close()
        await b.close()
    print(json.dumps(out))
asyncio.run(main())
