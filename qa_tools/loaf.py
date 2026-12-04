import asyncio, collections, json, os, sys
from playwright.async_api import async_playwright
ROOT = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com")
RATE = float(sys.argv[1]) if len(sys.argv) > 1 else 4
LOAF = """window.__loaf = []; try { new PerformanceObserver(l => l.getEntries().forEach(e => { if (e.duration > 50) window.__loaf.push({ t: Math.round(e.startTime), d: Math.round(e.duration), y: Math.round(scrollY), s: (e.scripts || []).map(s => [s.invoker, s.sourceFunctionName, (s.sourceURL || '').split('/').pop().slice(0, 30), Math.round(s.duration)]) }) })).observe({ type: 'long-animation-frame', buffered: true }) } catch (e) {}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=3)
        await ctx.add_init_script("try { localStorage.setItem('vt-intro-seen', '1') } catch (e) {}"); await ctx.add_init_script(LOAF); pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
        await pg.goto(ROOT + "/?guest=Priya", wait_until="load"); await pg.wait_for_timeout(4000)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": RATE})
        H = await pg.evaluate("document.documentElement.scrollHeight - innerHeight")
        t0 = await pg.evaluate("performance.now()")
        prof = os.environ.get("PROF")
        if prof:
            await cdp.send("Profiler.enable"); await cdp.send("Profiler.setSamplingInterval", {"interval": 200}); await cdp.send("Profiler.start")
        await cdp.send("Input.synthesizeScrollGesture", {"x": 200, "y": 600, "yDistance": -H, "speed": 1100, "gestureSourceType": "mouse"})
        await pg.wait_for_timeout(600)
        lo = [x for x in await pg.evaluate("window.__loaf") if x["t"] > t0]
        print("recorder scripts", await pg.evaluate("performance.getEntriesByType('resource').map(e => e.name).filter(n => /recorder/.test(n))"))
        print(json.dumps(lo))
        if prof:
            pr = (await cdp.send("Profiler.stop"))["profile"]
            nodes = {n["id"]: n for n in pr["nodes"]}; parent = {}
            for n in pr["nodes"]:
                for c in n.get("children", []): parent[c] = n["id"]
            # samples inside long frames only
            T = pr["startTime"]; inc = collections.Counter()
            spans = [((x["t"] - t0) * 1000, (x["t"] - t0 + x["d"]) * 1000) for x in lo]
            base = None
            for sid, dt in zip(pr["samples"], pr["timeDeltas"]):
                T += dt
                if base is None: base = T
                rel = T - base
                if not any(a <= rel <= b2 for a, b2 in spans): continue
                seen = set(); x = sid
                while x in nodes:
                    cf = nodes[x]["callFrame"]; k = f'{cf["functionName"] or "(anon)"} {cf["url"].split("/")[-1][:28]}:{cf["lineNumber"]}'
                    if k not in seen: inc[k] += dt; seen.add(k)
                    x = parent.get(x, -1)
            print("IN LONG FRAMES", [(k, round(v / 1000)) for k, v in inc.most_common(40) if "react-dom" not in k][:30])
        await b.close()
asyncio.run(main())
