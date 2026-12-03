import asyncio, json, os
from playwright.async_api import async_playwright
BASE = os.environ.get("QA_BASE", "http://localhost:3010/")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        out = {}
        for run in range(2):
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            page = await ctx.new_page()
            cdp = await ctx.new_cdp_session(page)
            await cdp.send("Network.enable")
            await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
            await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 150, "downloadThroughput": 1.6 * 1024 * 1024 / 8, "uploadThroughput": 750 * 1024 / 8})
            await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
            await page.add_init_script("""window.__lcp = 0; new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });""")
            await page.goto(BASE + "?guest=Priya", wait_until="commit")
            await page.wait_for_function("document.querySelector('[data-testid=opening-sky]') && document.querySelector('[data-testid=sky-plate]').complete", timeout=30000)
            r = await page.evaluate("""(() => { const p = performance.getEntriesByType('paint'); const n = performance.getEntriesByType('navigation')[0];
              const img = performance.getEntriesByType('resource').find(e => e.name.includes('/sky/sky-phone'));
              return { fcp: Math.round((p.find(e => e.name === 'first-contentful-paint') || {}).startTime || 0), lcp: Math.round(window.__lcp), plate: img ? Math.round(img.responseEnd) : null, reactStage: Math.round(performance.now()), domContentLoaded: Math.round(n.domContentLoadedEventEnd) }; })()""")
            await page.wait_for_timeout(2500)
            r["lcp_final"] = round(await page.evaluate("window.__lcp"))
            out[f"run{run}"] = r
            await ctx.close()
        await b.close()
    print(json.dumps(out))
asyncio.run(main())
