import asyncio, os
from playwright.async_api import async_playwright
U = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
OUT = "/tmp/qa-player"
NP = "document.querySelector('[data-testid=now-playing]')"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium", args=["--autoplay-policy=no-user-gesture-required"])
        # JRN-204 short phone
        ctx = await b.new_context(viewport={"width": 390, "height": 667}, is_mobile=True, has_touch=True); pg = await ctx.new_page()
        await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(1500)
        print("short", await pg.evaluate(f"[{NP}.dataset.open, document.querySelector('[data-testid=player-mini-button]').className, getComputedStyle(document.querySelector('[data-testid=player-mini-button]')).animationName]"))
        await pg.screenshot(path=f"{OUT}/phone-short-minimised.jpg", quality=80, type="jpeg"); await ctx.close()
        # JRN-206 blocked audio
        ctx = await b.new_context(viewport={"width": 1470, "height": 800}); pg = await ctx.new_page()
        await pg.route("**/audio/*.m4a", lambda r: r.abort()); await pg.route("**/audio/*.mp3", lambda r: r.abort())
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(1500)
        await pg.click("[data-testid=player-play-button]"); await pg.wait_for_timeout(2000)
        print("blocked", await pg.evaluate(f"[{NP}.className, getComputedStyle({NP}).display, !!document.querySelector('[data-testid=player-pill]'), window.__invite.sound().on]"), errs)
        await pg.screenshot(path=f"{OUT}/desktop-audio-blocked.jpg", quality=80, type="jpeg"); await ctx.close()
        # JRN-209 keyboard + reduced motion, JRN-203 reload
        ctx = await b.new_context(viewport={"width": 1470, "height": 800}, reduced_motion="reduce"); pg = await ctx.new_page()
        await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(1500)
        await pg.focus("[data-testid=player-play-button]"); await pg.keyboard.press("Space"); await pg.wait_for_timeout(600)
        rm = await pg.evaluate("[document.activeElement.getAttribute('aria-label'), getComputedStyle(document.activeElement).outlineStyle, getComputedStyle(document.querySelector('.np-disc')).animationName, getComputedStyle(document.querySelector('.np-bars i')).animationName, window.__invite.sound().on]")
        print("keyboard+reduced", rm)
        await pg.screenshot(path=f"{OUT}/desktop-keyboard-focus-reduced.jpg", quality=80, type="jpeg")
        await pg.keyboard.press("Enter"); await pg.wait_for_timeout(800)
        print("enter->", await pg.evaluate("[document.activeElement.getAttribute('aria-label'), window.__invite.sound().on]"))
        await pg.focus("[data-testid=player-minimise-button]"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(600)
        print("minimise via key", await pg.evaluate(f"{NP}.dataset.open"), await pg.get_attribute("[data-testid=player-mini-button]", "aria-label"))
        await pg.keyboard.press("Tab"); await pg.wait_for_timeout(200)
        print("labels", await pg.evaluate("[...document.querySelectorAll('.np button')].map(b => b.getAttribute('aria-label'))"))
        await pg.reload(wait_until="load"); await pg.wait_for_timeout(1500)
        print("reload after pause", await pg.evaluate("[window.__invite.sound().on, document.querySelector('audio').paused, localStorage.getItem('vt-song')]"))
        await ctx.close()
        # JRN-205 chip, JRN-202 sfx gate
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True); pg = await ctx.new_page()
        await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(1500)
        await pg.evaluate("window.scrollBy(0, 200)"); await pg.wait_for_timeout(600)
        await pg.evaluate("window.dispatchEvent(new CustomEvent('lantern-released'))"); await pg.wait_for_timeout(500)
        c1 = await pg.evaluate("!!document.querySelector('[data-testid=player-play-chip]')")
        await pg.screenshot(path=f"{OUT}/phone-play-chip.jpg", quality=80, type="jpeg")
        await pg.wait_for_timeout(4000)
        c2 = await pg.evaluate("!!document.querySelector('[data-testid=player-play-chip]')")
        print("chip paused", c1, "after 4.5s", c2, "audio paused", await pg.evaluate("document.querySelector('audio').paused"))
        await pg.click("[data-testid=player-mini-button]"); await pg.wait_for_timeout(500)
        await pg.click("[data-testid=player-play-button]"); await pg.wait_for_timeout(800)
        await pg.evaluate("window.dispatchEvent(new CustomEvent('lantern-released'))"); await pg.wait_for_timeout(500)
        print("chip while playing", await pg.evaluate("!!document.querySelector('[data-testid=player-play-chip]')"))
        await pg.reload(wait_until="load"); await pg.wait_for_timeout(1500)
        print("reload after play", await pg.evaluate("[window.__invite.sound().on, document.querySelector('audio').paused, localStorage.getItem('vt-song')]"))
        await ctx.close()
        await b.close()
asyncio.run(main())
