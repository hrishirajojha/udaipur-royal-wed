import asyncio
from playwright.async_api import async_playwright
U = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        pg = await b.new_page(viewport={"width": 1470, "height": 800})
        await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(2500)
        await pg.evaluate("window.__invite.mountChapters()"); await pg.wait_for_timeout(1500)
        y = await pg.evaluate("(window.__invite.chapterPins || window.__invite.pins)().wedding.start")
        await pg.evaluate(f"window.scrollTo(0, {y} - 300)"); await pg.wait_for_timeout(1200)
        await pg.evaluate(f"window.scrollTo(0, {y} + 10)"); await pg.wait_for_timeout(900)
        await pg.screenshot(path="/tmp/qa-wed/wedding-1470x800-pigeons-lift.jpg", quality=80, type="jpeg")
        print(await pg.evaluate("[...document.querySelectorAll('.bd-pigeons .bd-bird')].map(e => [Math.round(e.getBoundingClientRect().left), Math.round(e.getBoundingClientRect().top), getComputedStyle(e).opacity.slice(0,4), getComputedStyle(e, '::before').backgroundPosition])"))
        await b.close()
asyncio.run(main())
