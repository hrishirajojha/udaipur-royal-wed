import asyncio, os
from playwright.async_api import async_playwright
U = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com") + "/?guest=Priya"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h, mob in ((390, 844, True), (1470, 800, False)):
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob, user_agent=None)
            pg = await ctx.new_page(); out = []
            pg.on("console", lambda m: out.append(f"{m.type}: {m.text[:200]}") if m.type in ("error", "warning") else None)
            pg.on("pageerror", lambda e: out.append("pageerror: " + str(e)[:300]))
            await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(3000)
            h0 = await pg.evaluate("document.documentElement.scrollHeight")
            for k in range(30):
                await pg.mouse.wheel(0, 700) if not mob else await pg.evaluate("window.scrollBy(0, 700)")
                await pg.wait_for_timeout(250)
            await pg.wait_for_timeout(1500)
            h1 = await pg.evaluate("document.documentElement.scrollHeight")
            st = await pg.evaluate("[document.querySelectorAll('.ch-track').length, (window.__invite.chapterPins||(()=>({})))(), document.querySelector('[data-testid=finale]') ? 1 : 0]")
            print(f"{w}x{h}", "heights", h0, h1, st, out[:8])
            await ctx.close()
        await b.close()
asyncio.run(main())
