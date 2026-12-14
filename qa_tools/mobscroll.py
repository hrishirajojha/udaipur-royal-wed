import asyncio, json, os, sys
from playwright.async_api import async_playwright
URL = os.environ.get("U", "http://localhost:3010/")
OUT = os.environ.get("OUT", "/app/frontend/public/qa/mobile-audit")
W, H = int(sys.argv[1]), int(sys.argv[2])

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=3, is_mobile=True, has_touch=True)
        await ctx.add_init_script("try{localStorage.setItem('vt-intro-seen','1')}catch(e){}")
        pg = await ctx.new_page(); errs = []
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e)))
        cdp = await ctx.new_cdp_session(pg); await cdp.send("Network.enable"); await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
        sizes = {}
        cdp.on("Network.loadingFinished", lambda e: sizes.__setitem__(e["requestId"], e["encodedDataLength"]))
        urls = {}
        cdp.on("Network.responseReceived", lambda e: urls.__setitem__(e["requestId"], (e["response"]["url"], e["type"])))
        await pg.goto(URL, wait_until="load"); await pg.wait_for_timeout(2500)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        await pg.evaluate("""() => { window.__fr = []; window.__lt = []; let last = performance.now(); window.__go = true;
          const f = now => { window.__fr.push(now - last); last = now; if (window.__go) requestAnimationFrame(f) }; requestAnimationFrame(f);
          new PerformanceObserver(l => l.getEntries().forEach(e => window.__lt.push([Math.round(scrollY), Math.round(e.duration)]))).observe({ type: 'longtask' }) }""")
        total = await pg.evaluate("document.documentElement.scrollHeight - innerHeight")
        y = 0
        await pg.mouse.move(W // 2, int(H * .6))
        it = 0
        while y < total - 5 and it < 600:
            it += 1
            await pg.mouse.wheel(0, 40); await pg.wait_for_timeout(60)
            if it % 10 == 0: y = await pg.evaluate("scrollY"); total = await pg.evaluate("document.documentElement.scrollHeight - innerHeight")
        await pg.evaluate("window.__go = false")
        fr, lt = await pg.evaluate("[window.__fr.slice(1), window.__lt]")
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
        await pg.wait_for_timeout(1500)
        res = [(u, t, sizes.get(k, 0)) for k, (u, t) in urls.items()]
        imgs = sorted([r for r in res if r[1] == "Image"], key=lambda r: -r[2])
        by_type = {}
        for u, t, s in res: by_type[t] = by_type.get(t, 0) + s
        n = len(fr)
        out = {"viewport": f"{W}x{H}", "cpu": 4, "scrolled_px": y, "frames": n, "fps": round(n / (sum(fr) / 1000), 1), "pct_over_16_7": round(sum(1 for d in fr if d > 17.5) / n * 100, 1),
               "pct_over_33": round(sum(1 for d in fr if d > 34) / n * 100, 1), "worst_ms": round(max(fr), 1), "long_tasks_at_scrollY_ms": lt,
               "bytes_total_kb": round(sum(r[2] for r in res) / 1024), "bytes_by_type_kb": {k: round(v / 1024) for k, v in sorted(by_type.items(), key=lambda kv: -kv[1])},
               "requests": len(res), "largest_images": [(u.split("3010")[-1], round(s / 1024)) for u, _, s in imgs[:12]], "errors": errs}
        json.dump(out, open(f"{OUT}/scroll-trace-{W}x{H}.json", "w"), indent=1); print(json.dumps(out)[:2500])
        await b.close()
asyncio.run(main())
