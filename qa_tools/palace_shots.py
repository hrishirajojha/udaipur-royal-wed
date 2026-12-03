import asyncio, sys
from playwright.async_api import async_playwright
U = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
tag = sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h, mob in ((390, 844, True), (1470, 800, False)):
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob); pg = await ctx.new_page()
            await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(3000)
            carpet = await pg.evaluate("window.__invite.layout().carpet")
            for frac in (0.25, 0.40, 0.6, 0.75):
                await pg.evaluate(f"window.scrollTo(0, {int(carpet * frac)})"); await pg.wait_for_timeout(1800); print(frac, await pg.evaluate("[Math.round(scrollY), Math.round(performance.timeOrigin%100000), document.querySelector('.sky-stack') && getComputedStyle(document.querySelector('.sky-stack')).zIndex, document.elementFromPoint(200,400).className.slice(0,40)]"))
                await pg.screenshot(path=f"/tmp/pn/{tag}-{w}x{h}-{int(frac*100)}.jpg", quality=78, type="jpeg")
            print(tag, w, carpet, await pg.evaluate("JSON.stringify(window.__invite.loops())"), await pg.evaluate("document.querySelectorAll('.ln-layer,.ln-front,.ln-mid,.ln-back').length"))
            await ctx.close()
        await b.close()
asyncio.run(main())
