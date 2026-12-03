import asyncio, os, json, sys
from playwright.async_api import async_playwright
U = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com") + "/?guest=Priya"
OUT = "/tmp/qa-player"
os.makedirs(OUT, exist_ok=True)
async def ctxp(b, w, h, mob, reduced=False):
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob, reduced_motion="reduce" if reduced else "no-preference")
    pg = await ctx.new_page()
    audio = []
    pg.on("request", lambda r: audio.append(r.url) if "/audio/" in r.url else None)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    return ctx, pg, audio, errs
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium", args=["--autoplay-policy=no-user-gesture-required"])
        for name, w, h, mob in (("desktop", 1470, 800, False), ("phone", 390, 844, True)):
            ctx, pg, audio, errs = await ctxp(b, w, h, mob)
            await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(2500)
            geo = await pg.evaluate("""(() => { const r = e => { const b = document.querySelector(e).getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)] };
              return { pill: r('[data-testid=player-pill]'), cue: r('.journey .cue'), names: r('.gate-names'), dates: r('.dates-line') } })()""")
            print(name, "first screen", geo, "audio reqs", audio, "errs", errs)
            await pg.screenshot(path=f"{OUT}/{name}-1-first-screen.jpg", quality=80, type="jpeg")
            await pg.evaluate("window.__mark = 1")
            pg.on("framenavigated", lambda f: print("NAV", f.url) if f == pg.main_frame else None)
            await pg.click("[data-testid=player-play-button]"); await pg.wait_for_timeout(400)
            v1 = await pg.evaluate("window.__invite.sound()")
            await pg.wait_for_timeout(1600)
            v2 = await pg.evaluate("window.__invite.sound()")
            ms = await pg.evaluate("navigator.mediaSession.metadata ? { t: navigator.mediaSession.metadata.title, a: navigator.mediaSession.metadata.artist, al: navigator.mediaSession.metadata.album, art: navigator.mediaSession.metadata.artwork.map(x => [x.src, x.sizes]) , st: navigator.mediaSession.playbackState } : null")
            lbl = await pg.get_attribute("[data-testid=player-play-button]", "aria-label")
            print(name, "after play 0.4s", v1, "1.9s", v2, "label", lbl, "media", ms, "audio reqs", audio[:2])
            await pg.screenshot(path=f"{OUT}/{name}-2-playing.jpg", quality=80, type="jpeg")
            await pg.mouse.wheel(0, 300) if not mob else await pg.evaluate("window.scrollBy(0, 300)")
            await pg.wait_for_timeout(1200)
            st = await pg.evaluate("[document.querySelector('[data-testid=now-playing]').dataset.open, document.querySelector('[data-testid=now-playing]').dataset.playing, (() => { const b = document.querySelector('[data-testid=player-mini-button]').getBoundingClientRect(); return [Math.round(innerWidth - b.right), Math.round(innerHeight - b.bottom), Math.round(b.width)] })()]")
            print(name, "after scroll open/playing/mini", st, await pg.evaluate("[window.__mark, scrollY]"))
            await pg.screenshot(path=f"{OUT}/{name}-3-minimised.jpg", quality=80, type="jpeg")
            await pg.click("[data-testid=player-mini-button]"); await pg.wait_for_timeout(700)
            o = await pg.evaluate("document.querySelector('[data-testid=now-playing]').dataset.open")
            await pg.screenshot(path=f"{OUT}/{name}-4-reopened-corner.jpg", quality=80, type="jpeg")
            await pg.mouse.click(w * 0.3, h * 0.3); await pg.wait_for_timeout(700)
            o2 = await pg.evaluate("document.querySelector('[data-testid=now-playing]').dataset.open")
            await pg.click("[data-testid=player-mini-button]"); await pg.wait_for_timeout(700)
            await pg.click("[data-testid=player-minimise-button]"); await pg.wait_for_timeout(700)
            o3 = await pg.evaluate("[document.querySelector('[data-testid=now-playing]').dataset.open, document.querySelector('[data-testid=now-playing]').dataset.playing]")
            print(name, "reopen", o, "outside", o2, "X", o3)
            await pg.click("[data-testid=player-mini-button]"); await pg.wait_for_timeout(600)
            await pg.click("[data-testid=player-play-button]"); await pg.wait_for_timeout(200)
            p1 = await pg.evaluate("window.__invite.sound()")
            await pg.wait_for_timeout(700)
            p2 = await pg.evaluate("[window.__invite.sound(), document.querySelector('audio').paused]")
            print(name, "pause 0.2s", p1, "0.9s", p2)
            await pg.screenshot(path=f"{OUT}/{name}-5-paused-corner.jpg", quality=80, type="jpeg")
            print(name, "loops", await pg.evaluate("window.__invite.loops()"), "errs", errs)
            await ctx.close()
        await b.close()
asyncio.run(main())
