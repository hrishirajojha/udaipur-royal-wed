import asyncio, io, os, sys, json
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
ROOT = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya")
MOB = os.environ.get("MOB") == "1"
YS = [int(v) for v in sys.argv[1:]] or [0, 300, 600]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        w, h = (390, 844) if MOB else (1470, 800)
        ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=MOB, has_touch=MOB)
        pg = await ctx.new_page()
        await pg.goto(ROOT, wait_until="load"); await pg.wait_for_timeout(3500)
        for y in YS:
            await pg.evaluate(f"window.scrollTo(0,{y})"); await pg.wait_for_timeout(900)
            png = await pg.screenshot()
            a = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)
            rows = [tuple(a[r].mean(0).astype(int)) for r in range(0, 40, 4)]
            info = await pg.evaluate("""[...document.elementsFromPoint(200, 5)].slice(0, 6).map(e => e.tagName + '.' + String(e.className).slice(0, 30) + ' ' + Math.round(e.getBoundingClientRect().top))""")
            print(y, rows[:6], info)
            open(f"out_v7/rest-{'m' if MOB else 'd'}-{y}.png", "wb").write(png)
        await b.close()
asyncio.run(main())
