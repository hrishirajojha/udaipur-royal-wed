# Phone: tap before clip ready (right after DOMContentLoaded) -> canvas path; also Emergent link check
import asyncio
from playwright.async_api import async_playwright
BASE = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0].rstrip("/")
PHONE = dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(**PHONE); pg = await ctx.new_page(); errs = []; vreq = []
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("request", lambda r: (".webm" in r.url or ".mp4" in r.url) and vreq.append(r.url.split("/")[-1]))
        cdp = await ctx.new_cdp_session(pg); await cdp.send("Network.enable")
        await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 400, "downloadThroughput": 1.6e6 / 8 * .9, "uploadThroughput": 750e3 / 8 * .9})
        await pg.goto(BASE + "/?intro", wait_until="commit", timeout=90000)
        await pg.wait_for_function("() => [...document.querySelectorAll('#vt-intro .vt-bank img')].filter(i => i.complete && i.naturalWidth).length === 4", timeout=60000)
        await pg.wait_for_timeout(200)
        rs = await pg.evaluate("document.querySelector('.vt-real')?.readyState")
        await pg.touchscreen.tap(195, 422)
        await pg.wait_for_timeout(7000)
        out = await pg.evaluate("({ log: window.__vtIntroLog, intro: !!document.getElementById('vt-intro'), vid: !!document.querySelector('.vt-real'), canv: document.querySelectorAll('canvas').length, lock: document.documentElement.classList.contains('vt-lock'), done: !!window.__vtIntroDone, em: [...document.querySelectorAll('a[href*=emergent]')].map(a => a.href) })")
        print("rs@tap", rs, out, "video reqs", vreq, "errs", errs)
        await b.close()
asyncio.run(main())
