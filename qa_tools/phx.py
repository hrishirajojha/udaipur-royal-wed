import asyncio, json, urllib.parse, base64, gzip
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium", args=["--disable-blink-features=AutomationControlled"])
        pg = await b.new_page(viewport={"width": 390, "height": 844}, user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1")
        cdp = await pg.context.new_cdp_session(pg)
        await cdp.send("Emulation.setUserAgentOverride", {"userAgent": "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36", "userAgentMetadata": {"brands": [{"brand": "Chromium", "version": "131"}, {"brand": "Google Chrome", "version": "131"}], "platform": "Android", "platformVersion": "14", "architecture": "", "model": "Pixel 8", "mobile": True}})
        reqs = []
        async def on_resp(r):
            if "emergent.sh" in r.url or "posthog" in r.url:
                body = r.request.post_data_buffer
                ev = None
                if body:
                    try:
                        raw = body
                        try: raw = gzip.decompress(body)
                        except Exception: pass
                        t = raw.decode("utf-8", "ignore")
                        if t.startswith("data="): t = base64.b64decode(urllib.parse.unquote(t[5:])).decode()
                        j = json.loads(t); j = j if isinstance(j, list) else j.get("batch", [j])
                        ev = [x.get("event") for x in j]
                    except Exception as e: ev = f"? {e}"[:60]
                reqs.append((r.request.method, r.status, r.url[:110], ev))
        pg.on("response", lambda r: asyncio.ensure_future(on_resp(r))); pg.on("request", lambda q: print("REQ", q.method, q.url[:120]) if "ap.emergent.sh" in q.url and "static" not in q.url else None)
        await pg.goto("http://localhost:3010/?guest=Priya", wait_until="load"); await pg.wait_for_timeout(16000); await pg.evaluate("window.scrollTo(0, 2000)"); await pg.wait_for_timeout(6000)
        for x in reqs: print(x)
        print("recorder loaded:", any("recorder" in x[2] for x in reqs))
        print("BOT", await pg.evaluate("[window.posthog && window.posthog._is_bot ? window.posthog._is_bot() : 'n/a', navigator.webdriver, JSON.stringify(navigator.userAgentData && navigator.userAgentData.brands), window.posthog && window.posthog.has_opted_out_capturing && window.posthog.has_opted_out_capturing()]"))
        await b.close()
asyncio.run(main())
