import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

URL = os.environ.get("U", "http://localhost:3010/")
OUT = "/app/frontend/public/qa/envelope"
CH = "/usr/local/bin/browser-use-chromium"
PH = dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
DT = dict(viewport={"width": 1470, "height": 835}, device_scale_factor=2)

async def returning(p):
    b = await p.chromium.launch(executable_path=CH); res = {}
    for mode, o in (("phone", PH), ("desktop", DT)):
        ctx = await b.new_context(**o); await ctx.add_init_script("try{localStorage.setItem('vt-intro-seen','1')}catch(e){}")
        pg = await ctx.new_page(); reqs = []; pg.on("request", lambda r: "/intro/" in r.url and reqs.append(r.url.split("/intro/")[1]))
        await pg.goto(URL, wait_until="load"); await pg.wait_for_timeout(1500)
        res[mode] = await pg.evaluate("() => ({ intro: !!document.getElementById('vt-intro'), lock: document.documentElement.classList.contains('vt-lock'), skip: document.documentElement.classList.contains('vt-skip'), done: !!window.__vtIntroDone, scrollY })")
        res[mode]["intro_requests"] = reqs
        res[mode]["envelope_art_requests"] = [r for r in reqs if r.endswith(".webp")]
        await ctx.close()
    await b.close(); return res

async def replay(p):
    b = await p.chromium.launch(executable_path=CH); ctx = await b.new_context(**PH)
    await ctx.add_init_script("try{localStorage.setItem('vt-intro-seen','1')}catch(e){}")
    pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(URL + "?guest=Priya", wait_until="load"); await pg.wait_for_timeout(800)
    await pg.evaluate("localStorage.setItem('vt-intro-seen','1')")
    el = pg.locator("[data-testid=footer-replay-intro]"); await el.scroll_into_view_if_needed(); await el.click()
    await pg.wait_for_load_state("load"); await pg.wait_for_timeout(1200)
    r = await pg.evaluate("() => ({ url: location.pathname + location.search, intro: !!document.getElementById('vt-intro'), lock: document.documentElement.classList.contains('vt-lock') })")
    r["errors"] = errs; await b.close(); return r

async def fireworks_after_done(p):
    b = await p.chromium.launch(executable_path=CH); ctx = await b.new_context(**DT); pg = await ctx.new_page()
    await pg.goto(URL, wait_until="load"); await pg.wait_for_timeout(1200)
    await pg.evaluate("""() => { window.__fw = []; window.__done = null; addEventListener('vt-intro-done', () => window.__done = performance.now());
      const s = () => { const c = document.querySelector('canvas.sky-fw:not(.fw-smoke)'); let n = 0;
        if (c) { const g = c.getContext('2d'), d = g.getImageData(0, 0, c.width, c.height).data; for (let i = 0; i < d.length; i += 256) if ((d[i] + d[i+1] + d[i+2]) * d[i+3] / 255 > 240) n++ }
        window.__fw.push([Math.round(performance.now()), n]) }; window.__fwT = setInterval(s, 200) }""")
    await pg.mouse.click(735, 417); t0 = await pg.evaluate("performance.now()")
    await pg.wait_for_timeout(8000)
    fw, done = await pg.evaluate("[window.__fw, window.__done]")
    first = next((t for t, n in fw if n > 0), None)
    await b.close()
    return {"done_ms_after_tap": round(done - t0), "first_spark_ms_after_tap": first and round(first - t0), "sparks_before_done": sum(1 for t, n in fw if n > 0 and t < done)}

async def slow4g(p, runs=3):
    out = []
    for _ in range(runs):
        b = await p.chromium.launch(executable_path=CH); ctx = await b.new_context(**PH); pg = await ctx.new_page()
        cdp = await ctx.new_cdp_session(pg); await cdp.send("Network.enable"); await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
        await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 562.5, "downloadThroughput": 1.6e6 / 8 * .9, "uploadThroughput": 750e3 / 8 * .9})
        await pg.goto(URL, wait_until="commit")
        r = await pg.wait_for_function("""() => { const top = document.querySelector('#vt-intro .vt-top img'), seal = document.querySelector('#vt-intro .vt-seal img');
            const ok = i => i && i.complete && i.naturalWidth > 0; const iv = document.getElementById('vt-intro');
            if (!window.__ivory && iv && getComputedStyle(iv).backgroundImage.startsWith('url(')) window.__ivory = Math.round(performance.now());
            if (!window.__css && iv && getComputedStyle(iv.querySelector('.vt-env')).position === 'absolute') window.__css = Math.round(performance.now());
            return ok(top) && ok(seal) ? { first_paint: Math.round((performance.getEntriesByName('first-paint')[0] || {}).startTime || -1), styled: window.__css, full_art: Math.round(performance.now()) } : false }""", polling=50, timeout=30000)
        out.append(await r.json_value()); await b.close()
    return out

async def frames(p, rate=4):
    b = await p.chromium.launch(executable_path=CH); ctx = await b.new_context(**PH); pg = await ctx.new_page(); errs = []
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(URL, wait_until="load"); await pg.wait_for_timeout(1500)
    cdp = await ctx.new_cdp_session(pg); await cdp.send("Emulation.setCPUThrottlingRate", {"rate": rate})
    await pg.evaluate("""() => { window.__fr = []; window.__lt = []; let last = performance.now(); const t0 = last;
      const f = now => { window.__fr.push(now - last); last = now; if (now - t0 < 3000) requestAnimationFrame(f) }; requestAnimationFrame(f);
      new PerformanceObserver(l => l.getEntries().forEach(e => window.__lt.push(Math.round(e.duration)))).observe({ type: 'longtask' }) }""")
    await pg.touchscreen.tap(195, 422)
    await pg.wait_for_timeout(3400)
    fr, lt = await pg.evaluate("[window.__fr.slice(1), window.__lt]")
    await pg.wait_for_timeout(3000)
    after = await pg.evaluate("""() => new Promise(res => { let n = 0; const o = requestAnimationFrame; window.requestAnimationFrame = cb => { n++; return o(cb) };
      setTimeout(() => res({ canvases: document.querySelectorAll('canvas').length, raf_calls_1s: n, intro: !!document.getElementById('vt-intro') }), 1000) })""")
    await b.close()
    n = len(fr); over = sum(1 for d in fr if d > 16.7 * 1.5)
    return {"cpu": rate, "frames": n, "fps": round(n / (sum(fr) / 1000), 1), "pct_frames_over_25ms": round(over / n * 100, 1),
            "pct_frames_over_16.7ms": round(sum(1 for d in fr if d > 17.5) / n * 100, 1), "worst_ms": round(max(fr), 1), "long_tasks_ms": lt, "after_intro": after, "errors": errs}

async def main():
    which = sys.argv[1:]
    async with async_playwright() as p:
        res = {}
        if "return" in which: res["return_visit"] = await returning(p)
        if "replay" in which: res["replay_pill"] = await replay(p)
        if "fireworks" in which: res["site_fireworks"] = await fireworks_after_done(p)
        if "slow4g" in which: res["slow4g_envelope_visible_ms"] = await slow4g(p)
        if "frames" in which: res["phone_frames_4x"] = await frames(p)
        print(json.dumps(res))
        json.dump(res, open(f"{OUT}/checks-{'-'.join(which)}.json", "w"), indent=1)
asyncio.run(main())
