import asyncio, json, os, sys
from playwright.async_api import async_playwright
U = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com") + "/?guest=Priya"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/sb"
SHOW = "navigator.share = async () => {}; navigator.canShare = () => true;"
HIDE = "try { delete Navigator.prototype.share; delete Navigator.prototype.canShare } catch (e) {} navigator.share = undefined; navigator.canShare = undefined;"
M = """() => { const q = s => document.querySelector(s); const r = e => { const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)] };
  const card = q('[data-testid=share-card]'); const cr = card.getBoundingClientRect();
  return { card: r(card), btns: [...document.querySelectorAll('.fv-actions .btn')].map(b => { const s = b.querySelector('span'); const sr = s.getBoundingClientRect(); return [s.textContent, r(b), Math.round(sr.width), s.scrollWidth <= s.clientWidth + 1, s.getClientRects().length, getComputedStyle(b).backgroundImage.slice(0, 18) || getComputedStyle(b).backgroundColor, getComputedStyle(b).color, b.getBoundingClientRect().left >= cr.left - 0.5 && b.getBoundingClientRect().right <= cr.right + 0.5] }),
    cols: getComputedStyle(q('.fv-actions')).gridTemplateColumns, canvas: [q('[data-testid=share-card-canvas]').width, q('[data-testid=share-card-canvas]').height],
    wa: q('.fv-wa path').getAttribute('fill') } }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        os.makedirs(OUT, exist_ok=True)
        for w, h in ((320, 640), (390, 844), (1470, 800)):
            for mode, js in (("shown", SHOW), ("hidden", HIDE)):
                ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=w < 700, has_touch=w < 700, device_scale_factor=2)
                await ctx.add_init_script(js); pg = await ctx.new_page()
                await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(1500)
                await pg.evaluate("document.querySelector('[data-testid=finale]').scrollIntoView()"); await pg.wait_for_timeout(1500)
                await pg.fill("[data-testid=wish-input]", "Many happy years")
                await pg.click("[data-testid=release-lantern-button]"); await pg.wait_for_selector("[data-testid=share-download-button]:not([disabled])", timeout=15000)
                await pg.wait_for_timeout(1200)
                await pg.evaluate("document.querySelector('[data-testid=share-actions]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(800)
                print(w, mode, json.dumps(await pg.evaluate(M)))
                await pg.screenshot(path=f"{OUT}/share-{w}x{h}-{mode}.jpg", type="jpeg", quality=82)
                if mode == "shown" and w == 390:
                    await pg.keyboard.press("Tab"); await pg.focus("[data-testid=share-whatsapp-button]"); await pg.keyboard.press("Shift+Tab"); await pg.keyboard.press("Tab"); await pg.wait_for_timeout(300)
                    await pg.screenshot(path=f"{OUT}/share-{w}x{h}-focus.jpg", type="jpeg", quality=82)
                await ctx.close()
        await b.close()
asyncio.run(main())
