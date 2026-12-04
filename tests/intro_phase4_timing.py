# Phase 4 intro: timing without screenshots, true early tap (delayed clip), QA gallery + openapi via browser
import asyncio, json, time
from playwright.async_api import async_playwright
BASE = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0].rstrip("/")
PHONE = dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
PROBE = """() => { window.__probe = []; const rec = ev => window.__probe.push({ ev, t: Math.round(performance.now()) });
  const b = document.querySelector('#vt-intro .vt-bank');
  if (b) new MutationObserver(() => rec(document.getElementById('vt-intro')?.classList.contains('vt-parted') ? 'bank-part' : 'bank-nudge')).observe(b, { attributes: true, attributeFilter: ['style'] });
  ['vt-intro-tap','vt-intro-unlock','vt-intro-done'].forEach(e => addEventListener(e, () => rec(e))); }"""

async def timing(b, name, opts, url, delay_vid=0):
    ctx = await b.new_context(**opts); pg = await ctx.new_page(); errs = []
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e)))
    if delay_vid:
        async def h(r):
            await asyncio.sleep(delay_vid); await r.continue_()
        await pg.route("**/*.{webm,mp4}", h)
    await pg.goto(url, wait_until="load"); await pg.evaluate(PROBE)
    if delay_vid: await pg.wait_for_timeout(1500)
    else:
        await pg.wait_for_function("() => { const v = document.querySelector('.vt-real'); return v && v.readyState >= 3 }", timeout=25000); await pg.wait_for_timeout(300)
    rs = await pg.evaluate("document.querySelector('.vt-real')?.readyState")
    if opts is PHONE: await pg.touchscreen.tap(195, 422)
    else: await pg.mouse.click(720, 450)
    tap = await pg.evaluate("performance.now()")
    await pg.wait_for_timeout(3000)
    aud = await pg.evaluate("(() => { const a = document.querySelector('audio'); return a ? { paused: a.paused, t: a.currentTime } : null })()")
    await pg.wait_for_timeout(3000)
    out = await pg.evaluate("({ log: window.__vtIntroLog, probe: window.__probe, intro: !!document.getElementById('vt-intro'), vid: !!document.querySelector('.vt-real'), canv: document.querySelectorAll('canvas').length, lock: document.documentElement.classList.contains('vt-lock') })")
    rel = lambda a: [(x["ev"], x["t"] - round(tap), x.get("media")) for x in (a or [])]
    print(name, "rs@tap", rs, "audio@3s", aud, "log", rel(out["log"]), "probe", rel(out["probe"]), {k: out[k] for k in ("intro", "vid", "canv", "lock")}, "errs", errs)
    await ctx.close()

async def gallery(b):
    ctx = await b.new_context(**DESK); pg = await ctx.new_page(); errs = []
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
    r = await pg.request.get(BASE + "/api/openapi.json"); print("openapi", r.status, (await r.text())[:60])
    resp = await pg.goto(BASE + "/qa/intro-real/index.html", wait_until="load"); await pg.wait_for_timeout(3000)
    st = await pg.evaluate("""async () => { const imgs = [...document.images].map(i => [i.getAttribute('src'), i.complete && i.naturalWidth > 0]);
      const vids = [...document.querySelectorAll('video')]; for (const v of vids) { v.muted = true; try { await v.play() } catch (e) {} }
      await new Promise(r => setTimeout(r, 1500)); return { title: document.title, imgs, vids: vids.map(v => [v.currentSrc.split('/').pop(), v.readyState, v.currentTime > 0, v.videoWidth]) } }""")
    print("gallery", resp.status, json.dumps(st), "errs", errs)
    await pg.screenshot(path="/app/tests/shot-gallery.jpg", quality=40); await ctx.close()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for i in range(2): await timing(b, f"phone-noshot{i}", PHONE, BASE + "/")
        await timing(b, "desk-noshot", DESK, BASE + "/")
        await timing(b, "phone-early-delayed", PHONE, BASE + "/?intro", delay_vid=4)
        await gallery(b)
        await b.close()
asyncio.run(main())
