import asyncio, sys
from playwright.async_api import async_playwright
R = sys.argv[1] if len(sys.argv) > 1 else "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h, ph in ((390, 844, True), (1440, 900, False)):
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=ph, has_touch=ph); pg = await ctx.new_page()
            cdp = await ctx.new_cdp_session(pg); await cdp.send("Network.enable"); reqs = {}
            cdp.on("Network.requestWillBeSent", lambda e: reqs.__setitem__(e["requestId"], [e["request"]["url"].split("?")[0].replace(R.rstrip("/"), ""), e["type"], e["request"].get("initialPriority"), round(e["timestamp"], 2)]))
            cdp.on("Network.loadingFinished", lambda e: reqs[e["requestId"]].append(e["encodedDataLength"]) if e["requestId"] in reqs else None)
            await pg.goto(R, wait_until="load"); await pg.wait_for_timeout(6000)
            rows = sorted(reqs.values(), key=lambda r: r[3]); t0 = rows[0][3]
            imgs = [r for r in rows if r[1] in ("Image", "Font", "Media", "Other") or r[0].endswith((".webp", ".png", ".jpg", ".woff2", ".json", ".mp3"))]
            print(w, "intro up:", await pg.evaluate("!!document.getElementById('vt-intro')"), "requests during intro (no tap):")
            for r in imgs: print("  ", f"+{round((r[3]-t0)*1000)}ms", r[2], r[1], (r[4] // 1024 if len(r) > 4 else "?"), "KB", r[0][-60:])
            await ctx.close()
        await b.close()
asyncio.run(main())
