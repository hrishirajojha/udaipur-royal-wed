import asyncio, json, os, re, sys
from playwright.async_api import async_playwright
ROOT = os.environ.get("ROOT", "http://localhost:3010")
HAR = "/tmp/phone.har"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=3, record_har_path=HAR)
        pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
        await pg.goto(ROOT + "/?guest=Priya", wait_until="load"); await pg.wait_for_timeout(3000)
        H = await pg.evaluate("document.documentElement.scrollHeight")
        while await pg.evaluate("scrollY + innerHeight") < H - 2:
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 200, "y": 650}]})
            for k in range(1, 9):
                await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": 200, "y": 650 - 400 * k / 8}]}); await asyncio.sleep(0.016)
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); await pg.wait_for_timeout(250)
        await pg.wait_for_timeout(2000)
        print("final height", await pg.evaluate("document.documentElement.scrollHeight"), "start", H)
        await ctx.close(); await b.close()
    har = json.load(open(HAR))["log"]["entries"]
    imgs, scripts = [], []
    for e in har:
        u = e["request"]["url"]; mt = e["response"]["content"].get("mimeType", ""); sz = max(e["response"].get("bodySize", 0), e["response"]["content"].get("size", 0))
        path = u.split("?")[0].replace(ROOT, "")
        if mt.startswith("image/") and not path.startswith("data:"): imgs.append((path, sz))
        if "javascript" in mt or path.endswith(".js"): scripts.append((path, sz))
    imgs.sort(key=lambda x: -x[1])
    print("images", len(imgs), "total KB", round(sum(s for _, s in imgs) / 1024), "largest", imgs[0][0], round(imgs[0][1] / 1024), "KB")
    desk = [p for p, _ in imgs if re.match(r"^/strip/strip-", p) or re.match(r"^/chapters/(bg/)?[^m/][^/]*\.webp", p) or p in ("/sky/sky-desktop.webp", "/sky/sky-phone.webp")]
    print("desktop files", desk)
    print("scripts", [(p.split("/")[-1], round(s / 1024)) for p, s in scripts])
    bad = [p for p, _ in scripts if re.search(r"fireworks|boot-sky|gsap|lenis|skyswarm|finalefx", p)]
    print("forbidden scripts", bad)
    print("top images", [(p, round(s / 1024)) for p, s in imgs[:6]])
asyncio.run(main())
