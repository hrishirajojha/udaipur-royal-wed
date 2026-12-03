import asyncio, json, os, sys
from playwright.async_api import async_playwright
BASE = os.environ.get("QA_BASE", "http://localhost:3010/")
async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for key, vp, mob in [("desktop", (1470, 800), False), ("mobile", (390, 844), True)]:
            ctx = await b.new_context(viewport={"width": vp[0], "height": vp[1]}, is_mobile=mob, has_touch=mob)
            page = await ctx.new_page()
            cdp = await ctx.new_cdp_session(page)
            await cdp.send("Network.enable")
            await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
            sizes, urls = {}, {}
            cdp.on("Network.responseReceived", lambda e: urls.__setitem__(e["requestId"], e["response"]["url"]))
            cdp.on("Network.loadingFinished", lambda e: sizes.__setitem__(e["requestId"], e["encodedDataLength"]))
            await page.goto(BASE + "?guest=Priya", wait_until="load")
            await page.wait_for_timeout(3000)
            await page.evaluate("window.__invite.skip()")
            await page.wait_for_timeout(2500)
            H = await page.evaluate("document.documentElement.scrollHeight")
            y = 0
            while y < H:
                y += vp[1] * 0.5
                await page.evaluate(f"window.__invite.scrollToY({y})")
                await page.wait_for_timeout(250)
                H = await page.evaluate("document.documentElement.scrollHeight")
            await page.wait_for_timeout(2500)
            tot = sum(sizes.values())
            big = sorted(((sizes[k], urls.get(k, "?")) for k in sizes), reverse=True)[:8]
            out[key] = {"MB": round(tot / 1048576, 2), "requests": len(sizes), "top": [[round(s / 1024), u.split("/")[-1][:40]] for s, u in big]}
            await ctx.close()
        await b.close()
    print(json.dumps(out))
asyncio.run(main())
