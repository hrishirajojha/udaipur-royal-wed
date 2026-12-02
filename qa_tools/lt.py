import asyncio, json, os
from playwright.async_api import async_playwright
BASE = os.environ.get("QA_BASE", "http://localhost:3010/")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
        page = await ctx.new_page()
        cdp = await ctx.new_cdp_session(page)
        await cdp.send("Network.enable"); await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
        await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 170, "downloadThroughput": 9e6/8, "uploadThroughput": 1.5e6/8})
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        await page.goto(BASE + "?guest=Priya", wait_until="load")
        await page.wait_for_timeout(1500)
        r = await page.evaluate("""(() => ({nav: performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd,
          fcp: (performance.getEntriesByName('first-contentful-paint')[0]||{}).startTime,
          res: performance.getEntriesByType('resource').map(e => [e.name.split('/').slice(-1)[0].slice(0,40), Math.round(e.startTime), Math.round(e.responseEnd), e.initiatorType])}))()""")
        print(json.dumps(r, indent=0))
        await b.close()
asyncio.run(main())
