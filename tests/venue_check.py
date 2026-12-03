# Inspect .ch-venue client rects on phone widths (venue name must not break)
import asyncio, json
from playwright.async_api import async_playwright
BASE = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w in (360, 390):
            ctx = await b.new_context(viewport={"width": w, "height": 800}, is_mobile=True, has_touch=True)
            page = await ctx.new_page()
            await page.goto(BASE + "#sangeet", wait_until="load"); await page.wait_for_timeout(4500)
            r = await page.evaluate("""() => Array.from(document.querySelectorAll('.ch-venue')).map(e => ({t: e.textContent, rects: Array.from(e.getClientRects()).map(r => [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]), parent: e.parentElement.textContent}))""")
            print(w, json.dumps(r))
            await page.screenshot(path=f"/app/test_reports/opening_v5/venue-{w}.jpg", quality=50, type="jpeg")
            await ctx.close()
        await b.close()
asyncio.run(main())
