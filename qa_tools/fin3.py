import asyncio, os, sys
from playwright.async_api import async_playwright
U = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
REF = "file:///app/memory/product/assets/finale-ref/index.html"
OUT = "/tmp/qa-fin"
SIZES = [(1470, 800, False), (390, 844, True), (320, 640, True)] + ([(360, 740, True), (768, 1024, True), (1920, 1080, False)] if os.environ.get("ALL") else [])
CROSS = """(() => { const c = document.querySelector('.finale .arch'); const r = c.getBoundingClientRect(); const w = r.width, R = w / 2;
  const bad = []; for (const el of c.querySelectorAll('.kicker, .names, .sub, label, input, .count, .btn, .note')) { const b = el.getBoundingClientRect();
    for (const x of [b.left, b.right]) { const dx = x - (r.left + R); const y = b.top - r.top; if (y < R) { const yc = R - Math.sqrt(Math.max(0, R * R - dx * dx)); if (y < yc) bad.push(el.className || el.tagName); } } }
  return { w: Math.round(w), padTop: getComputedStyle(c).paddingTop, kickerTop: Math.round(c.querySelector('.kicker').getBoundingClientRect().top - r.top), crossing: bad }; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h, mob in SIZES:
            tag = f"{w}x{h}"
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob); pg = await ctx.new_page()
            errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(2500)
            await pg.evaluate("window.__invite.mountChapters()"); await pg.wait_for_timeout(1500)
            await pg.evaluate("document.querySelector('.finale').scrollIntoView()"); await pg.wait_for_timeout(2500)
            print(tag, "cross", await pg.evaluate(CROSS), "loops", await pg.evaluate("window.__invite.loops()"), "lanterns", await pg.evaluate("window.__invite.finaleState ? window.__invite.finaleState() : null"), errs)
            await pg.screenshot(path=f"{OUT}/ours-{tag}-before.jpg", quality=78, type="jpeg")
            await pg.screenshot(path=f"{OUT}/ours-{tag}-before-full.jpg", quality=70, type="jpeg", full_page=False, clip=None)
            if not os.environ.get("NOREL"):
                await pg.click("[data-testid=release-lantern-button]"); await pg.wait_for_timeout(300)
                print(tag, "empty submit: shake", await pg.evaluate("[document.querySelector('.finale .arch').classList.contains('shake'), document.activeElement.id, localStorage.getItem('vihaan-tara-wish')]"))
                await pg.fill("[data-testid=wish-input]", "Wishing you a lifetime of laughter")
                await pg.click("[data-testid=release-lantern-button]"); await pg.wait_for_timeout(1200)
                await pg.screenshot(path=f"{OUT}/ours-{tag}-releasing.jpg", quality=78, type="jpeg")
                await pg.wait_for_timeout(5000)
                await pg.evaluate("document.querySelector('.finale .arch').scrollIntoView({block:'start'})"); await pg.wait_for_timeout(800)
                await pg.screenshot(path=f"{OUT}/ours-{tag}-after.jpg", quality=78, type="jpeg")
                print(tag, "after", await pg.evaluate("[document.querySelector('[data-testid=finale]').dataset.state, !!document.querySelector('[data-testid=share-card-canvas]')]"))
            await ctx.close()
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob); pg = await ctx.new_page()
            await pg.goto(REF, wait_until="load"); await pg.wait_for_timeout(3000)
            await pg.screenshot(path=f"{OUT}/ref-{tag}.jpg", quality=78, type="jpeg")
            await ctx.close()
        await b.close()
asyncio.run(main())
