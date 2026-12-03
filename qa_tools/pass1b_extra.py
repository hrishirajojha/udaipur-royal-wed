import asyncio, json, os
from playwright.async_api import async_playwright
ROOT = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
OUT = "/tmp/qa_pass1b"

async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for key, (w, h), mob in [("desktop", (1470, 800), False), ("mobile", (390, 844), True)]:
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
            page = await ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append(str(e)))
            await page.goto(ROOT + "?guest=Priya", wait_until="load")
            await page.wait_for_function("window.__invite && window.__invite.chapterPins")
            await page.wait_for_timeout(2500)
            await page.evaluate("window.__invite.skip()")
            await page.wait_for_timeout(2500)
            pins = await page.evaluate("window.__invite.mountChapters().then(() => window.__invite.chapterPins())")
            r = {}
            st = pins["haldi"]["start"]
            await page.evaluate(f"window.__invite.scrollToY({st - h * 0.6})")
            await page.wait_for_timeout(900)
            await page.evaluate(f"window.__invite.scrollToY({st - h * 0.05})")
            await page.wait_for_timeout(1500)
            r["haldi_fly"] = await page.evaluate("document.querySelector('.ch-haldi').classList.contains('is-fly')")
            await page.screenshot(path=f"{OUT}/{key}-haldi-parakeets.jpg", quality=72, type="jpeg")
            await page.evaluate(f"window.__invite.scrollToY({st + h * 0.5})")
            await page.wait_for_timeout(1200)
            r["bell_rotation"] = await page.evaluate("getComputedStyle(document.querySelector('.bd-bell-l')).transform")
            st = pins["wedding"]["start"]
            await page.evaluate(f"window.__invite.scrollToY({st - h * 0.5})")
            await page.wait_for_timeout(900)
            await page.evaluate(f"window.__invite.scrollToY({st + h * 0.1})")
            await page.wait_for_timeout(1300)
            r["wedding_lift"] = await page.evaluate("document.querySelector('.ch-wedding').classList.contains('is-lift')")
            await page.screenshot(path=f"{OUT}/{key}-wedding-pigeons.jpg", quality=72, type="jpeg")
            # copy never crossed: moving DOM birds stay below the copy bottom
            r["birds_below_copy"] = await page.evaluate("""(() => { const s = document.querySelector('.ch-wedding'); const cb = s.querySelector('.ch-copy').getBoundingClientRect().bottom;
                return [...s.querySelectorAll('.bd-pigeons .bd-bird')].filter(b => b.getClientRects().length).map(b => Math.round(b.getBoundingClientRect().top - cb)); })()""")
            # parallax offsets of the three layers
            r["layers_y"] = await page.evaluate("[...document.querySelectorAll('.ch-wedding .bd-layer')].map(l => [l.dataset.depth, Math.round(new DOMMatrix(getComputedStyle(l).transform).m42)])")
            if not mob:
                await page.mouse.move(80, 80)
                await page.mouse.move(100, 90)
                await page.wait_for_timeout(1200)
                r["tilt"] = await page.evaluate("[getComputedStyle(document.querySelector('.chapters')).getPropertyValue('--tx'), getComputedStyle(document.querySelector('.ch-wedding .bd-front .bd-tilt')).transform]")
            # hidden tab: fx frames stop
            r["hidden_pause"] = await page.evaluate("""new Promise((res) => { const c = document.querySelector('.ch-wedding canvas.bd-fx'); Object.defineProperty(document, 'hidden', { configurable: true, get: () => true });
                document.dispatchEvent(new Event('visibilitychange')); setTimeout(() => { const a = c.toDataURL().length; setTimeout(() => res(a === c.toDataURL().length), 1500); }, 300); })""")
            r["errors"] = errs
            out[key] = r
            await ctx.close()
        await b.close()
    print(json.dumps(out))
asyncio.run(main())
