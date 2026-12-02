import asyncio, json, os, sys
from playwright.async_api import async_playwright

BASE = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
EXE = "/usr/local/bin/browser-use-chromium"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/app/qa_tools/out/v2"
PCTS = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0,15,30,45,60,75,90").split(",")]
VIEWS = {"desktop": (1470, 708), "mobile": (390, 844)}
os.makedirs(OUT, exist_ok=True)


async def run(b, key):
    w, h = VIEWS[key]
    ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=key == "mobile", has_touch=key == "mobile")
    page = await ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    await page.goto(BASE + "?guest=Priya", wait_until="load")
    await page.wait_for_function("window.__invite && document.querySelector('[data-testid=strip-tile-1]').complete")
    await page.wait_for_timeout(900)
    await page.screenshot(path=f"{OUT}/{key}-gate.png")
    await page.evaluate("window.__invite.open()")
    await page.wait_for_timeout(700)
    info = await page.evaluate("({layout: window.__invite.layout(), pacing: window.__invite.pacing(), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth})")
    shots = {}
    for p in PCTS:
        y = await page.evaluate(f"window.__invite.scrollToProgress({p / 100})")
        await page.evaluate("Promise.race([Promise.all([...document.images].filter(i => i.getBoundingClientRect().bottom > 0 && i.getBoundingClientRect().top < innerHeight).map(i => i.decode().catch(() => 0))), new Promise(r => setTimeout(r, 3000))])")
        await page.wait_for_timeout(450)
        await page.screenshot(path=f"{OUT}/{key}-{p:02d}.png")
        shots[p] = {"y": y, "section": await page.evaluate("window.__invite.section()")}
    await ctx.close()
    return {"info": info, "shots": shots, "errors": errs}


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EXE, args=["--force-color-profile=srgb"])
        res = {k: await run(b, k) for k in VIEWS}
        await b.close()
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    asyncio.run(main())
