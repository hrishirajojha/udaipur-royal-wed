import asyncio, sys
from playwright.async_api import async_playwright

BASE = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
OUT = "/app/qa_tools/out/anch"
# art y to centre on screen
POINTS = {"crown": 2000, "facade": 3300, "fountain": 4750, "carpet": 5600}


async def main():
    import os
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for key, (w, h) in {"desktop": (1470, 708), "mobile": (390, 844)}.items():
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=key == "mobile", has_touch=key == "mobile")
            page = await ctx.new_page()
            await page.goto(BASE, wait_until="load")
            await page.wait_for_function("window.__invite && document.querySelector('[data-testid=strip-tile-1]').complete")
            await page.wait_for_timeout(1200)
            await page.screenshot(path=f"{OUT}/{key}-gate.png")
            await page.evaluate("window.__invite.open()")
            await page.wait_for_timeout(400)
            L = await page.evaluate("window.__invite.layout()")
            k = L["stripW"] / 1792
            for name, ay in POINTS.items():
                await page.evaluate(f"window.__invite.scrollToY({L['offset'] + ay * k - h / 2})")
                await page.evaluate("Promise.race([Promise.all([...document.images].filter(i => i.src).map(i => i.decode().catch(() => 0))), new Promise(r => setTimeout(r, 4000))])")
                await page.wait_for_timeout(1600)
                await page.screenshot(path=f"{OUT}/{key}-{name}.png")
            print(key, L, await page.evaluate("window.__invite.pacing()"))
            await ctx.close()
        await b.close()


asyncio.run(main())
