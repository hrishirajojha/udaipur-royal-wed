import asyncio, sys
from playwright.async_api import async_playwright
URL = sys.argv[1]
INIT = "window.__cls = 0; window.__sh = []; new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) { window.__cls += e.value; window.__sh.push([Math.round(e.startTime), +e.value.toFixed(4)]) } }).observe({ type: 'layout-shift', buffered: true });" \
       "window.__raf = 0; const _r = window.requestAnimationFrame; window.requestAnimationFrame = f => { window.__raf++; return _r(f) };"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for i in range(3):
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
            await ctx.add_init_script(INIT); pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
            await cdp.send("Network.enable"); await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
            await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 562.5, "downloadThroughput": 500 * 1024 / 8 * 0.9, "uploadThroughput": 500 * 1024 / 8 * 0.9})
            await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 6})
            await pg.goto(URL + "?guest=Priya", wait_until="commit"); await pg.wait_for_timeout(8000)
            r = await pg.evaluate("({ cls: +window.__cls.toFixed(4), shifts: window.__sh.slice(0, 5), canvases: document.querySelectorAll('canvas').length, butter: document.documentElement.classList.contains('is-butter'), h: document.documentElement.scrollHeight })")
            r0 = await pg.evaluate("window.__raf"); await pg.wait_for_timeout(2000); r1 = await pg.evaluate("window.__raf")
            print("run", i + 1, r, "rAF calls in 2s idle", r1 - r0)
            await ctx.close()
        await b.close()
asyncio.run(main())
