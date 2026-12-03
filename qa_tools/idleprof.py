import asyncio, json, collections, sys
from playwright.async_api import async_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3010/?guest=Priya"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 412, "height": 823}, is_mobile=True, has_touch=True, device_scale_factor=1.75)
        page = await ctx.new_page()
        await page.route(lambda u: "posthog" in u, lambda r: r.abort())
        cdp = await ctx.new_cdp_session(page)
        await page.goto(URL, wait_until="load"); await page.wait_for_timeout(6000)
        await cdp.send("Performance.enable")
        m0 = {m["name"]: m["value"] for m in (await cdp.send("Performance.getMetrics"))["metrics"]}
        await cdp.send("Profiler.enable"); await cdp.send("Profiler.setSamplingInterval", {"interval": 200}); await cdp.send("Profiler.start")
        await page.wait_for_timeout(3000)
        prof = (await cdp.send("Profiler.stop"))["profile"]
        m1 = {m["name"]: m["value"] for m in (await cdp.send("Performance.getMetrics"))["metrics"]}
        nodes = {n["id"]: n for n in prof["nodes"]}; dt = collections.Counter()
        for sid, d in zip(prof["samples"], prof["timeDeltas"]):
            cf = nodes[sid]["callFrame"]; dt[(cf["functionName"] or "(anon)") + "@" + cf["url"].split("/")[-1][:20] + ":" + str(cf["lineNumber"])] += d
        print(json.dumps({k: round(m1[k] - m0[k], 3) for k in ("LayoutCount", "RecalcStyleCount", "LayoutDuration", "RecalcStyleDuration", "ScriptDuration", "TaskDuration")}))
        print([(k, round(v / 1000)) for k, v in dt.most_common(16)])
        print(await page.evaluate("window.__invite.loops()"))
        await b.close()
asyncio.run(main())
