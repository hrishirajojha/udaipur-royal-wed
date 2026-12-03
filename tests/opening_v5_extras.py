# Extras: WhatsApp popup URL, reduced-motion no flash, JS-disabled boot frame, swipe flakiness x3, mobile reception shot
import asyncio, json
from playwright.async_api import async_playwright
BASE = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/"
OUT = "/app/test_reports/opening_v5"
OBS = "document.addEventListener('DOMContentLoaded',()=>{window.__flashes=0;new MutationObserver(ms=>{for(const m of ms)for(const n of m.addedNodes)if(n.classList&&n.classList.contains('shutter-flash'))window.__flashes++}).observe(document.documentElement,{childList:true,subtree:true})});"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        # WhatsApp popups
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        page = await ctx.new_page()
        await page.goto(BASE + "?guest=Priya", wait_until="load"); await page.wait_for_timeout(2500)
        await page.evaluate("window.open = (u) => { window.__wa = u; return null; }")
        await page.evaluate("document.querySelector('[data-testid=whatsapp-share-button]').scrollIntoView({block:'center'})"); await page.wait_for_timeout(500)
        await page.click("[data-testid=whatsapp-share-button]", force=True)
        print("whatsapp_url:", await page.evaluate("window.__wa"))
        # swipe x3 on fresh scroll positions
        cdp = await ctx.new_cdp_session(page)
        res = []
        for k in range(3):
            await page.evaluate("window.__invite.scrollToY(0)"); await page.wait_for_timeout(600)
            x, y0 = 100 + 80 * k, 650
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y0}]})
            for i in range(1, 11):
                await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y0 - 30 * i}]}); await page.wait_for_timeout(12)
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); await page.wait_for_timeout(700)
            res.append(await page.evaluate("[document.querySelector('[data-testid=opening-sky]').dataset.taps||'0', Math.round(scrollY)]"))
        print("swipes taps/scrollY:", res)
        # Short slow-ish tap (300ms hold, no move) should count; 400ms hold should not
        await page.evaluate("window.__invite.scrollToY(0)"); await page.wait_for_timeout(600)
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 200, "y": 300}]}); await page.wait_for_timeout(450)
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); await page.wait_for_timeout(500)
        print("long press 450ms taps:", await page.evaluate("document.querySelector('[data-testid=opening-sky]').dataset.taps||'0'"))
        await ctx.close()
        # reduced motion
        ctx = await b.new_context(viewport={"width": 1470, "height": 800}, reduced_motion="reduce")
        page = await ctx.new_page(); await page.add_init_script(OBS)
        await page.goto(BASE, wait_until="load"); await page.wait_for_timeout(3000)
        await page.mouse.click(1100, 260); await page.wait_for_timeout(600)
        print("reduced: taps/flashes", await page.evaluate("[document.querySelector('[data-testid=opening-sky]').dataset.taps, window.__flashes]"))
        await ctx.close()
        # JS disabled boot frame
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, java_script_enabled=False)
        page = await ctx.new_page(); await page.goto(BASE, wait_until="load"); await page.wait_for_timeout(1500)
        print("boot:", await page.evaluate("document.querySelector('.boot') ? document.querySelector('.boot').innerText : null") if False else await page.inner_text("#root"))
        await page.screenshot(path=f"{OUT}/boot-nojs.jpg", quality=40, type="jpeg")
        await ctx.close()
        # mobile reception
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        page = await ctx.new_page(); await page.goto(BASE + "#reception", wait_until="load"); await page.wait_for_timeout(6000)
        await page.screenshot(path=f"{OUT}/mobile-reception.jpg", quality=40, type="jpeg")
        await ctx.close(); await b.close()
asyncio.run(main())
