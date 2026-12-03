import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

ROOT = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
OUT = "/tmp/qa_pass1"
os.makedirs(OUT, exist_ok=True)
AC_SPY = "window.__ac = 0; const _AC = window.AudioContext; window.AudioContext = class extends _AC { constructor(...a) { super(...a); window.__ac += 1; window.__acLast = this; } };"
FAKE_VV = "(() => { const t = new EventTarget(); Object.defineProperty(t, 'height', { get: () => window.__vvh || innerHeight }); Object.defineProperty(t, 'offsetTop', { get: () => 0 }); Object.defineProperty(t, 'width', { get: () => innerWidth }); Object.defineProperty(window, 'visualViewport', { value: t }); })();"
NO_LS = "Object.defineProperty(window, 'localStorage', { get() { throw new Error('denied'); } });"


async def opened(page):
    await page.wait_for_function("window.__invite && window.__invite.chapterPins")
    await page.wait_for_timeout(2600)
    await page.evaluate("window.__invite.skip()")
    await page.wait_for_function("!document.documentElement.classList.contains('gate-locked')")
    await page.wait_for_timeout(1500)


async def new(b, mobile=True, **kw):
    ctx = await b.new_context(viewport={"width": 390, "height": 844} if mobile else {"width": 1470, "height": 800}, is_mobile=mobile, has_touch=mobile, accept_downloads=True, **kw)
    return ctx, await ctx.new_page()


async def release(page, text):
    await page.evaluate("document.querySelector('[data-testid=wish-card]').scrollIntoView({block: 'center'})")
    await page.wait_for_timeout(800)
    await page.fill("[data-testid=wish-input]", text)
    await page.click("[data-testid=release-lantern-button]")


async def main():
    R = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        # 1-2, 8-10: cards, dhol, release, plain text, network, footer (phone)
        ctx, page = await new(b)
        await page.add_init_script(AC_SPY)
        posts = []
        page.on("request", lambda r: r.method != "GET" and posts.append(r.method + " " + r.url))
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(ROOT + "?guest=Priya", wait_until="load")
        await opened(page)
        await page.evaluate("document.querySelector('[data-testid=event-card-haldi]').scrollIntoView({block: 'center'})")
        await page.wait_for_timeout(1200)
        await page.focus("[data-testid=event-card-haldi]")
        kb_outline = await page.evaluate("getComputedStyle(document.activeElement).outlineStyle")
        await page.keyboard.press("Enter")
        await page.wait_for_timeout(2600)
        R["enter_haldi"] = await page.evaluate("window.__invite.chapter()")
        await page.evaluate("document.querySelector('[data-testid=event-card-reception]').scrollIntoView({block: 'center'})")
        await page.wait_for_timeout(1200)
        await page.click("[data-testid=event-card-reception]")
        mouse_outline = await page.evaluate("getComputedStyle(document.activeElement).outlineStyle")
        await page.wait_for_timeout(3000)
        R["click_reception"] = await page.evaluate("window.__invite.chapter()")
        R["focus_ring"] = {"keyboard": kb_outline, "mouse": mouse_outline}
        await page.evaluate("window.__invite.scrollToChapter('sangeet')")
        await page.wait_for_timeout(3000)
        box = await page.locator("[data-testid=sangeet-dhol-button]").bounding_box()
        await page.locator("[data-testid=sangeet-dhol-button]").tap()
        await page.wait_for_timeout(300)
        R["dhol"] = {"box": [round(box["width"]), round(box["height"])], "ambientOn": await page.evaluate("document.querySelector('[data-testid=sound-toggle]').getAttribute('aria-pressed')"),
                     "audioContexts": await page.evaluate("window.__ac"), "state": await page.evaluate("window.__acLast && window.__acLast.state")}
        await release(page, "<b>bold</b> & rooftop chai")
        await page.wait_for_timeout(7500)
        R["plain_text"] = await page.evaluate("document.querySelector('[data-testid=finale-wish-text]').innerHTML")
        R["share_buttons"] = await page.evaluate("[...document.querySelectorAll('[data-testid^=share-]')].map(e => e.dataset.testid)")
        R["links"] = await page.evaluate("[...document.querySelectorAll('a[href*=emergent]')].map(a => a.href)")
        R["closing"] = await page.evaluate("document.querySelector('[data-testid=closing-line]').textContent")
        await page.reload(wait_until="load")
        await page.wait_for_function("window.__invite && window.__invite.finaleState && window.__invite.finaleState()")
        R["return_visit"] = await page.evaluate("window.__invite.finaleState()")
        R["non_get_requests"] = [x for x in posts if "emergent" not in x and "posthog" not in x.lower()]
        R["errors"] = errs
        await ctx.close()

        # 5-6: no guest and 40-character name cards, no localStorage
        for tag, q, init in [("noguest", "", NO_LS), ("40char", "?guest=Alexandrina%20Konstantinopoulou-Wellington", None)]:
            ctx, page = await new(b)
            if init:
                await page.add_init_script(init)
            await page.goto(ROOT + q, wait_until="load")
            await opened(page)
            await release(page, "Happy forever")
            await page.wait_for_timeout(7500)
            async with page.expect_download() as d:
                await page.click("[data-testid=share-download-button]")
            await (await d.value).save_as(f"{OUT}/share-card-{tag}.png")
            R[tag] = {"state": await page.evaluate("window.__invite.finaleState()"), "aria": await page.evaluate("document.querySelector('[data-testid=share-card-canvas]').getAttribute('aria-label')")}
            await ctx.close()

        # 11: keyboard open (visual viewport shrinks to 390x480)
        ctx, page = await new(b)
        await page.add_init_script(FAKE_VV)
        await page.goto(ROOT + "?guest=Priya", wait_until="load")
        await opened(page)
        await page.evaluate("document.querySelector('[data-testid=wish-card]').scrollIntoView({block: 'end'})")
        await page.wait_for_timeout(800)
        await page.focus("[data-testid=wish-input]")
        await page.keyboard.type("Typed with the keyboard up")
        await page.evaluate("window.__vvh = 480; visualViewport.dispatchEvent(new Event('resize'))")
        await page.wait_for_timeout(1200)
        r = await page.evaluate("(() => { const b = document.querySelector('[data-testid=release-lantern-button]').getBoundingClientRect(); const i = document.querySelector('[data-testid=wish-input]').getBoundingClientRect(); return {btnBottom: Math.round(b.bottom), inputTop: Math.round(i.top), vh: visualViewport.height, disabled: document.querySelector('[data-testid=release-lantern-button]').disabled}; })()")
        R["keyboard_open"] = r
        await page.screenshot(path=f"{OUT}/mobile-keyboard-open.jpg", quality=70, type="jpeg", clip={"x": 0, "y": 0, "width": 390, "height": 480})
        await page.click("[data-testid=release-lantern-button]")
        await page.wait_for_timeout(500)
        R["keyboard_open"]["released"] = await page.evaluate("window.__invite.finaleState().state")
        await ctx.close()

        # 3: reduced motion
        ctx, page = await new(b, reduced_motion="reduce")
        await page.goto(ROOT + "?guest=Priya", wait_until="load")
        await page.wait_for_function("window.__invite && window.__invite.chapterPins")
        await page.wait_for_timeout(2600)
        await page.evaluate("window.__invite.skip()")
        await page.wait_for_timeout(1500)
        await page.evaluate("document.querySelector('[data-testid=chapter-mehendi]').scrollIntoView()")
        await page.wait_for_timeout(1800)
        R["reduced"] = await page.evaluate("({pins: Object.keys(window.__invite.chapterPins()).length, heroTransform: getComputedStyle(document.querySelector('[data-testid=chapter-hero-mehendi]')).transform, dash: (document.querySelector('.pm-strokes path') && getComputedStyle(document.querySelector('.pm-strokes path')).strokeDashoffset), confetti: getComputedStyle(document.querySelector('.ch-confetti')).display})")
        await page.screenshot(path=f"{OUT}/mobile-reduced-mehendi.jpg", quality=70, type="jpeg")
        await ctx.close()

        # 13: fps during a chapter scroll at CPU 4x (phone)
        ctx, page = await new(b)
        cdp = await ctx.new_cdp_session(page)
        await page.goto(ROOT + "?guest=Priya", wait_until="load")
        await opened(page)
        pins = await page.evaluate("window.__invite.mountChapters().then(() => window.__invite.chapterPins())")
        await page.evaluate(f"window.__invite.scrollToY({pins['haldi']['start'] - 900})")
        await page.wait_for_timeout(1500)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        fps = await page.evaluate("""(async () => { const out = []; const t0 = performance.now(); let n = 0, worst = 0, prev = t0; let done = false;
          const tick = (t) => { n++; worst = Math.max(worst, t - prev); prev = t; if (!done) requestAnimationFrame(tick); }; requestAnimationFrame(tick);
          const y0 = scrollY; const end = y0 + 9000; await new Promise(r => { const step = () => { window.scrollBy(0, 30); if (scrollY < end && scrollY < document.documentElement.scrollHeight - innerHeight - 5) requestAnimationFrame(step); else r(); }; step(); });
          done = true; const ms = performance.now() - t0; return {fps: +(n / ms * 1000).toFixed(1), worstFrame: Math.round(worst), ms: Math.round(ms), particles: window.__invite.particles()}; })()""")
        R["fps_phone_cpu4"] = fps
        await ctx.close()
        await b.close()
    print(json.dumps(R, indent=1))


asyncio.run(main())
