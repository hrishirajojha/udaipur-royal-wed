import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

URL = os.environ.get("U", "http://localhost:3010/")
OUT = "/app/frontend/public/qa/envelope"; os.makedirs(OUT, exist_ok=True)
W, H, DPR = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
FLAGS = sys.argv[4:]
TAG = f"{W}x{H}@{DPR:g}" + "".join("-" + f for f in FLAGS)
PROBE = """() => { window.__probe = []; const rec = ev => window.__probe.push({ ev, t: Math.round(performance.now()) });
  ['vt-intro-tap', 'vt-intro-unlock', 'vt-intro-done'].forEach(e => addEventListener(e, () => rec(e)));
  const c = document.getElementById('vt-intro'); if (c) new MutationObserver(() => rec('class:' + c.className)).observe(c, { attributes: true, attributeFilter: ['class'] });
  const b = window.__bootSky; if (b) { const t = setInterval(() => { const e = b.engine && (b.engine.auto || b.engine); if (e && e.running) { rec('site-fireworks-running'); clearInterval(t) } }, 50) } }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        phone = W < 700
        ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=DPR, is_mobile=phone, has_touch=phone,
                                  reduced_motion="reduce" if "reduced" in FLAGS else "no-preference")
        if "blockstorage" in FLAGS:
            await ctx.add_init_script("Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('blocked', 'SecurityError') } })")
        pg = await ctx.new_page(); errs, reqs = [], []
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("request", lambda r: "/intro/" in r.url and reqs.append(r.url.split("/intro/")[1]))
        if "noimg" in FLAGS: await pg.route("**/intro/*.webp", lambda r: r.abort())
        await pg.goto(URL + ("?intro" if "force" in FLAGS else ""), wait_until="load")
        await pg.evaluate(PROBE)
        await pg.wait_for_timeout(int(os.environ.get('WAIT', 1200)))
        shots = "noshot" not in FLAGS
        if shots: await pg.screenshot(path=f"{OUT}/{TAG}-0-closed.jpg", quality=80)
        if phone: await pg.touchscreen.tap(W / 2, H / 2)
        else: await pg.mouse.click(W / 2, H / 2)
        t0 = await pg.evaluate("performance.now()")
        for ms, name in (() if not shots else ((450, "1-glow"), (1050, "2-flaps"), (1750, "3-away"), (4200, "4-sky"))):
            now = await pg.evaluate("performance.now()"); await pg.wait_for_timeout(max(0, ms - (now - t0)))
            await pg.screenshot(path=f"{OUT}/{TAG}-{name}.jpg", quality=80)
        await pg.wait_for_timeout(5600 if not shots else 1500)
        st = await pg.evaluate("""() => ({ intro: !!document.getElementById('vt-intro'), lock: document.documentElement.classList.contains('vt-lock'), done: !!window.__vtIntroDone,
           canvases: document.querySelectorAll('canvas').length, music: (document.querySelector('[data-testid=now-playing] button[aria-label]') || {}).ariaLabel || null,
           playing: (() => { const a = document.querySelector('audio'); return a ? !a.paused : null })(), scrollY, log: window.__vtIntroLog, probe: window.__probe })""")
        rel = lambda a: [(x["ev"], x["t"] - round(t0)) for x in (a or [])]
        res = {"tag": TAG, "requests": reqs, "errors": errs, **{k: v for k, v in st.items() if k not in ("log", "probe")}, "log": rel(st["log"]), "probe": rel(st["probe"])}
        json.dump(res, open(f"{OUT}/{TAG}.json", "w"), indent=1)
        print(json.dumps(res)[:1500])
        await b.close()
asyncio.run(main())
