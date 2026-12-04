import asyncio, base64, io, sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
R = sys.argv[1] if len(sys.argv) > 1 else "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for run in range(3):
            ctx = await b.new_context(viewport={"width": 412, "height": 823}, is_mobile=True, has_touch=True, device_scale_factor=1.75)
            pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
            await cdp.send("Network.enable"); await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
            await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 150, "downloadThroughput": 1.6 * 1024 * 1024 / 8, "uploadThroughput": 750 * 1024 / 8})
            await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
            fin = {}; cdp.on("Network.loadingFinished", lambda e: fin.__setitem__(e["requestId"], e["timestamp"])); urls = {}
            cdp.on("Network.requestWillBeSent", lambda e: urls.__setitem__(e["requestId"], (e["request"]["url"], e["timestamp"])))
            frames = []
            async def on(e):
                frames.append((e["metadata"]["timestamp"], e["data"])); await cdp.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})
            cdp.on("Page.screencastFrame", lambda e: asyncio.ensure_future(on(e)))
            await pg.goto("about:blank"); await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 50})
            await pg.goto(R, wait_until="commit"); nav = min(t for u, t in urls.values()); await pg.wait_for_timeout(7000); await cdp.send("Page.stopScreencast")
            frames.sort(); arr = [(t, np.asarray(Image.open(io.BytesIO(base64.b64decode(d))).convert("L").resize((41, 82))).astype(float)) for t, d in frames]
            final = arr[-1][1]; first_paint = next(t for t, a in arr if a.mean() < 250)
            fp = next(a for t, a in arr if a.mean() < 250); full = np.abs(final - fp).mean()
            start = next(t for t, a in arr if a.mean() < 250 and np.abs(a - fp).mean() > 0.1 * full)
            done = next(t for t, a in arr if a.mean() < 250 and np.abs(a - fp).mean() >= 0.9 * full)
            clouds = {u.split('/')[-1]: round((fin.get(k, 0) - nav) * 1000) for k, (u, t) in urls.items() if '/intro/' in u and u.endswith('.webp')}
            ts0 = arr[0][0]
            print(f"run {run+1}: first paint +{round((first_paint - ts0)*1000)}ms, clouds start showing +{round((start - ts0)*1000)}ms, 90% visible +{round((done - ts0)*1000)}ms; cloud files finished (ms from nav):", clouds)
            Image.open(io.BytesIO(base64.b64decode(next(d for t, d in frames if t >= done)))).save(f"/tmp/intro/cloudvisible-{run+1}.jpg")
            await ctx.close()
        await b.close()
asyncio.run(main())
