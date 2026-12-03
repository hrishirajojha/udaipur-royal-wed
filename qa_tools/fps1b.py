import asyncio, json, os
from playwright.async_api import async_playwright
BASE = os.environ.get("QA_BASE", "http://localhost:3010/")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        out = {}
        for key, vp, mob, thr in [("mobile-4xCPU", (390, 844), True, 4), ("desktop", (1470, 800), False, 1)]:
            ctx = await b.new_context(viewport={"width": vp[0], "height": vp[1]}, is_mobile=mob, has_touch=mob)
            page = await ctx.new_page()
            cdp = await ctx.new_cdp_session(page)
            await page.goto(BASE + "?guest=Priya", wait_until="load")
            await page.wait_for_timeout(2500)
            await page.evaluate("window.__invite.skip()")
            await page.wait_for_timeout(2500)
            pins = await page.evaluate("window.__invite.mountChapters().then(() => window.__invite.chapterPins())")
            await cdp.send("Emulation.setCPUThrottlingRate", {"rate": thr})
            res = {}
            for s, pin in pins.items():
                await page.evaluate(f"window.__invite.scrollToY({pin['start'] - vp[1]})")
                await page.wait_for_timeout(600)
                r = await page.evaluate(f"""new Promise((res) => {{ const t = []; let y = {pin['start'] - vp[1]}; const end = {pin['end']};
                    const f = (now) => {{ t.push(now); y += 14; window.scrollTo(0, y); if (y < end) requestAnimationFrame(f); else {{ const d = t.slice(1).map((v, i) => v - t[i]); res({{ fps: Math.round(1000 * d.length / (t[t.length - 1] - t[0])), worst: Math.round(Math.max(...d)) }}); }} }};
                    requestAnimationFrame(f); }})""")
                res[s] = r
            out[key] = res
            await ctx.close()
        await b.close()
    print(json.dumps(out))
asyncio.run(main())
