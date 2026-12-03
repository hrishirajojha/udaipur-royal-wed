import asyncio, os, sys
from playwright.async_api import async_playwright
R = sys.argv[1] if len(sys.argv) > 1 else "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com"
OUT = "/tmp/r10"; os.makedirs(OUT, exist_ok=True)
M = """(() => { const r = e => { const b = document.querySelector(e).getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)] };
  const h = document.querySelector('.invite [data-testid=gate-names]') ? '.invite ' : '';
  const n = document.querySelector(h + '.gate-names'); const a = n.querySelector('.amp').getBoundingClientRect(); const nb = n.getBoundingClientRect();
  return { vw: innerWidth, names: r(h + '.gate-names'), oneLine: Math.round(nb.height) <= Math.round(parseFloat(getComputedStyle(n).fontSize) * 1.25), fs: getComputedStyle(n).fontSize,
    ampMid: Math.round((a.top + a.bottom) / 2 - (nb.top + nb.bottom) / 2), date: r(h + '.dates-line'), gap: Math.round(document.querySelector(h + '.dates-line').getBoundingClientRect().top - nb.bottom),
    dateFits: document.querySelector(h + '.dates-line').scrollWidth <= document.querySelector(h + '.dates-line').clientWidth, shadow: getComputedStyle(n).textShadow } })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h, ph in ((360, 780, True), (390, 844, True), (430, 932, True), (1470, 800, False)):
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=ph, has_touch=ph); pg = await ctx.new_page()
            await pg.goto(R + "/?guest=Priya", wait_until="load"); await pg.wait_for_timeout(3500)
            print(w, await pg.evaluate(M))
            await pg.screenshot(path=f"{OUT}/first-{w}.jpg", quality=72)
            if ph and w != 430:
                await pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); await pg.wait_for_timeout(2000)
                await pg.screenshot(path=f"{OUT}/footer-{w}.jpg", quality=72)
                print(w, "footer", await pg.evaluate("(() => { const a = document.querySelector('[data-testid=footer-emergent-link]'); return [...a.children].map(c => [c.textContent, Math.round(c.getBoundingClientRect().height), Math.round(c.getBoundingClientRect().width)]).concat([a.href.slice(-50), a.target, a.rel, getComputedStyle(a).borderBottomWidth]) })()"))
            await ctx.close()
        await b.close()
asyncio.run(main())
