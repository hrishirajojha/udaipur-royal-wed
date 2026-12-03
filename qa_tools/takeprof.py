import asyncio, json, collections, sys
from playwright.async_api import async_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3010/?guest=Priya"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        page = await ctx.new_page()
        await page.route(lambda u: "posthog" in u, lambda r: r.abort())
        await page.add_init_script("window.__lt = []; new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ type: 'longtask', buffered: true });")
        cdp = await ctx.new_cdp_session(page)
        await cdp.send("Network.enable")
        await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 170, "downloadThroughput": 9 * 1024 * 1024 / 8, "uploadThroughput": 2 * 1024 * 1024 / 8})
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        await cdp.send("Profiler.enable"); await cdp.send("Profiler.setSamplingInterval", {"interval": 300}); await cdp.send("Profiler.start")
        await page.goto(URL, wait_until="commit")
        await page.wait_for_timeout(9000)
        prof = (await cdp.send("Profiler.stop"))["profile"]
        nodes = {n["id"]: n for n in prof["nodes"]}; dt = collections.Counter()
        for sid, d in zip(prof["samples"], prof["timeDeltas"]):
            cf = nodes[sid]["callFrame"]; dt[(cf["functionName"] or "(anon)") + "@" + cf["url"].split("/")[-1][:22] + ":" + str(cf["lineNumber"])] += d
        print("longtasks>50", await page.evaluate("window.__lt.filter(x => x[1] > 50)"))
        print([(k, round(v / 1000)) for k, v in dt.most_common(22) if not k.startswith("(idle")])
        print(await page.evaluate("({ react: !!window.__invite, boot: window.__invite && window.__invite.sky() })"))
        await b.close()
asyncio.run(main())
