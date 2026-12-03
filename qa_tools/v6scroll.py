import asyncio, json, os
from playwright.async_api import async_playwright
ROOT = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
OUT = "/tmp/qa_v6"; os.makedirs(OUT, exist_ok=True)
MARKS = (0.10, 0.25, 0.40, 0.55)
async def run(b, key, w, h, mob):
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
    page = await ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    await page.goto(ROOT + "?guest=Priya", wait_until="load")
    await page.wait_for_timeout(3500)
    end = (await page.evaluate("window.__invite.mountChapters().then(() => window.__invite.chapterPins())"))["haldi"]["start"]
    await page.mouse.move(w / 2, h / 2)
    info = {"end": end, "shots": []}
    async def go(target, label):
        while True:
            y = await page.evaluate("scrollY")
            if abs(target - y) < 8: break
            step = max(-24, min(24, target - y))
            if mob: await page.evaluate(f"window.scrollBy(0, {step})")
            else: await page.mouse.wheel(0, step)
            await page.wait_for_timeout(16)
        await page.screenshot(path=f"{OUT}/{key}-{label}.jpg", quality=80, type="jpeg")
        st = await page.evaluate("({ y: Math.round(scrollY), sky: window.__invite.sky(), stack: getComputedStyle(document.querySelector('.sky-stack')).opacity, vis: getComputedStyle(document.querySelector('.sky-stack')).visibility })")
        info["shots"].append({"label": label, **st})
    for m in MARKS:
        await go(round(end * m), f"down-{int(m*100)}")
    await go(end, "down-100")
    for m in reversed(MARKS):
        await go(round(end * m), f"up-{int(m*100)}")
    await go(0, "up-0")
    info["errors"] = errs
    info["dom"] = await page.evaluate("""({ fireworksCanvas: document.querySelectorAll('canvas.fireworks').length, skyFw: document.querySelectorAll('canvas.sky-fw').length,
      stack: (() => { const s = document.querySelector('.sky-stack'); const cs = getComputedStyle(s); const c = document.querySelector('.sky-fw'); return { position: cs.position, h: s.clientHeight, canvas: [c.clientWidth, c.clientHeight], vh: innerHeight, vw: innerWidth }; })(),
      stripExt: document.querySelectorAll('.strip-ext, .strip-ext-blend, .strip-sky').length,
      tile1Mask: getComputedStyle(document.querySelector('[data-testid=strip-tile-1]')).maskImage || getComputedStyle(document.querySelector('[data-testid=strip-tile-1]')).webkitMaskImage,
      bootStripLeft: !!document.getElementById('boot-strip-clip') })""")
    await ctx.close()
    return info
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        out = {"desktop": await run(b, "desktop", 1470, 800, False), "mobile": await run(b, "mobile", 390, 844, True)}
        await b.close()
    print(json.dumps(out, indent=1))
asyncio.run(main())
