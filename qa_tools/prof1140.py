import asyncio, collections, sys, os
from playwright.async_api import async_playwright
U = sys.argv[1] if len(sys.argv) > 1 else "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2); pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
        await pg.add_init_script("window.__lt=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>__lt.push([Math.round(e.startTime),Math.round(e.duration),Math.round(scrollY)]))).observe({type:'longtask',buffered:true});")
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(4000)
        import os
        if os.environ.get("START"):
            await pg.route("**/*recorder*", lambda r: r.abort())
            await pg.evaluate(f"window.scrollTo(0,{os.environ['START']})"); await pg.wait_for_timeout(3000)
        await cdp.send("Profiler.enable"); await cdp.send("Profiler.setSamplingInterval", {"interval": 200}); await cdp.send("Profiler.start")
        t0 = await pg.evaluate("performance.now()")
        for i in range(int(os.environ.get("N", 10)) if "os" in dir() else 10):
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 200, "y": 600}]})
            for k in range(1, 9):
                await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": 200, "y": 600 - 300 * k / 8}]}); await asyncio.sleep(0.03)
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); await pg.wait_for_timeout(200)
        prof = (await cdp.send("Profiler.stop"))["profile"]
        lt = [x for x in await pg.evaluate("__lt") if x[0] > t0 and x[1] > 50]
        print("LT", lt)
        nodes = {n["id"]: n for n in prof["nodes"]}; parent = {}
        for n in prof["nodes"]:
            for c in n.get("children", []): parent[c] = n["id"]
        self_t = collections.Counter(); incl = collections.Counter()
        dts = prof["timeDeltas"]; T = prof["startTime"]
        for sid, dt in zip(prof["samples"], dts):
            T += dt
            n = nodes[sid]; cf = n["callFrame"]; key = lambda cf: f'{cf["functionName"] or "(anon)"} {cf["url"].split("/")[-1][:30]}:{cf["lineNumber"]}'
            self_t[key(cf)] += dt; seen = set(); x = sid
            while x in nodes:
                k = key(nodes[x]["callFrame"])
                if k not in seen and nodes[x]["callFrame"]["url"]: incl[k] += dt; seen.add(k)
                x = parent.get(x, -1)
        print("SELF", [(k, round(v / 1000)) for k, v in self_t.most_common(14)])
        print("INCL", [(k, round(v / 1000)) for k, v in incl.most_common(22)])
        await b.close()
asyncio.run(main())
