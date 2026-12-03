import asyncio, json, collections, sys
from playwright.async_api import async_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3010/?guest=Priya"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        page = await ctx.new_page()
        pass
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
        parent = {}
        for n in prof["nodes"]:
            for c in n.get("children", []): parent[c] = n["id"]
        def stack(sid):
            out = []
            while sid in nodes:
                cf = nodes[sid]["callFrame"]; out.append((cf["functionName"] or "(anon)") + "@" + cf["url"].split("/")[-1][:18] + ":" + str(cf["lineNumber"]) + ":" + str(cf["columnNumber"]))
                sid = parent.get(sid)
            return out
        runs = []; cur = []; t = prof["startTime"]
        for sid, d in zip(prof["samples"], prof["timeDeltas"]):
            t += d
            name = nodes[sid]["callFrame"]["functionName"]
            if name in ("(idle)", "(program)", "(garbage collector)") and name == "(idle)":
                if cur and sum(x[1] for x in cur) > 50000: runs.append(cur)
                cur = []
            else: cur.append((sid, d, t))
        for r in runs:
            dur = sum(x[1] for x in r) / 1000
            c = collections.Counter()
            roots = collections.Counter()
            for sid, d, _ in r:
                st = stack(sid); c[st[0]] += d
                mj = [f for f in st if "main." in f or "fireworks" in f or "boot-sky" in f or "array" in f or "posthog" in f]
                roots[(mj[-1] if mj else st[-2] if len(st) > 1 else st[0])] += d
            print("RUN", round((r[0][2] - prof["startTime"]) / 1000), "ms dur", round(dur), "self", [(k, round(v/1000)) for k, v in c.most_common(5)], "roots", [(k, round(v/1000)) for k, v in roots.most_common(3)])
        for sid, d in zip(prof["samples"], prof["timeDeltas"]):
            cf = nodes[sid]["callFrame"]; dt[(cf["functionName"] or "(anon)") + "@" + cf["url"].split("/")[-1][:22] + ":" + str(cf["lineNumber"])] += d
        print("longtasks>50", await page.evaluate("window.__lt.filter(x => x[1] > 50)"))
        print([(k, round(v / 1000)) for k, v in dt.most_common(22) if not k.startswith("(idle")])
        print(await page.evaluate("({ react: !!window.__invite, boot: window.__invite && window.__invite.sky() })"))
        await b.close()
asyncio.run(main())
