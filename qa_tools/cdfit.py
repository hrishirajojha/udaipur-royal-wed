import asyncio
from playwright.async_api import async_playwright
U = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
JS = """() => [...document.querySelectorAll('.cd-unit')].map(u => {
  const l = u.querySelector('.cd-label'), p = u.querySelector('.cd-arch path').getBoundingClientRect();
  const r = document.createRange(); r.selectNodeContents(l); const t = r.getBoundingClientRect();
  const ls = parseFloat(getComputedStyle(l).letterSpacing) || 0;
  return [l.textContent, Math.round(u.getBoundingClientRect().width), +(t.left - p.left).toFixed(1), +(p.right - (t.right - ls)).toFixed(1), getComputedStyle(l).fontSize];
})"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h in ((320, 640), (360, 740), (390, 844), (1470, 800)):
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=w < 700, has_touch=w < 700, device_scale_factor=2); pg = await ctx.new_page()
            await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(2500)
            await pg.evaluate("document.querySelector('.countdown').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(2500)
            print(w, await pg.evaluate(JS))
            await pg.screenshot(path=f"/tmp/cd-{w}x{h}.jpg", type="jpeg", quality=75)
            await ctx.close()
        await b.close()
asyncio.run(main())
