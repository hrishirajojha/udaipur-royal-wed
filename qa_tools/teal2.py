import asyncio, json, io, os, sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
ROOT = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
def band(png):
    a = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)
    teal = (np.abs(a[..., 0] - 15) < 10) & (np.abs(a[..., 1] - 94) < 12) & (np.abs(a[..., 2] - 90) < 12)
    rows = teal.mean(1) > 0.9
    top = 0
    while top < len(rows) and rows[top]: top += 1
    bot = 0
    while bot < len(rows) and rows[-1 - bot]: bot += 1
    return top, bot
async def run(b, mob, w, h, n=24):
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
    page = await ctx.new_page(); cdp = await ctx.new_cdp_session(page)
    await page.goto(ROOT, wait_until="load"); await page.wait_for_timeout(3500)
    await page.mouse.move(w / 2, h / 2)
    res = []
    for i in range(n):
        if mob:
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": w / 2, "y": h * 0.75}]})
            for k in range(5):
                await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": w / 2, "y": h * 0.75 - 30 * (k + 1)}]})
            png = await page.screenshot()
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        else:
            for k in range(3 if i % 3 else 8):
                await page.mouse.wheel(0, 60 if i % 3 else 240)
            png = await page.screenshot()
        t, bt = band(png)
        if i in (2, 6): open(f'/app/qa_tools/teal-{int(mob)}-{i}.png','wb').write(png)
        info = {"y": await page.evaluate("Math.round(scrollY)"), "top": t, "bottom": bt}
        if t and "probe" not in locals():
            probe = await page.evaluate("""(() => ({ y: scrollY, lenis: window.__invite.lenis && window.__invite.lenis() ? [window.__invite.lenis().animatedScroll, window.__invite.lenis().targetScroll] : null,
              at: document.elementsFromPoint(700, 3).slice(0, 5).map(e => e.className && e.className.baseVal === undefined ? e.className : e.tagName),
              tiles: [...document.querySelectorAll('.journey .strip-tile')].slice(0, 4).map(t => [Math.round(t.getBoundingClientRect().top), Math.round(t.getBoundingClientRect().bottom), t.complete]) }))()""")
            info["probe"] = probe
        res.append(info)
    await ctx.close()
    return res
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        out = {"mobile": await run(b, True, 390, 844, 8), "desktop": await run(b, False, 1470, 800, 8)}
        await b.close()
    for k, v in out.items():
        print(k, "max_top", max(r["top"] for r in v), "max_bottom", max(r["bottom"] for r in v), [(r["y"], r["top"], r["bottom"]) for r in v])
        pr = [r["probe"] for r in v if "probe" in r]
        if pr: print("  probe", pr[0])
asyncio.run(main())
