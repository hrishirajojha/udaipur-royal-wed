import asyncio, sys, os
from playwright.async_api import async_playwright
U = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
SLUG = sys.argv[1]; FR = [float(x) for x in sys.argv[2].split(",")]; W, H = int(sys.argv[3]), int(sys.argv[4]); OUT = sys.argv[5]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": W, "height": H}, is_mobile=W < 700, has_touch=W < 700, device_scale_factor=2); pg = await ctx.new_page()
        await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(2500)
        top = await pg.evaluate(f"Math.round(document.querySelector('.ch-track[data-track={SLUG}]').getBoundingClientRect().top + scrollY)") if SLUG != "abs" else 0
        prev = top - H
        for f in FR:
            y = int(top + f * H)
            for k in range(1, 5):
                await pg.evaluate(f"window.scrollTo(0,{int(prev + (y - prev) * k / 4)})"); await pg.wait_for_timeout(250)
            await pg.wait_for_timeout(1800); prev = y
            os.makedirs(OUT, exist_ok=True)
            await pg.screenshot(path=f"{OUT}/{SLUG}-{W}x{H}-{f}.jpg", type="jpeg", quality=70)
        await b.close()
asyncio.run(main())
