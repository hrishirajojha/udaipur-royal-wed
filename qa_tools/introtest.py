import asyncio, base64, os, sys, json
from playwright.async_api import async_playwright
R = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/"
OUT = "/tmp/intro"; os.makedirs(OUT, exist_ok=True)
INIT = ("window.__cls = 0; new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value }).observe({ type: 'layout-shift', buffered: true });"
        "window.__ev = []; ['vt-intro-tap', 'vt-intro-unlock', 'vt-intro-done'].forEach(n => addEventListener(n, () => window.__ev.push([n, Math.round(performance.now())])));"
        "window.__raf = 0; const _r = window.requestAnimationFrame; window.requestAnimationFrame = f => { window.__raf++; return _r(f) };")
ST = """(() => ({ y: Math.round(scrollY), intro: !!document.getElementById('vt-intro'), lock: document.documentElement.classList.contains('vt-lock'), fx: document.querySelectorAll('canvas.vt-fx').length, canvases: document.querySelectorAll('canvas').length,
  paused: (document.querySelector('[data-testid=song-audio]') || {}).paused, label: (document.querySelector('[data-testid=player-play-button]') || {}).ariaLabel || null, ev: window.__ev, cls: +window.__cls.toFixed(4) }))()"""
async def run(b, w, h, ph, hash=""):
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=ph, has_touch=ph, device_scale_factor=2 if ph else 1)
    await ctx.add_init_script(INIT); pg = await ctx.new_page(); errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None); pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(R + hash, wait_until="load"); await pg.wait_for_timeout(2500)
    # lock: wheel (desktop) / touch drag (phone) must not scroll
    if ph:
        cdp = await ctx.new_cdp_session(pg)
        for t, y in (("touchStart", 600), ("touchMove", 300), ("touchMove", 100), ("touchEnd", 100)):
            await cdp.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [] if t == "touchEnd" else [{"x": w / 2, "y": y}]})
        await pg.wait_for_timeout(600)
        before = await pg.evaluate(ST)
        print(w, "after touch drag on clouds:", {k: before[k] for k in ("y", "intro", "lock")}, "(a drag >40px sideways starts the show; vertical drag only)")
        await pg.screenshot(path=f"{OUT}/{w}{hash[1:]}-0-clouds.jpg", quality=75)
        await pg.mouse.click(w / 2, h * 0.6) if False else await pg.tap("#vt-intro") if await pg.evaluate("!!document.getElementById('vt-intro')") else None
    else:
        await pg.screenshot(path=f"{OUT}/{w}{hash[1:]}-0-clouds.jpg", quality=75)
        await pg.mouse.move(w / 2, h / 2); await pg.mouse.wheel(0, 600)
    t0 = await pg.evaluate("performance.now()")
    shots = (450, 1000, 1350, 1800, 2600, 3900, 5200)
    for ms in shots:
        now = await pg.evaluate("performance.now()"); await pg.wait_for_timeout(max(0, ms - (now - t0)))
        if not hash: await pg.screenshot(path=f"{OUT}/{w}-t{ms}.jpg", quality=72)
        s = await pg.evaluate(ST)
        print(w, hash, f"t+{ms}ms", {k: s[k] for k in ("y", "intro", "lock", "fx", "canvases", "paused", "label")})
    s = await pg.evaluate(ST); print(w, hash, "events (ms since nav):", s["ev"], "tap at", round(t0))
    if hash:
        print(w, hash, "landed: section top", await pg.evaluate("Math.round(document.getElementById('chapter-sangeet').getBoundingClientRect().top)"), "scrollY", s["y"])
        await pg.screenshot(path=f"{OUT}/{w}-sangeet-landed.jpg", quality=72)
    else:
        await pg.mouse.wheel(0, 900); await pg.wait_for_timeout(1200)
        if ph:
            await pg.evaluate("window.scrollBy(0, 900)"); await pg.wait_for_timeout(500)
        print(w, "scrolls after intro: y =", await pg.evaluate("Math.round(scrollY)"))
        r0 = await pg.evaluate("window.__raf"); await pg.wait_for_timeout(2000); r1 = await pg.evaluate("window.__raf")
        print(w, "rAF calls in 2s after intro:", r1 - r0, "canvases", await pg.evaluate("document.querySelectorAll('canvas').length"), "fireworks drawing:", await pg.evaluate("(() => { const c = document.querySelector('canvas.sky-fw:not(.fw-smoke)'); if (!c) return 'none'; const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 64) if (d[i] > 30) n++; return n })()"))
    print(w, hash, "CLS through tap", (await pg.evaluate(ST))["cls"], "console errors", errs[:4])
    await ctx.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium", args=["--autoplay-policy=user-gesture-required"])
        for a in sys.argv[1:]:
            w, h, hs = a.split(":") + [""] * (3 - len(a.split(":")))
            await run(b, int(w), int(h), int(w) < 700, ("#" + hs) if hs else "")
        await b.close()
asyncio.run(main())
