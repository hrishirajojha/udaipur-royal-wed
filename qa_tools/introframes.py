import asyncio, base64, os, sys
from playwright.async_api import async_playwright
R = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/"
OUT = "/tmp/intro/frames"; os.makedirs(OUT, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h, ph in ((390, 844, True), (1440, 900, False)):
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=ph, has_touch=ph)
            pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
            await cdp.send("Network.enable"); await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
            await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 562.5, "downloadThroughput": 500 * 1024 / 8 * 0.9, "uploadThroughput": 500 * 1024 / 8 * 0.9})
            frames = []
            async def on_frame(e):
                frames.append((e["metadata"]["timestamp"], e["data"]))
                await cdp.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})
            cdp.on("Page.screencastFrame", lambda e: asyncio.ensure_future(on_frame(e)))
            await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 70, "everyNthFrame": 1})
            t0 = None
            await pg.goto(R, wait_until="commit"); await pg.wait_for_timeout(9000)
            await cdp.send("Page.stopScreencast")
            frames.sort(); t0 = frames[0][0]
            print(w, "frames", len(frames))
            from PIL import Image; import io, numpy as np
            prev = None; k = 0
            for ts, d in frames:
                im = Image.open(io.BytesIO(base64.b64decode(d))).convert("RGB"); a = np.asarray(im.resize((60, 120))).astype(float)
                if prev is None or np.abs(a - prev).mean() > 3:
                    im.save(f"{OUT}/{w}-{k:02d}-{int((ts - t0) * 1000)}ms.jpg", quality=70); print(w, k, f"+{int((ts - t0) * 1000)}ms", "mean rgb", [int(x) for x in a.reshape(-1, 3).mean(0)]); k += 1; prev = a
                if k >= 8: break
            await ctx.close()
        await b.close()
asyncio.run(main())
