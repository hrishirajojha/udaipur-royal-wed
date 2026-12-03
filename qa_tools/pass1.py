import asyncio, json, os, sys
from playwright.async_api import async_playwright

ROOT = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
OUT = os.environ.get("QA_OUT", "/tmp/qa_pass1")
os.makedirs(OUT, exist_ok=True)
SIZES = {"desktop": (1470, 800), "mobile": (390, 844)}
SLUGS = ["haldi", "mehendi", "sangeet", "wedding", "reception"]


async def shot(page, name):
    await page.screenshot(path=f"{OUT}/{name}.jpg", quality=72, type="jpeg")


async def go(page, y):
    await page.evaluate(f"window.__invite.scrollToY({y})")
    await page.wait_for_timeout(1400)


async def run(b, key, only):
    w, h = SIZES[key]
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=key == "mobile", has_touch=key == "mobile", accept_downloads=(os.environ.get("DL") == "1"))
    page = await ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("crash", lambda: print("CRASH"))
    import time
    T0 = time.time()
    page.on("framenavigated", lambda f: f == page.main_frame and print("NAV", round(time.time() - T0, 1), flush=True))
    page.on("console", lambda m: ("HMR" in m.text or "WDS" in m.text or "reload" in m.text.lower()) and print("LOG", m.text[:150], flush=True))
    page.on("console", lambda m: m.type == "error" and errs.append(m.text))
    await page.goto(ROOT + "?guest=Priya", wait_until="load")
    await page.wait_for_function("window.__invite && window.__invite.chapterPins && Object.keys(window.__invite.chapterPins()).length === 5")
    await page.wait_for_timeout(2600)
    await page.evaluate("window.__invite.skip()")
    await page.wait_for_function("!document.documentElement.classList.contains('gate-locked')")
    await page.wait_for_timeout(2500)
    await page.evaluate("window.__flag = 1")
    pins = await page.evaluate("window.__invite.mountChapters().then(() => window.__invite.chapterPins())")
    res = {"pins": pins, "chapters": {}}
    for s in SLUGS:
        print("chapter", s, round(time.time() - T0, 1), await page.evaluate("[window.__flag, scrollY, document.documentElement.className]"), flush=True)
        st = pins[s]["start"]
        await go(page, st - h * 0.62)
        await go(page, st - h * 0.62)
        await shot(page, f"{key}-{s}-crossing")
        await go(page, st + h * 0.75)
        await go(page, st + h * 0.75)
        res["chapters"][s] = await page.evaluate("window.__invite.chapter()")
        await shot(page, f"{key}-{s}-settled")
    res["particles"] = await page.evaluate("window.__invite.particles()")
    if only != "chapters":
        await page.evaluate("document.querySelector('[data-testid=finale]').scrollIntoView({block: 'start'})")
        await page.wait_for_timeout(900)
        fy = await page.evaluate("(() => { const r = document.querySelector('[data-testid=wish-card]').getBoundingClientRect(); return scrollY + r.top - innerHeight * 0.22; })()")
        await go(page, fy)
        await shot(page, f"{key}-finale-before")
        print("fill", round(time.time() - T0, 1), flush=True)
        await page.fill("[data-testid=wish-input]", "Wishing you a lifetime of long drives and rooftop chai!")
        await page.click("[data-testid=release-lantern-button]")
        await page.wait_for_timeout(3700)
        await shot(page, f"{key}-finale-mid")
        res["midParticles"] = await page.evaluate("window.__invite.particles()")
        await page.wait_for_timeout(3600)
        await page.evaluate("document.querySelector('[data-testid=share-card]').scrollIntoView({block: 'center'})")
        await page.wait_for_timeout(1200)
        await shot(page, f"{key}-finale-share")
        res["finale"] = await page.evaluate("window.__invite.finaleState()")
        if key == "mobile":
            async with page.expect_download() as d:
                await page.click("[data-testid=share-download-button]")
            dl = await d.value
            await dl.save_as(f"{OUT}/share-card-priya.png")
    res["errors"] = errs
    await ctx.close()
    return res


async def main():
    only = sys.argv[1] if len(sys.argv) > 1 else "all"
    keys = sys.argv[2:] or list(SIZES)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for k in keys:
            print(k, json.dumps(await run(b, k, only)))
        await b.close()

asyncio.run(main())
