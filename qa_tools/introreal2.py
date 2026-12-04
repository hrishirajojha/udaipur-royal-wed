import asyncio, json, os, sys
from playwright.async_api import async_playwright
URL = os.environ.get("U", "http://localhost:3010/")
OUT = "/app/frontend/public/qa/intro-real"
RATE = float(sys.argv[1]) if len(sys.argv) > 1 else 1

async def ret(p):
    b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
    res = {}
    for mode, opts in (("phone", dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)), ("desktop", dict(viewport={"width": 1440, "height": 900}, device_scale_factor=2))):
        ctx = await b.new_context(**opts); await ctx.add_init_script("try{localStorage.setItem('vt-intro-seen','1')}catch(e){}")
        pg = await ctx.new_page(); reqs = []; pg.on("request", lambda r: reqs.append(r.url))
        await pg.goto(URL, wait_until="load"); await pg.wait_for_timeout(5000)
        res[mode] = {"intro_requests": [u.split("/intro/")[1] for u in reqs if "/intro/" in u], "video_requests": [u for u in reqs if ".mp4" in u or ".webm" in u],
                     "intro_el": await pg.evaluate("!!document.getElementById('vt-intro') || !!document.querySelector('.vt-real')")}
        await ctx.close()
    await b.close(); return res

async def trace(p):
    b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    pg = await ctx.new_page(); errs = []
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e)))
    if os.environ.get('NOVID'): await pg.route('**/*.{webm,mp4}', lambda r: r.abort())
    await pg.goto(URL, wait_until="load")
    await pg.wait_for_timeout(3000) if os.environ.get('NOVID') else await pg.wait_for_function("() => { const v = document.querySelector('.vt-real'); return v && v.readyState >= 3 }", timeout=20000)
    cdp = await ctx.new_cdp_session(pg)
    if RATE > 1: await cdp.send("Emulation.setCPUThrottlingRate", {"rate": RATE})
    await pg.evaluate("""() => { window.__fr = []; window.__lt = []; window.__t0 = performance.now(); let last = performance.now();
      const f = now => { window.__fr.push(now - last); last = now; if (window.__fr.length < 400) requestAnimationFrame(f) }; requestAnimationFrame(f);
      try { new PerformanceObserver(l => l.getEntries().forEach(e => window.__lt.push([Math.round(e.startTime - window.__t0), Math.round(e.duration)]))).observe({ type: 'longtask' }) } catch (e) {} }""")
    await pg.touchscreen.tap(195, 422)
    await pg.wait_for_timeout(5000)
    fr, lt, log = await pg.evaluate("[window.__fr.slice(1), window.__lt, window.__vtIntroLog]")
    fr = fr[: int(4500 / 16.7)]
    n = len(fr); over = sum(1 for d in fr if d > 20); dur = sum(fr)
    res = {"cpu_throttle": RATE, "frames": n, "avg_fps": round(n / (dur / 1000), 1), "frames_over_20ms": over, "worst_ms": round(max(fr), 1), "p95_ms": round(sorted(fr)[int(n * .95)], 1), "long_tasks_ms": lt, "mode": log[0]["ev"] if log else None, "errors": errs}
    await b.close(); return res

async def main():
    async with async_playwright() as p:
        r = {"return_visit": await ret(p)} if RATE == 1 else {}
        r["frame_trace_phone"] = await trace(p)
        print(json.dumps(r))
        json.dump(r, open(f"{OUT}/trace-return-x{int(RATE)}.json", "w"), indent=1)
asyncio.run(main())
