import asyncio, os, sys
from playwright.async_api import async_playwright
U = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com") + "/?guest=Priya"
OUT = sys.argv[1]
FR = [0, 0.04, 0.08, 0.12, 0.16, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 1470, "height": 800}, reduced_motion="reduce"); pg = await ctx.new_page()
        await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(3000)
        await pg.evaluate("window.__invite && window.__invite.mountChapters && window.__invite.mountChapters()"); await pg.wait_for_timeout(1500)
        H = await pg.evaluate("document.documentElement.scrollHeight - innerHeight")
        os.makedirs(OUT, exist_ok=True)
        print("height", H + 800)
        for f in FR:
            await pg.evaluate(f"window.scrollTo(0, {int(H * f)})"); await pg.wait_for_timeout(1800)
            await pg.screenshot(path=f"{OUT}/d-{int(f*100):03d}.png")
        await b.close()
asyncio.run(main())
