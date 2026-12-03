import asyncio
from playwright.async_api import async_playwright
U = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
M = """(() => { const sec = document.querySelector('.ch-wedding'); const img = sec.querySelector('.ch-car'); const r = img.getBoundingClientRect(); const ar = img.naturalWidth / img.naturalHeight;
  const ch = Math.min(r.height, r.width / ar), cw = ch * ar; const car = { l: r.left + (r.width - cw) / 2, r: r.left + (r.width + cw) / 2, t: r.bottom - ch, b: r.bottom };
  const box = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; };
  const copy = sec.querySelector('.ch-copy').getBoundingClientRect();
  return { vh: innerHeight, car: [car.l, car.t, car.r, car.b].map(Math.round), carH_vh: +(ch / innerHeight * 100).toFixed(1), clear_vh: +((innerHeight - car.b) / innerHeight * 100).toFixed(1), copyBottom: Math.round(copy.bottom),
    trumpet: box(sec.querySelector('.bd-trumpet')), dhol: box(sec.querySelector('.bd-drum')), tsrc: (sec.querySelector('.bd-trumpet')||{}).currentSrc, pigeons: getComputedStyle(sec.querySelector('.bd-pigeons')).display, filt: getComputedStyle(sec.querySelector('.bd-drum')).filter, heroT: getComputedStyle(sec.querySelector('.ch-hero')).transform }; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h, mob in ((1470, 800, False), (1920, 1080, False), (390, 844, True), (390, 667, True)):
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob); pg = await ctx.new_page()
            await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(2500)
            await pg.evaluate("window.__invite.mountChapters()"); await pg.wait_for_timeout(1500)
            y = await pg.evaluate("(window.__invite.chapterPins || window.__invite.pins)().wedding.start")
            await pg.evaluate(f"window.scrollTo(0, {y} - innerHeight * 1.2)"); await pg.wait_for_timeout(800)
            await pg.evaluate(f"window.scrollTo(0, {y} + 30)"); await pg.wait_for_timeout(3500)
            print(f"{w}x{h}", await pg.evaluate(M))
            await pg.screenshot(path=f"/tmp/qa-wed/wedding-{w}x{h}-settled.jpg", quality=80, type="jpeg")
            await pg.evaluate(f"window.scrollTo(0, {y} - innerHeight * 0.45)"); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"/tmp/qa-wed/wedding-{w}x{h}-arriving.jpg", quality=80, type="jpeg")
            await ctx.close()
        await b.close()
asyncio.run(main())
