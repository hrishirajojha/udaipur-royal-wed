import asyncio, json, os
from PIL import Image
from playwright.async_api import async_playwright
ROOT = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
OUT = "/app/qa_tools/out_v7"
os.makedirs(OUT, exist_ok=True)
MARKS = (0.10, 0.25, 0.40, 0.55)
def crop(path, out):
    im = Image.open(path); w, h = im.size
    im.crop((0, int(h * 2 / 3), w, h)).resize((w * 2 // (2 if w > 1000 else 1), int(h / 3) * 2 // (2 if w > 1000 else 1))).save(out, quality=85)
async def run(b, key, w, h, mob):
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
    page = await ctx.new_page()
    cdp = await ctx.new_cdp_session(page)
    await page.goto(ROOT + "?guest=Priya", wait_until="load")
    await page.wait_for_timeout(3500)
    end = (await page.evaluate("window.__invite.mountChapters().then(() => window.__invite.chapterPins())"))["haldi"]["start"]
    shots = []
    async def snap(label):
        p = f"{OUT}/{key}-{label}.jpg"
        await page.screenshot(path=p, quality=82, type="jpeg")
        return p
    p = await snap("top-rest"); crop(p, f"{OUT}/{key}-top-rest-zoom.jpg")
    await page.mouse.move(w / 2, h / 2)
    async def step():
        if mob:
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": w / 2, "y": h * 0.7}]})
            for k in range(6):
                await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": w / 2, "y": h * 0.7 - 12 * (k + 1)}]})
                await page.wait_for_timeout(16)
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        else:
            await page.mouse.wheel(0, 36)
            await page.wait_for_timeout(16)
    for m in MARKS:
        target = round(end * m)
        while await page.evaluate("scrollY") < target - 150:
            await step()
        # mid-motion: keep scrolling while the frame is captured
        task = asyncio.ensure_future(asyncio.gather(*[step() for _ in range(1)]))
        p = await snap(f"{int(m*100)}-motion"); await task
        crop(p, f"{OUT}/{key}-{int(m*100)}-motion-zoom.jpg")
        await page.wait_for_timeout(900)
        p = await snap(f"{int(m*100)}-rest")
        shots.append({"mark": m, "y": await page.evaluate("Math.round(scrollY)")})
    canv = await page.evaluate("document.querySelectorAll('canvas').length")
    await ctx.close()
    return {"end": end, "shots": shots, "canvases": canv}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        out = {"desktop": await run(b, "desktop", 1470, 800, False), "mobile": await run(b, "mobile", 390, 844, True)}
        await b.close()
    print(json.dumps(out))
asyncio.run(main())
