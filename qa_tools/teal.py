import asyncio, json, io, os, sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
ROOT = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya")
COLS = {"teal": (15, 94, 90), "indigo": (11, 18, 48)}
def band(png):
    a = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)
    out = {}
    for name, c in COLS.items():
        m = (np.abs(a - np.array(c)) < 8).all(-1)
        rows = m.mean(1) > 0.9
        top = 0
        while top < len(rows) and rows[top]: top += 1
        bot = 0
        while bot < len(rows) and rows[-1 - bot]: bot += 1
        out[name] = (top, bot)
    return out
async def run(b, mob, w, h, n=int(os.environ.get('N', 30))):
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
    page = await ctx.new_page(); cdp = await ctx.new_cdp_session(page)
    await page.goto(ROOT, wait_until="load"); await page.wait_for_timeout(3500)
    if os.environ.get("CSS"): await page.add_style_tag(content=os.environ["CSS"]); await page.wait_for_timeout(500)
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
        bd = band(png)
        t, bt = bd["teal"]
        info = {"y": await page.evaluate("Math.round(scrollY)"), "top": t, "bottom": bt, "itop": bd["indigo"][0], "ibot": bd["indigo"][1]}
        if t and "probe" not in locals():
            probe = await page.evaluate("""(() => ({ y: scrollY, lenis: window.__invite.lenis && window.__invite.lenis() ? [window.__invite.lenis().animatedScroll, window.__invite.lenis().targetScroll] : null,
              at: document.elementsFromPoint(700, 3).slice(0, 5).map(e => e.className && e.className.baseVal === undefined ? e.className : e.tagName),
              tiles: [...document.querySelectorAll('.journey .strip-tile')].slice(0, 4).map(t => [Math.round(t.getBoundingClientRect().top), Math.round(t.getBoundingClientRect().bottom), t.complete]) }))()""")
            info["probe"] = probe
        if os.environ.get('SAVE'): open(f"out_v7/band-{'m' if mob else 'd'}-{i}.png", "wb").write(png)
        res.append(info)
    await ctx.close()
    return res
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        out = {}
        if os.environ.get("ONLY") != "m": out["desktop"] = await run(b, False, 1470, 800)
        if os.environ.get("ONLY") != "d": out["mobile"] = await run(b, True, 390, 844)
        await b.close()
    for k, v in out.items():
        print(k, len(v), "teal max_top", max(r["top"] for r in v), "max_bottom", max(r["bottom"] for r in v), "indigo max_top", max(r["itop"] for r in v), "max_bottom", max(r["ibot"] for r in v), [(r["y"], r["top"], r["bottom"], r["itop"], r["ibot"]) for r in v])
        pr = [r["probe"] for r in v if "probe" in r]
        if pr: print("  probe", pr[0])
asyncio.run(main())
