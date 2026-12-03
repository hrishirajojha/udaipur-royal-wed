import asyncio, json
import numpy as np
from PIL import Image
import io
from playwright.async_api import async_playwright
ROOT = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/"
async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h in ((1920, 1080), (1470, 800), (1024, 768), (768, 1024), (390, 844)):
            page = await (await b.new_context(viewport={"width": w, "height": h})).new_page()
            await page.goto(ROOT, wait_until="load")
            await page.wait_for_timeout(1500)
            # jump the 40s alternate drift to both extremes and check the plate still covers the viewport
            res = []
            for t in (0, 20, 40, 60):
                r = await page.evaluate(f"""(() => {{ const d = document.querySelector('.sky-drift'); const a = d.getAnimations()[0]; a.pause(); a.currentTime = {t} * 1000;
                  const im = document.querySelector('.sky-plate').getBoundingClientRect(); return [Math.round(im.left), Math.round(im.right), Math.round(im.top), Math.round(im.bottom)]; }})()""")
                res.append(r)
            ok = all(r[0] <= 0 and r[1] >= w and r[2] <= 0 and r[3] >= h for r in res)
            out[f"{w}x{h}"] = {"plate_rects_at_0_20_40_60s": res, "edges_never_visible": ok}
            await page.close()
        await b.close()
    print(json.dumps(out))
asyncio.run(main())
