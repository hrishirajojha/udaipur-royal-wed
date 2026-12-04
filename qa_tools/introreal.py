import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

URL = os.environ.get("U") or open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0] + "/"
OUT = "/app/frontend/public/qa/intro-real"; os.makedirs(OUT, exist_ok=True)
ENGINE, MODE = sys.argv[1], sys.argv[2]          # chromium|webkit, phone|desktop
SLOW = "slow4g" in sys.argv[3:]
NOSHOT = "noshot" in sys.argv[3:]
TAG = f"{ENGINE}-{MODE}" + ("-slow4g" if SLOW else "") + ("-timing" if NOSHOT else "")

INFO = """() => { const v = document.querySelector('.vt-real'); return v ? { src: v.currentSrc.split('/').pop(), rect: v.getBoundingClientRect().toJSON(), fullscreen: !!document.fullscreenElement || !!v.webkitDisplayingFullscreen, playsinline: v.playsInline, muted: v.muted, paused: v.paused, opacity: getComputedStyle(v).opacity, blend: getComputedStyle(v).mixBlendMode, ua: navigator.userAgent.slice(0, 70) } : null }"""
PROBE = """() => { window.__probe = []; const t0 = performance.now(); const v = document.querySelector('.vt-real');
  const rec = (ev) => window.__probe.push({ ev, t: Math.round(performance.now()), media: v ? +v.currentTime.toFixed(3) : null });
  document.querySelectorAll('#vt-intro .vt-bank').forEach((b, i) => new MutationObserver(() => { if (i === 0) rec(document.getElementById('vt-intro')?.classList.contains('vt-parted') ? 'bank-part' : 'bank-nudge') }).observe(b, { attributes: true, attributeFilter: ['style'] }));
  ['vt-intro-tap', 'vt-intro-unlock', 'vt-intro-done'].forEach(e => addEventListener(e, () => rec(e)));
  if (v) { v.addEventListener('playing', () => rec('video-playing')); v.addEventListener('ended', () => rec('video-ended')); } }"""

async def main():
    async with async_playwright() as p:
        bt = p.webkit if ENGINE == "webkit" else p.chromium
        b = await (bt.launch() if ENGINE == "webkit" else bt.launch(executable_path="/usr/local/bin/browser-use-chromium"))
        opts = dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=ENGINE != "webkit" or True, has_touch=True) if MODE == "phone" else dict(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        if ENGINE == "webkit" and MODE == "phone": opts = dict(p.devices["iPhone 13"], viewport={"width": 390, "height": 844})
        ctx = await b.new_context(**opts); pg = await ctx.new_page()
        errs, reqs = [], []
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
        pg.on("pageerror", lambda e: errs.append(str(e)))
        t_nav = time.time()
        pg.on("request", lambda r: "/intro/" in r.url and reqs.append([round((time.time() - t_nav) * 1000), "req", r.url.split("/intro/")[1]]))
        pg.on("requestfinished", lambda r: "/intro/" in r.url and reqs.append([round((time.time() - t_nav) * 1000), "done", r.url.split("/intro/")[1]]))
        if SLOW and ENGINE == "chromium":
            cdp = await ctx.new_cdp_session(pg); await cdp.send("Network.enable")
            await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 562.5, "downloadThroughput": 1.6e6 / 8 * .9, "uploadThroughput": 750e3 / 8 * .9})
        await pg.goto(URL, wait_until="domcontentloaded")
        await pg.evaluate(PROBE)
        # wait until clouds are in and (normal network) the clip can play through
        t0 = time.time()
        while time.time() - t0 < (4 if SLOW else 20):
            st = await pg.evaluate("() => { const v = document.querySelector('.vt-real'); return { clouds: [...document.querySelectorAll('#vt-intro .vt-bank img')].filter(i => i.complete && i.naturalWidth).length, rs: v ? v.readyState : -1, src: v ? v.currentSrc.split('/').pop() : '' } }")
            if st["clouds"] == 4 and (SLOW or st["rs"] >= 3): break
            await pg.wait_for_timeout(100)
        await pg.wait_for_timeout(300)
        print(TAG, "before tap", st, "after", round(time.time() - t0, 2), "s")
        await pg.screenshot(path=f"{OUT}/{TAG}-0-clouds.jpg", quality=70)
        W = 195 if MODE == "phone" else 720; H = 422 if MODE == "phone" else 450
        if MODE == "phone": await pg.touchscreen.tap(W, H)
        else: await pg.mouse.click(W, H)
        tap_t = await pg.evaluate("() => performance.now()")
        await pg.wait_for_timeout(250)
        info = await pg.evaluate(INFO)
        for ms, name in () if NOSHOT else ((450, "1-burst"), (900, "2-pair"), (1500, "3-parting"), (2400, "4-open")):
            now = await pg.evaluate("() => performance.now()")
            await pg.wait_for_timeout(max(0, ms - (now - tap_t)))
            await pg.screenshot(path=f"{OUT}/{TAG}-{name}.jpg", quality=72)
        info2 = await pg.evaluate("""() => { const v = document.querySelector('.vt-real'); return v ? { src: v.currentSrc.split('/').pop(), rect: v.getBoundingClientRect().toJSON(), fullscreen: !!document.fullscreenElement || !!v.webkitDisplayingFullscreen, paused: v.paused, opacity: getComputedStyle(v).opacity, blend: getComputedStyle(v).mixBlendMode } : null }""")
        await pg.wait_for_timeout(4500)
        if info: info["at2400"] = info2
        end = await pg.evaluate("() => ({ intro: !!document.getElementById('vt-intro'), lock: document.documentElement.classList.contains('vt-lock'), canvases: document.querySelectorAll('canvas').length, done: !!window.__vtIntroDone, log: window.__vtIntroLog || [], probe: window.__probe })")
        rel = lambda a: [dict(x, t=x["t"] - round(tap_t)) for x in (a or [])]
        res = {"tag": TAG, "video": info, "end": {k: v for k, v in end.items() if k not in ("log", "probe")}, "introLog": rel(end["log"]), "probe": rel(end["probe"]), "requests": reqs, "errors": errs}
        json.dump(res, open(f"{OUT}/{TAG}.json", "w"), indent=1)
        print(json.dumps({k: res[k] for k in ("video", "end", "introLog", "errors")}))
        print("probe", [(x["ev"], x["t"], x["media"]) for x in res["probe"]])
        print("intro requests", [r for r in reqs if r[1] == "req"])
        await b.close()
asyncio.run(main())
