# Desktop: does the music start when tapping as soon as the clip is ready? when does the player mount?
import asyncio
from playwright.async_api import async_playwright
BASE = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0].rstrip("/")
DESK = dict(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
async def run(b, extra_wait):
    ctx = await b.new_context(**DESK); pg = await ctx.new_page()
    await pg.goto(BASE + "/", wait_until="load")
    await pg.wait_for_function("() => { const v = document.querySelector('.vt-real'); return v && v.readyState >= 3 }", timeout=25000)
    t_ready = await pg.evaluate("performance.now()")
    await pg.wait_for_timeout(extra_wait)
    st = await pg.evaluate("({ np: !!document.querySelector('[data-testid=now-playing]'), audio: !!document.querySelector('audio'), t: performance.now() })")
    await pg.mouse.click(720, 450); await pg.wait_for_timeout(2500)
    a = await pg.evaluate("(() => { const a = document.querySelector('[data-testid=song-audio]'); const np = document.querySelector('[data-testid=now-playing]'); return { paused: a && a.paused, t: a && a.currentTime, playing: np && np.dataset.playing, npAt: window.__npAt } })()")
    print(f"wait {extra_wait}ms after ready (ready at {round(t_ready)}ms): before tap {st}, 2.5s after tap {a}")
    await ctx.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w in (300, 1500, 4000): await run(b, w)
        await b.close()
asyncio.run(main())
