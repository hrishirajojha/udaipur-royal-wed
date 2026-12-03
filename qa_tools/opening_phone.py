import asyncio, os, sys
from playwright.async_api import async_playwright
U = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com") + "/?guest=Priya"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/op2"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        os.makedirs(OUT, exist_ok=True)
        for h in (844, 667):
            ctx = await b.new_context(viewport={"width": 390, "height": h}, is_mobile=True, has_touch=True, device_scale_factor=2); pg = await ctx.new_page()
            await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(3000)
            print(h, await pg.evaluate("""(() => { const r = s => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); const c = getComputedStyle(e); return [Math.round(b.top), Math.round(b.bottom), c.opacity, c.visibility, c.display, e.className.toString().slice(0, 30)] };
              return { y: scrollY, cue: r('.cue'), greet: r('[data-testid=guest-greeting]') || r('.cue-greeting'), gate: r('.gate'), player: r('[data-testid=now-playing]'), pill: r('[data-testid=player-pill]') } })()"""))
            await pg.screenshot(path=f"{OUT}/opening-390x{h}.jpg", type="jpeg", quality=72)
            await ctx.close()
        await b.close()
asyncio.run(main())
