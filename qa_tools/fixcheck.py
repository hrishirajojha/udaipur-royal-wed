import asyncio, json
from playwright.async_api import async_playwright

BASE = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
OUT = "/app/qa_tools/out/fix"


async def main():
    import os
    os.makedirs(OUT, exist_ok=True)
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for key, (w, h) in {"desktop": (1470, 708), "mobile": (390, 844)}.items():
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=key == "mobile", has_touch=key == "mobile")
            page = await ctx.new_page()
            await page.goto(BASE, wait_until="load")
            await page.wait_for_function("window.__invite && document.querySelector('[data-testid=strip-tile-1]').complete")
            await page.wait_for_timeout(2200)
            await page.screenshot(path=f"{OUT}/{key}-gate.png")
            r = {"skip_rect": await page.evaluate("(() => { const b = document.querySelector('[data-testid=skip-intro-link]').getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; })()")}
            await page.evaluate("window.__invite.open()")
            await page.wait_for_timeout(500)
            pill = "(() => { const e = document.querySelector('[data-testid=greeting-pill]'); const b = e.getBoundingClientRect(); return {y: Math.round(b.y), op: getComputedStyle(e.parentElement).opacity, vis: getComputedStyle(e.parentElement).visibility}; })()"
            for sy in [0.1, 0.2, 0.3, 0.77]:
                await page.evaluate(f"window.__invite.scrollToY({sy * h})")
                await page.wait_for_timeout(250)
                r[f"pill@{sy}"] = await page.evaluate(pill)
            await page.evaluate("window.__invite.scrollToY(400)")
            await page.wait_for_timeout(250)
            r["pill@400px"] = await page.evaluate(pill)
            total = await page.evaluate("document.documentElement.scrollHeight - innerHeight")
            await page.evaluate(f"window.__invite.scrollToY({total * 0.15})")
            await page.wait_for_timeout(900)
            await page.screenshot(path=f"{OUT}/{key}-15.png")
            L = await page.evaluate("window.__invite.layout()")
            await page.evaluate(f"window.__invite.scrollToY({L['offset'] + 4230 * L['stripW'] / 1792 - h * 0.55})")
            await page.wait_for_timeout(1500)
            r["peacock"] = await page.evaluate("(() => { const b = document.querySelector('[data-testid=peacock]').getBoundingClientRect(); return [Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height)]; })()")
            await page.screenshot(path=f"{OUT}/{key}-peacock.png")
            await page.click("[data-testid=peacock]", force=True)
            await page.wait_for_timeout(1000)
            await page.screenshot(path=f"{OUT}/{key}-peacock-fan.png")
            res[key] = r
            await ctx.close()
        await b.close()
    print(json.dumps(res))


asyncio.run(main())
