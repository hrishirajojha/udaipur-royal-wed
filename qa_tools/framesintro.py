import asyncio, json, os, sys
from playwright.async_api import async_playwright
ROOT = os.environ.get("ROOT", "http://localhost:3010")
RATE = float(sys.argv[1]) if len(sys.argv) > 1 else 4
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=3)
        pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
        await pg.goto(ROOT + "/?guest=Priya", wait_until="load"); await pg.wait_for_timeout(2500)
        await pg.tap("#vt-intro"); await pg.wait_for_timeout(6000)
        print("intro gone", await pg.evaluate("!document.getElementById('vt-intro') && !document.documentElement.classList.contains('vt-lock')"), "canvases", await pg.evaluate("document.querySelectorAll('canvas').length"))
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": RATE})
        H = await pg.evaluate("document.documentElement.scrollHeight - innerHeight")
        events = []
        cdp.on("Tracing.dataCollected", lambda e: events.extend(e["value"]))
        done = asyncio.get_event_loop().create_future()
        cdp.on("Tracing.tracingComplete", lambda e: done.set_result(True))
        await cdp.send("Tracing.start", {"traceConfig": {"includedCategories": ["devtools.timeline", "disabled-by-default-devtools.timeline.frame", "toplevel"]}, "transferMode": "ReportEvents"})
        await cdp.send("Input.synthesizeScrollGesture", {"x": 200, "y": 600, "yDistance": -H, "speed": 1100, "gestureSourceType": os.environ.get("SRC", "mouse"), "repeatCount": 1})
        await pg.wait_for_timeout(500)
        await cdp.send("Tracing.end"); await done
        print("scrolled to", await pg.evaluate("Math.round(scrollY)"), "of", H)
        await ctx.close(); await b.close()
    draws = sorted(e["ts"] for e in events if e.get("name") == "DrawFrame")
    lt = [e["dur"] / 1000 for e in events if e.get("name") == "RunTask" and e.get("dur", 0) > 50000]
    iv = [(b - a) / 1000 for a, b in zip(draws, draws[1:])]
    # Only the scroll itself: trim idle gaps before the gesture starts and after it ends
    while iv and iv[0] > 100: iv.pop(0)
    while iv and iv[-1] > 100: iv.pop()
    print("top intervals", sorted(((round(x, 1), i) for i, x in enumerate(iv)), reverse=True)[:6], "of", len(iv))
    n = len(iv)
    o16 = sum(1 for x in iv if x > 18.4); o33 = sum(1 for x in iv if x > 33.4); o50 = sum(1 for x in iv if x > 50)
    print(json.dumps({"cpu": RATE, "frames": n, "over_16.7ms_pct": round(100 * o16 / max(1, n), 2), "over_33ms": o33, "over_50ms": o50, "longest_ms": round(max(iv), 1) if iv else None, "median_ms": round(sorted(iv)[n // 2], 1) if iv else None, "main_tasks_over_50ms": [round(x) for x in lt]}))
asyncio.run(main())
