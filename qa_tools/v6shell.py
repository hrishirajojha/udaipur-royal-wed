import asyncio, json, os, statistics
import numpy as np, io
from PIL import Image
from playwright.async_api import async_playwright
BASE = os.environ.get("QA_BASE", "http://localhost:3010/")
async def once(b, i):
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    page = await ctx.new_page()
    cdp = await ctx.new_cdp_session(page)
    await cdp.send("Network.enable")
    await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
    await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 170, "downloadThroughput": 9 * 1024 * 1024 / 8, "uploadThroughput": 2 * 1024 * 1024 / 8})
    await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    await page.add_init_script("""window.__ho = { samples: 0 }; const iv = setInterval(() => {
      const t = document.querySelector('.journey .strip-tile-1') || document.querySelector('#boot-strip .strip-tile-1');
      const n = document.querySelector('.names-layer .gate-names');
      const cur = { t: Math.round(performance.now()), y: Math.round(scrollY), tile: t ? Math.round(t.getBoundingClientRect().top) : null, names: n ? Math.round(n.getBoundingClientRect().top) : null };
      if (!window.__ho.firstScroll && scrollY > 0) window.__ho.firstScroll = cur.t;
      if (window.__invite) { window.__ho.before = window.__ho.last; window.__ho.after = cur; clearInterval(iv); } else window.__ho.last = cur; }, 16);""")
    await page.goto(BASE + "?guest=Priya", wait_until="commit")
    await page.wait_for_function("document.getElementById('boot-strip') && document.body.scrollHeight > innerHeight * 2", timeout=10000, polling=20)
    r = {"scrollable_at": await page.evaluate("Math.round(performance.now())")}
    await page.wait_for_timeout(500)
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 200, "y": 600}]})
    for k in range(10):
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": 200, "y": 600 - 30 * (k + 1)}]})
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    await page.wait_for_timeout(300)
    r["swipe_at"] = await page.evaluate("Math.round(performance.now())")
    r["react_at_swipe"] = await page.evaluate("!!window.__invite")
    r["scrollY_after_swipe"] = await page.evaluate("Math.round(scrollY)")
    await page.wait_for_function("window.__ho && window.__ho.after", timeout=30000, polling=100)
    r["handover"] = await page.evaluate("window.__ho")
    before = None
    for _ in range(0):
        st = await page.evaluate("({ react: !!window.__invite, y: Math.round(scrollY), t: Math.round(performance.now()), tile: (() => { const t = document.querySelector('.journey .strip-tile-1') || document.querySelector('#boot-strip .strip-tile-1'); return t ? Math.round(t.getBoundingClientRect().top) : null; })(), names: (() => { const n = document.querySelector('.names-layer .gate-names'); return n ? Math.round(n.getBoundingClientRect().top) : null; })() })")
        if st["react"]:
            r["takeover_at"] = st["t"]; r["before"] = before; r["after"] = st
            break
        before = st
        await page.wait_for_timeout(50)
    await page.wait_for_timeout(1500)
    r["settled"] = await page.evaluate("({ y: Math.round(scrollY), tile: Math.round(document.querySelector('.journey .strip-tile-1').getBoundingClientRect().top), names: Math.round(document.querySelector('.names-layer .gate-names').getBoundingClientRect().top), shellStripGone: !document.getElementById('boot-strip-clip') })")
    await ctx.close()
    return r
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        runs = [await once(b, i) for i in range(3)]
        await b.close()
    print(json.dumps({"runs": runs, "median_scrollable_at": statistics.median(r["scrollable_at"] for r in runs), "median_takeover_at": statistics.median(r.get("takeover_at", 0) for r in runs)}, indent=1))
asyncio.run(main())
