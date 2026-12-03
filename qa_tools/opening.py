import asyncio, json, os, sys
from playwright.async_api import async_playwright
ROOT = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
OUT = os.environ.get("QA_OUT", "/tmp/qa_open")
os.makedirs(OUT, exist_ok=True)

async def run(b, key, w, h, mob):
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
    page = await ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: m.type == "error" and errs.append(m.text))
    await page.goto(ROOT + "?guest=Priya", wait_until="commit")
    await page.wait_for_timeout(2000 + 1500)  # load + 2s
    await page.screenshot(path=f"{OUT}/{key}-first-screen-2s.jpg", quality=80, type="jpeg")
    r = {"errors": errs}
    r["state"] = await page.evaluate("""(() => ({ scrollY, htmlClass: document.documentElement.className, gate: !!document.querySelector('[data-testid=open-button], [data-testid=skip-intro-link]'),
        cue: document.querySelector('[data-testid=scroll-cue]').innerText, tip: document.querySelector('[data-testid=tap-sky-tip]').innerText,
        sky: window.__invite.sky(), sound: window.__invite.sound(), plate: document.querySelector('[data-testid=sky-plate]').currentSrc }))()""")
    # natural wheel/scroll works immediately
    lay = await page.evaluate("window.__invite.layout()")
    for f in (0.35, 0.7, 1.0):
        await page.evaluate(f"window.__invite.scrollToY({lay['vh'] * f})")
        await page.wait_for_timeout(1300)
        await page.screenshot(path=f"{OUT}/{key}-scroll-{int(f*100)}.jpg", quality=80, type="jpeg")
    await page.evaluate(f"window.__invite.scrollToY({lay['vh'] * 2.2})")
    await page.wait_for_timeout(800)
    r["sky_after_scroll"] = await page.evaluate("window.__invite.sky()")
    await ctx.close()
    return r

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        out = {"mobile": await run(b, "mobile", 390, 844, True), "desktop": await run(b, "desktop", 1470, 800, False)}
        await b.close()
    print(json.dumps(out))
asyncio.run(main())
