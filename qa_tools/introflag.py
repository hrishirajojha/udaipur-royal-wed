import asyncio, base64, io, os
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
R = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com"
OUT = "/tmp/intro"; os.makedirs(OUT, exist_ok=True)
ST = "({ intro: !!document.getElementById('vt-intro'), lock: document.documentElement.classList.contains('vt-lock'), done: !!window.__vtIntroDone, flag: (() => { try { return localStorage.getItem('vt-intro-seen') } catch (e) { return 'blocked' } })(), url: location.pathname + location.search + location.hash })"
async def first_frames(ctx, pg, url, tag):
    cdp = await ctx.new_cdp_session(pg); frames = []
    async def on(e):
        frames.append(e["data"]); await cdp.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})
    cdp.on("Page.screencastFrame", lambda e: asyncio.ensure_future(on(e)))
    await pg.goto("about:blank"); await pg.wait_for_timeout(300)
    await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 60})
    await pg.goto(url, wait_until="commit"); await pg.wait_for_timeout(2500); await cdp.send("Page.stopScreencast")
    # a cloud frame has the intro's mauve sky (r~166 g~112 b~148); the site's first screen is deep indigo
    cols = [np.asarray(Image.open(io.BytesIO(base64.b64decode(d))).convert("RGB").resize((20, 40))).reshape(-1, 3).mean(0).astype(int).tolist() for d in frames]
    cols = [c for c in cols if min(c) < 250]
    mauve = sum(1 for c in cols if c[0] > 140 and c[2] > 120 and c[1] < c[0])
    firsts = [d for d in frames if min(np.asarray(Image.open(io.BytesIO(base64.b64decode(d))).convert("RGB").resize((20, 40))).reshape(-1, 3).mean(0)) < 250]
    Image.open(io.BytesIO(base64.b64decode(firsts[0]))).save(f"{OUT}/{tag}-first-frame.jpg")
    print(tag, "screencast frames", len(frames), "first colours", cols[:3], "cloud-sky frames", mauve)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        await ctx.add_init_script("window.__lockSeen = false; window.__scrollTop = 0; new MutationObserver(() => { if (document.documentElement.classList.contains('vt-lock')) window.__lockSeen = true }).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] }); const _st = window.scrollTo; window.scrollTo = function () { window.__scrollTop++; return _st.apply(this, arguments) };")
        pg = await ctx.new_page(); reqs = []; pg.on("request", lambda r: reqs.append(r.url.split('/')[-1]) if "/intro/" in r.url and r.url.endswith(".webp") else None)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(R + "/?guest=Priya", wait_until="load"); await pg.wait_for_timeout(2000)
        print("first visit", await pg.evaluate(ST), "cloud files", sorted(reqs)); reqs.clear()
        await pg.tap("#vt-intro"); print("right after tap", await pg.evaluate(ST)); await pg.wait_for_timeout(5500)
        print("after intro", await pg.evaluate(ST))
        await first_frames(ctx, pg, R + "/?guest=Priya", "reload")
        print("reload: cloud requests", reqs, "vt-lock ever", await pg.evaluate("window.__lockSeen"), "scrollTo calls", await pg.evaluate("window.__scrollTop"), "vt-skip", await pg.evaluate("document.documentElement.classList.contains('vt-skip')")); reqs.clear()
        print("reload", await pg.evaluate(ST), "names visible", await pg.evaluate("(() => { const n = document.querySelector('.gate-names'); const r = n.getBoundingClientRect(); return r.top > 0 && getComputedStyle(n).opacity === '1' })()"),
              "scroll ok", await pg.evaluate("(window.scrollTo(0, 800), Math.round(scrollY))"))
        await pg.goto(R + "/?intro&guest=Priya", wait_until="load"); await pg.wait_for_timeout(1500)
        print("/?intro cloud files", sorted(reqs)); reqs.clear()
        print("/?intro", await pg.evaluate(ST), "greeting", await pg.evaluate("document.querySelector('.vt-dear').textContent"))
        await pg.tap("#vt-intro"); await pg.wait_for_timeout(5500)
        await pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); await pg.wait_for_timeout(1200)
        r = await pg.evaluate("(() => { const a = document.querySelector('[data-testid=footer-replay-intro]'); const b = a.getBoundingClientRect(); return [a.textContent, Math.round(b.width), Math.round(b.height), Math.round(b.left), Math.round(b.right)] })()")
        H = await pg.evaluate("document.documentElement.scrollHeight")
        await pg.screenshot(path=f"{OUT}/footer-replay-390.jpg", quality=75)
        await pg.click("[data-testid=footer-replay-intro]"); await pg.wait_for_load_state("load"); await pg.wait_for_timeout(1500)
        print("replay link", r, "page H", H, "->", await pg.evaluate(ST), "cloud files", len(reqs))
        await pg.go_back(); await pg.wait_for_timeout(1500); print("back:", await pg.evaluate(ST))
        await pg.go_forward(); await pg.wait_for_timeout(1500); print("forward:", await pg.evaluate(ST))
        print("errors", errs[:3]); await ctx.close()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True); pg = await ctx.new_page()
        await pg.goto(R + "/", wait_until="load"); await pg.wait_for_timeout(1500); print("fresh context", await pg.evaluate(ST))
        await pg.goto(R + "/", wait_until="load"); await pg.wait_for_timeout(1500); print("left without tapping, came back:", await pg.evaluate(ST)); await ctx.close()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        await ctx.add_init_script("Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('blocked', 'SecurityError') } })")
        pg = await ctx.new_page(); e2 = []; pg.on("pageerror", lambda e: e2.append(str(e)))
        await pg.goto(R + "/", wait_until="load"); await pg.wait_for_timeout(1500); print("storage blocked", await pg.evaluate(ST))
        await pg.tap("#vt-intro"); await pg.wait_for_timeout(5500); print("storage blocked after tap", await pg.evaluate(ST), "errors", e2[:3]); await ctx.close()
        await b.close()
asyncio.run(main())
