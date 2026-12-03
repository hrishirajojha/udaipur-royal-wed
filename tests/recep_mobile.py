# Mobile reception: are horizontal streaks persistent? which layer?
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        page = await (await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)).new_page()
        await page.goto("https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/#reception", wait_until="load"); await page.wait_for_timeout(9000)
        await page.screenshot(path="/app/test_reports/opening_v5/mrec-a.png", clip={"x":0,"y":330,"width":390,"height":150})
        await page.evaluate("document.querySelectorAll('.bd-reception canvas').forEach(c=>c.style.visibility='hidden')"); await page.wait_for_timeout(300)
        await page.screenshot(path="/app/test_reports/opening_v5/mrec-nocanvas.png", clip={"x":0,"y":330,"width":390,"height":150})
        print(await page.evaluate("Array.from(document.querySelectorAll('.bd-reception img')).map(i=>[i.currentSrc.split('/').pop(), Math.round(i.getBoundingClientRect().left), Math.round(i.getBoundingClientRect().top), Math.round(i.getBoundingClientRect().width), Math.round(i.getBoundingClientRect().height)])"))
        await b.close()
asyncio.run(main())
