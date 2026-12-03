import asyncio, json, os, time
from playwright.async_api import async_playwright
ROOT = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
OUT = os.environ.get("QA_OUT", "/app/qa_tools/out_open")
os.makedirs(OUT, exist_ok=True)

async def shot(page, name):
    await page.screenshot(path=f"{OUT}/{name}.jpg", quality=80, type="jpeg")

async def run(b, key, w, h, mob):
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
    page = await ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    await page.goto(ROOT + "?guest=Priya", wait_until="load")
    await page.wait_for_timeout(2000)
    await shot(page, f"{key}-1-first-screen-2s-after-load")
    r = {"errors": errs}
    r["first"] = await page.evaluate("""(() => ({ scrollY, gate: !!document.querySelector('[data-testid=open-button]'), toran: !!document.querySelector('.toran'),
       svgLanterns: document.querySelectorAll('use[href="#lantern-art"], use[href="#guest-art"], #lantern-art').length, sprites: document.querySelectorAll('.sprite-lantern').length,
       sky: window.__invite.sky(), quality: window.__invite.quality(), sound: window.__invite.sound().on }))()""")
    hero = "document.querySelector('[data-testid=opening-sky]').dataset.taps || '0'"
    if mob:
        cdp = await ctx.new_cdp_session(page)
        async def touch(points, dt):
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": points[0][0], "y": points[0][1]}]})
            for x, y in points[1:]:
                await page.wait_for_timeout(dt)
                await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y}]})
            await page.wait_for_timeout(dt)
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        await touch([(200, 560 - i * 30) for i in range(12)], 16)
        await page.wait_for_timeout(500)
        r["after_swipe"] = {"taps": await page.evaluate(hero), "scrollY": await page.evaluate("scrollY")}
        await page.evaluate("window.__invite.scrollToY(0)")
        await page.wait_for_timeout(800)
        await touch([(120, 300)], 40)
    else:
        await page.mouse.move(300, 300)
        await page.mouse.down()
        await page.mouse.move(300, 360, steps=4)
        await page.mouse.up()
        r["after_drag"] = {"taps": await page.evaluate(hero)}
        await page.mouse.click(1100, 260)
    await page.wait_for_timeout(30)
    flash = await page.evaluate("!!document.querySelector('.shutter-flash')")
    await shot(page, f"{key}-2-first-tap-flash")
    await page.wait_for_timeout(700)
    await shot(page, f"{key}-3-tap-launch")
    r["after_tap"] = {"taps": await page.evaluate(hero), "flashSeen": flash}
    await page.wait_for_timeout(300)
    if mob:
        await touch([(260, 300)], 40)
    else:
        await page.mouse.click(400, 300)
    await page.wait_for_timeout(30)
    r["second_tap"] = {"taps": await page.evaluate(hero), "flash": await page.evaluate("!!document.querySelector('.shutter-flash')")}
    lay = await page.evaluate("window.__invite.layout()")
    r["cue_after_scroll"] = None
    for name, y in (("4-guest-lantern-crossing-dome", lay["dome"] - lay["vh"] * 0.55), ("5-palace-takeover", lay["vh"] * 1.0)):
        await page.evaluate(f"window.__invite.scrollToY({y})")
        await page.wait_for_timeout(1500)
        await shot(page, f"{key}-{name}")
    r["cue_after_scroll"] = await page.evaluate("document.querySelector('[data-testid=scroll-cue]').className")
    r["guest_text"] = await page.evaluate("document.querySelector('[data-testid=guest-lantern-text]').textContent")
    await page.evaluate(f"window.__invite.scrollToY({lay['vh'] * 2.5})")
    await page.wait_for_timeout(900)
    r["sky_paused_when_away"] = not (await page.evaluate("window.__invite.sky().running"))
    for hsh in ("mehendi", "nope"):
        p2 = await ctx.new_page()
        await p2.goto(ROOT + f"?guest=Priya#{hsh}", wait_until="load")
        await p2.wait_for_timeout(4500)
        r[f"hash_{hsh}"] = await p2.evaluate("({ chapter: window.__invite.chapter(), y: Math.round(scrollY) })")
        await p2.close()
    await ctx.close()
    return r

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        out = {"mobile": await run(b, "mobile", 390, 844, True), "desktop": await run(b, "desktop", 1470, 800, False)}
        await b.close()
    print(json.dumps(out))
asyncio.run(main())
