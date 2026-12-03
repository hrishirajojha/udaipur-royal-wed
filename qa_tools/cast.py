import asyncio, base64, io, os, json
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
ROOT = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya")
COLS = {"teal": (15, 94, 90), "indigo": (11, 18, 48)}
def band(a):
    out = {}
    for name, c in COLS.items():
        m = (np.abs(a - np.array(c)) < 10).all(-1)
        rows = m.mean(1) > 0.9
        t = 0
        while t < len(rows) and rows[t]: t += 1
        bt = 0
        while bt < len(rows) and rows[-1 - bt]: bt += 1
        out[name] = (t, bt)
    return out
async def run(b, mob, w, h, nolenis):
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
    page = await ctx.new_page()
    if nolenis: await page.add_init_script("window.__noLenis = true")
    cdp = await ctx.new_cdp_session(page)
    await page.goto(ROOT, wait_until="load"); await page.wait_for_timeout(3500)
    await page.mouse.move(w / 2, h / 2)
    frames = []
    async def on_frame(ev):
        frames.append((ev["data"], ev["metadata"].get("scrollOffsetY", 0)))
        try: await cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
        except Exception: pass
    cdp.on("Page.screencastFrame", lambda ev: asyncio.ensure_future(on_frame(ev)))
    await cdp.send("Page.startScreencast", {"format": "png", "maxWidth": w, "maxHeight": h, "everyNthFrame": 1})
    for i in range(int(os.environ.get("N", 14))):
        if mob:
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": w / 2, "y": h * 0.8}]})
            for k in range(8):
                await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": w / 2, "y": h * 0.8 - 50 * (k + 1)}]})
                await page.wait_for_timeout(16)
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            await page.wait_for_timeout(250)
        else:
            for k in range(3 if i % 3 else 8):
                await page.mouse.wheel(0, 100 if i % 3 else 400)
                await page.wait_for_timeout(16)
            await page.wait_for_timeout(300)
    await cdp.send("Page.stopScreencast")
    await page.wait_for_timeout(300)
    res = []
    tag = ("m" if mob else "d") + ("-native" if nolenis else "")
    for j, (d, so) in enumerate(frames):
        im = Image.open(io.BytesIO(base64.b64decode(d))).convert("RGB")
        a = np.asarray(im).astype(int)
        bd = band(a)
        res.append((round(so), bd["teal"], bd["indigo"]))
        if os.environ.get("SAVE") and j % 45 == 12: im.save(f"/app/frontend/public/qa/opening-v7/cast-{tag}-{j:03d}-y{round(so)}.jpg", quality=72)
    y = await page.evaluate("scrollY")
    rest = {}
    if not mob and not nolenis: await page.add_style_tag(content="html.lenis{scroll-behavior:auto}")
    for so in sorted({r[0] for r in res if r[1][0] or r[1][1] or r[2][0] or r[2][1]}):
        await page.evaluate(f"window.scrollTo(0, {so})")
        await page.wait_for_timeout(700)
        a = np.asarray(Image.open(io.BytesIO(await page.screenshot())).convert("RGB")).astype(int)
        rest[so] = band(a)
    lag = []
    for so, t, i in res:
        if so in rest:
            rt, ri = rest[so]["teal"], rest[so]["indigo"]
            ex = max(t[0] - rt[0], t[1] - rt[1], i[0] - ri[0], i[1] - ri[1], 0)
            if ex > 2: lag.append((so, t, i, rt, ri))
    await ctx.close()
    json.dump({"frames": len(res), "lag": lag, "all": res}, open(f"/app/frontend/public/qa/opening-v7/teal-scan-{tag}.json", "w"))
    print(tag, "LAG frames", len(lag), "max extra band", max([max(l[1][0]-l[3][0], l[1][1]-l[3][1], l[2][0]-l[4][0], l[2][1]-l[4][1]) for l in lag] + [0]), lag[:10])
    mt = max([r[1][0] for r in res] + [0]); mb = max([r[1][1] for r in res] + [0])
    it = max([r[2][0] for r in res] + [0]); ib = max([r[2][1] for r in res] + [0])
    print(tag, "frames", len(res), "endY", round(y), "teal top/bottom", mt, mb, "indigo top/bottom", it, ib)
    print("  nonzero", [r for r in res if r[1][0] or r[1][1] or r[2][0] or r[2][1]][:12])
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for mode in os.environ.get("MODES", "d,dn,m").split(","):
            await run(b, mode == "m", 390 if mode == "m" else 1470, 844 if mode == "m" else 800, mode == "dn")
        await b.close()
asyncio.run(main())
