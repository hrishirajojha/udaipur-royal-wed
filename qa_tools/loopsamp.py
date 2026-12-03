import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True); pg = await ctx.new_page()
        await pg.goto("http://localhost:3010/?guest=Priya", wait_until="load"); await pg.wait_for_timeout(3000)
        for y in (0, 1200, 2400, 5800, 8000, 10200, 12300, 14400, 16000):
            await pg.evaluate(f"window.scrollTo(0,{y})"); await pg.wait_for_timeout(1500)
            l = json.loads(await pg.evaluate("JSON.stringify(window.__invite.loops())")); print(y, l["loops"], l["canvases"], l["tasks"], l["engines"])
        await b.close()
asyncio.run(main())
