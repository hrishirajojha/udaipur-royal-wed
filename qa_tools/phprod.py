import asyncio, gzip, json
from playwright.async_api import async_playwright
UA = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, user_agent=UA); pg = await ctx.new_page(); c0 = await ctx.new_cdp_session(pg); await c0.send("Emulation.setUserAgentOverride", {"userAgent": UA, "platform": "Linux armv8l", "userAgentMetadata": {"brands": [{"brand": "Google Chrome", "version": "131"}, {"brand": "Chromium", "version": "131"}, {"brand": "Not_A Brand", "version": "24"}], "platform": "Android", "platformVersion": "14", "architecture": "", "model": "Pixel 8", "mobile": True}})
        await pg.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => false})")
        log = []
        async def onresp(r):
            u = r.url
            if "emergent.sh" in u or "posthog" in u or "recorder" in u:
                body = r.request.post_data_buffer or b""
                ev = "pageview" if b"$pageview" in body else ""
                if not ev and body[:2] == b"\x1f\x8b":
                    try: ev = "pageview(gz)" if b"$pageview" in gzip.decompress(body) else ""
                    except Exception: pass
                log.append((r.request.method, r.status, u.split("?")[0][:90], ev, len(body)))
        pg.on("request", lambda q: log.append(("REQ", q.method, q.resource_type, q.url.split("?")[0][:80], b"$pageview" in (q.post_data_buffer or b""), len(q.post_data_buffer or b""))) if "ap.emergent.sh" in q.url and q.method=="POST" else None)
        pg.on("response", lambda r: asyncio.ensure_future(onresp(r)))
        await pg.goto("http://localhost:3010/?guest=Priya", wait_until="load"); await pg.wait_for_timeout(9000); await pg.evaluate("window.scrollTo(0,800)"); await pg.wait_for_timeout(6000); await pg.evaluate("document.dispatchEvent(new Event('visibilitychange')); window.dispatchEvent(new Event('pagehide'))"); await pg.wait_for_timeout(2000); print(await pg.evaluate("JSON.stringify({q: window.posthog.get_distinct_id && window.posthog.get_distinct_id(), flags: !!window.posthog.featureFlags, cp: window.posthog.config.capture_pageview, bot: window.posthog._is_bot && window.posthog._is_bot(), opt: window.posthog.has_opted_out_capturing && window.posthog.has_opted_out_capturing()})"))
        for l in log: print(l)
        print(await pg.evaluate("JSON.stringify({rec: window.posthog.sessionRecordingStarted && window.posthog.sessionRecordingStarted(), cfg: window.posthog.config.disable_session_recording, scripts:[...document.scripts].map(s=>s.src.split('/').pop()).filter(Boolean)})"))
        await b.close()
asyncio.run(main())
