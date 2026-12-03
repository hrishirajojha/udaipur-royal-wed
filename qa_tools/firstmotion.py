import asyncio, json, os, statistics
from playwright.async_api import async_playwright
BASE = os.environ.get("QA_BASE", "http://localhost:3010/")
async def once(b, block_recorder):
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    page = await ctx.new_page()
    if block_recorder:
        await page.route(lambda u: "posthog" in u, lambda r: r.abort())
    cdp = await ctx.new_cdp_session(page)
    await cdp.send("Network.enable")
    await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
    await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 170, "downloadThroughput": 9 * 1024 * 1024 / 8, "uploadThroughput": 2 * 1024 * 1024 / 8})
    await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    await page.goto(BASE + "?guest=Priya", wait_until="commit")
    await page.wait_for_function("window.__bootSky && window.__bootSky.firstRocket > 0", timeout=20000, polling=50)
    await page.wait_for_function("document.querySelector('.opening-slot #boot-sky')", timeout=30000, polling=100)
    r = await page.evaluate("""(() => { const B = window.__bootSky; const p = performance.getEntriesByType('paint').find(e => e.name === 'first-contentful-paint');
      return { fcp: Math.round(p ? p.startTime : 0), firstLanternFrame: B.firstMove, fireworksMounted: B.fwMounted, firstRocket: B.firstRocket, reactAdopted: Math.round(performance.now()) }; })()""")
    await ctx.close()
    return r
async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for label, block in (("with_preview_recorder", False), ("recorder_blocked", True)):
            runs = [await once(b, block) for _ in range(3)]
            out[label] = {"runs": runs, "median": {k: statistics.median([r[k] for r in runs]) for k in runs[0]}}
        await b.close()
    print(json.dumps(out, indent=1))
asyncio.run(main())
