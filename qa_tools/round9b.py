import asyncio, os
from playwright.async_api import async_playwright
R = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com"
OUT = "/tmp/r9"
GP = "(() => { const g = document.querySelector('.ch-palm .pm-group:last-child'); return g ? getComputedStyle(g).getPropertyValue('--gp') : 'none' })()"
FLAG = "(() => { try { return localStorage.getItem('vt-henna-done') } catch { return 'blocked' } })()"
async def henna(b, blocked=False):
    ctx = await b.new_context(viewport={"width": 1470, "height": 800})
    if blocked: await ctx.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new DOMException('blocked','SecurityError')}})")
    errs = []; pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(R + "/#mehendi", wait_until="load"); await pg.wait_for_timeout(4000)
    tag = "blocked" if blocked else "first"; vals = []
    for i in range(14):
        await pg.mouse.wheel(0, 400); await pg.wait_for_timeout(450)
        vals.append(await pg.evaluate(GP))
        if i == 1 and not blocked: await pg.screenshot(path=f"{OUT}/henna-first-mid.jpg", quality=70)
    print(tag, "gp", [v.strip()[:5] for v in vals], "flag", await pg.evaluate(FLAG), "errors", errs)
    for i in range(10): await pg.mouse.wheel(0, -500); await pg.wait_for_timeout(250)
    print(tag, "after scroll-up gp", (await pg.evaluate(GP)).strip()[:5])
    if blocked: await ctx.close(); return
    pg2 = await ctx.new_page(); await pg2.goto(R + "/#mehendi", wait_until="load"); await pg2.wait_for_timeout(4000)
    await pg2.mouse.wheel(0, 800); await pg2.wait_for_timeout(1200)
    print("repeat gp", (await pg2.evaluate(GP)).strip(), "done-class", await pg2.evaluate("!!document.querySelector('.ch-palm.is-done')"))
    await pg2.screenshot(path=f"{OUT}/henna-repeat-finished.jpg", quality=70); await ctx.close()
async def links(b, w, h, phone):
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=phone, has_touch=phone); pg = await ctx.new_page()
    await pg.goto(R + "/#wedding", wait_until="load"); await pg.wait_for_timeout(4000)
    ref = await pg.evaluate("scrollY"); await pg.goto(R + "/", wait_until="load"); await pg.wait_for_timeout(3500)
    H0 = await pg.evaluate("document.documentElement.scrollHeight")
    await pg.evaluate("document.querySelector('[data-testid=jump-to]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(1200)
    await pg.screenshot(path=f"{OUT}/jumpto-{w}.jpg", quality=70)
    hs = await pg.evaluate("[...document.querySelectorAll('.chapter-links a')].map(a => Math.round(a.getBoundingClientRect().height))")
    await pg.focus("[data-testid=jump-to-wedding]"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(2500)
    y = await pg.evaluate("scrollY"); top = await pg.evaluate("Math.round(document.getElementById('chapter-wedding').getBoundingClientRect().top)")
    print(w, "heights", sorted(set(hs)), "jump wedding scrollY", y, "hash-ref", ref, "section top", top, "url", pg.url[-9:])
    await pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); await pg.wait_for_timeout(2500)
    await pg.screenshot(path=f"{OUT}/footer-{w}.jpg", quality=70)
    v = await pg.evaluate("(() => { const n = document.querySelector('[data-testid=now-playing]'); const f = document.querySelector('[data-testid=footer-chapters]').getBoundingClientRect(); if (!n) return 'no player'; const r = n.getBoundingClientRect(); return {player:[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)], links:[Math.round(f.left),Math.round(f.top),Math.round(f.right),Math.round(f.bottom)]} })()")
    await pg.click("[data-testid=footer-chapters-sangeet]"); await pg.wait_for_timeout(2500)
    print(w, "footer->sangeet top", await pg.evaluate("Math.round(document.getElementById('chapter-sangeet').getBoundingClientRect().top)"), "overlap check", v, "height", H0, await pg.evaluate("document.documentElement.scrollHeight"))
    await ctx.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        await links(b, 390, 844, True); await links(b, 1470, 800, False); await links(b, 320, 700, True)
        
        await b.close()
asyncio.run(main())
