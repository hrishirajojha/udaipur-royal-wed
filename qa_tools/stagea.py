import asyncio, json, os, sys
from playwright.async_api import async_playwright

BASE = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
EXE = "/usr/local/bin/browser-use-chromium"
OUT = "/app/qa_tools/out/v3"
VIEWS = {"desktop": (1470, 708), "mobile": (390, 844)}


async def run(b, key):
    w, h = VIEWS[key]
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=key == "mobile", has_touch=key == "mobile")
    page = await ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    await page.goto(BASE + "?guest=Priya", wait_until="load")
    await page.wait_for_function("window.__invite")
    await page.evaluate("window.__invite.open()")
    await page.wait_for_timeout(400)
    L = await page.evaluate("window.__invite.layout()")
    k = L["stripW"] / 1792
    res = {"peak": []}
    # forecourt: fountain pool around 60% of viewport
    y = L["offset"] + 4891 * k - h * 0.6
    await page.evaluate(f"window.__invite.scrollToY({y})")
    await page.wait_for_timeout(2500)
    await page.screenshot(path=f"{OUT}/{key}-forecourt.png")
    pc = await page.evaluate("(() => { const b = document.querySelector('[data-testid=peacock]').getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; })()")
    res["peacock_rect"] = pc
    if key == "desktop":
        await page.mouse.move(100, 100)
        await page.mouse.move(300, 200, steps=2)
    await page.click("[data-testid=peacock]", force=True)
    await page.wait_for_timeout(900)
    await page.screenshot(path=f"{OUT}/{key}-peacock-fan.png")
    res["fanned"] = await page.evaluate("document.querySelector('[data-testid=peacock]').classList.contains('is-fanned')")
    # sweep the journey and record particle peak
    total = await page.evaluate("document.documentElement.scrollHeight - innerHeight")
    for i in range(0, 41):
        await page.evaluate(f"window.__invite.scrollToY({total * i / 40})")
        await page.wait_for_timeout(120)
    res["particles"] = await page.evaluate("window.__invite.particles()")
    res["errors"] = errs
    await ctx.close()
    return res


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EXE)
        res = {k: await run(b, k) for k in VIEWS}
        await b.close()
    print(json.dumps(res, indent=1))


asyncio.run(main())
