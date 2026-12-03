import asyncio, json, sys
from playwright.async_api import async_playwright
U = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3010/?guest=Priya"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 412, "height": 823}, is_mobile=True, has_touch=True, device_scale_factor=1.75)
        pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        await cdp.send("Network.enable")
        await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 150, "downloadThroughput": 1.6 * 1024 * 1024 / 8, "uploadThroughput": 750 * 1024 / 8})
        await pg.add_init_script("""window.__lcp=[]; window.__lt=[]; new PerformanceObserver(l => l.getEntries().forEach(e => window.__lcp.push([Math.round(e.startTime), Math.round(e.renderTime||0), Math.round(e.loadTime||0), e.size, (e.url||'').slice(-24), e.element ? e.element.className.slice(0,30) : '']))).observe({type:'largest-contentful-paint', buffered:true});
          new PerformanceObserver(l => l.getEntries().forEach(e => window.__lt.push([Math.round(e.startTime), Math.round(e.duration), (e.attribution||[]).map(a=>a.containerSrc||a.name).join('|').slice(-40)]))).observe({type:'longtask', buffered:true});""")
        await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(9000)
        print("LCP", await pg.evaluate("window.__lcp"))
        print("FCP", await pg.evaluate("performance.getEntriesByName('first-contentful-paint').map(e=>Math.round(e.startTime))"))
        print("LT", await pg.evaluate("window.__lt"))
        print("RES", await pg.evaluate("performance.getEntriesByType('resource').filter(r=>/\\.(js|css|webp)/.test(r.name)).slice(0,12).map(r=>[r.name.split('/').pop().slice(0,28), Math.round(r.startTime), Math.round(r.responseEnd)])"))
        print("boot", await pg.evaluate("window.__bootSky && [window.__bootSky.fwMounted, window.__bootSky.firstRocket]"))
        await b.close()
asyncio.run(main())
