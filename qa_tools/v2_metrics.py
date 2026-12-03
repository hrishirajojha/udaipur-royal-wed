import asyncio, io, json, os, statistics
from collections import Counter
from PIL import Image
from playwright.async_api import async_playwright

BASE = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
EXE = "/usr/local/bin/browser-use-chromium"
VIEWS = {"desktop": (1470, 708), "mobile": (390, 844)}


async def seam(b, key):
    w, h = VIEWS[key]
    ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=key == "mobile", has_touch=key == "mobile")
    page = await ctx.new_page()
    await page.goto(BASE + "?guest=Priya", wait_until="load")
    await page.wait_for_function("window.__invite")
    await page.evaluate("window.__invite.open()")
    await page.wait_for_timeout(500)
    end = await page.evaluate("window.__invite.layout().height")
    y = await page.evaluate(f"window.__invite.scrollToY({end} - innerHeight / 2)")
    await page.evaluate("Promise.race([Promise.all([...document.images].map(i => i.decode().catch(() => 0))), new Promise(r => setTimeout(r, 4000))])")
    await page.wait_for_timeout(600)
    y = await page.evaluate("window.scrollY")
    im = Image.open(io.BytesIO(await page.screenshot())).convert("RGB")
    row = round(end - y)
    if not 6 <= row <= h - 6:
        return {"error": f"boundary off screen: end={end} scrollY={y}"}
    out = {}
    for name, rr in (("strip_side", range(row - 6, row)), ("page_side", range(row, row + 6))):
        c = Counter(im.getpixel((x, r)) for r in rr for x in range(w))
        top, n = c.most_common(1)[0]
        out[name] = {"mode": "#%02X%02X%02X" % top, "share": round(n / sum(c.values()), 4), "max_delta_mode_vs_teal": max(abs(a - b) for a, b in zip(top, (15, 94, 90)))}
    im.crop((0, max(0, row - 120), w, min(h, row + 120))).save(f"/app/qa_tools/out/v2/{key}-tealseam.png")
    await ctx.close()
    return {"boundary_screen_row": row, **out}


OPAQUE = []


async def load_once(b):
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    page = await ctx.new_page()
    cdp = await ctx.new_cdp_session(page)
    await cdp.send("Network.enable")
    await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
    await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 170, "downloadThroughput": 9e6 / 8, "uploadThroughput": 1.5e6 / 8})
    await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    reqs = []
    page.on("request", lambda r: reqs.append(r.url.split("/")[-1]) if ".webp" in r.url else None)
    await page.goto(BASE + "?guest=Priya", wait_until="commit")
    await page.wait_for_function(
        "(() => { const t = document.querySelector('[data-testid=strip-tile-1]'); const b = document.querySelector('[data-testid=open-button]');"
        " return t && t.complete && t.naturalWidth > 0 && b && document.fonts.status === 'loaded' && parseFloat(getComputedStyle(b).opacity) > 0.05; })()",
        timeout=30000, polling=50)
    t = await page.evaluate("performance.now()")
    await page.wait_for_function("['greeting-pill', 'open-button'].every(id => getComputedStyle(document.querySelector(`[data-testid=${id}]`)).opacity === '1')", timeout=30000, polling=50)
    t_full = await page.evaluate("performance.now()")
    OPAQUE.append(round(t_full / 1000, 2))
    await page.wait_for_timeout(300)
    early = list(reqs)
    await ctx.close()
    return round(t / 1000, 2), early


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EXE, args=["--force-color-profile=srgb"])
        res = {"seam": {k: await seam(b, k) for k in VIEWS}} if os.environ.get("SEAM", "1") == "1" else {}
        runs = [await load_once(b) for _ in range(3)]
        res["load_runs_s"] = [r[0] for r in runs]
        res["load_median_s"] = statistics.median(res["load_runs_s"])
        res["webp_requested_at_first_screen"] = runs[-1][1]
        res["pill_button_fully_opaque_s"] = OPAQUE
        res["opaque_median_s"] = statistics.median(OPAQUE)
        await b.close()
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    asyncio.run(main())
