import asyncio, json, os, sys, shutil
from playwright.async_api import async_playwright
BASE = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
OUT = os.environ.get("QA_OUT", "/app/qa_tools/out_perf")
VIDEO = os.environ.get("QA_VIDEO", "0") == "1"
async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        kw = {"record_video_dir": OUT, "record_video_size": {"width": 390, "height": 844}} if VIDEO else {}
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, **kw)
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:200]))
        await page.goto(BASE + "?guest=Priya", wait_until="load")
        await page.wait_for_timeout(3000)
        H = await page.evaluate("document.documentElement.scrollHeight - innerHeight")
        await page.evaluate("window.scrollTo(0, 3000)"); await page.wait_for_timeout(1500)
        await page.evaluate("window.__invite.mountChapters && window.__invite.mountChapters()"); await page.wait_for_timeout(1500)
        await page.evaluate("window.scrollTo(0, 0)"); await page.wait_for_timeout(1000)
        H = await page.evaluate("document.documentElement.scrollHeight - innerHeight")
        log, shots, y, k = [], [], 0, 0
        while y < H:
            y = min(H, y + 110)
            await page.evaluate(f"window.scrollTo(0, {y})")
            await page.wait_for_timeout(250)
            st = await page.evaluate("({ y: Math.round(scrollY), at: (window.__invite.chapter && window.__invite.chapter()) || null, ...window.__invite.loops(), dom: document.querySelectorAll('canvas').length })")
            log.append(st)
            H = await page.evaluate("document.documentElement.scrollHeight - innerHeight")
            if (VIDEO or os.environ.get("SHOTS")) and len(log) % 12 == 0:
                k += 1
                await page.screenshot(path=f"{OUT}/shot-{k:02d}.jpg", quality=70, type="jpeg")
        await ctx.close()
        await b.close()
    mx = max(log, key=lambda r: (r["loops"], r["canvases"]))
    by = {}
    for r in log:
        key = r["at"] or ("top" if r["y"] < 900 else "journey/invitation")
        a = by.setdefault(key, {"max_loops": 0, "max_canvases": 0, "tasks": set()})
        a["max_loops"] = max(a["max_loops"], r["loops"]); a["max_canvases"] = max(a["max_canvases"], r["canvases"]); a["tasks"].update(r["tasks"] + r["engines"])
    for a in by.values(): a["tasks"] = sorted(a["tasks"])
    json.dump(log, open(f"{OUT}/loops-log.json", "w"))
    print(json.dumps({"samples": len(log), "errors": errs, "max": mx, "by_region": by}, indent=1))
asyncio.run(main())
