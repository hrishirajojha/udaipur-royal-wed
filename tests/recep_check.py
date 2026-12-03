# Reception palace PNG crop for hard-edge check at 1470x800
import asyncio
from playwright.async_api import async_playwright
BASE = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 1470, "height": 800})
        page = await ctx.new_page()
        await page.goto(BASE + "?guest=Priya#reception", wait_until="load"); await page.wait_for_timeout(7000)
        info = await page.evaluate("""() => Array.from(document.querySelectorAll('[data-testid=chapter-reception] img, [data-testid=chapter-reception] canvas, [data-testid=chapter-reception] svg')).map(e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return {tag: e.tagName, cls: e.className && (e.className.baseVal ?? e.className), src: e.getAttribute('src'), r: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], mask: cs.maskImage || cs.webkitMaskImage, op: cs.opacity, z: cs.zIndex}})""")
        for i in info: print(i)
        await page.screenshot(path="/app/test_reports/opening_v5/recep.png", clip={"x": 300, "y": 230, "width": 870, "height": 380})
        await b.close()
asyncio.run(main())
