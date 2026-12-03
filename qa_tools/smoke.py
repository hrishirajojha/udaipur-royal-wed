import asyncio, json, sys
from playwright.async_api import async_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        page = await (await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)).new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append((str(e) + " | " + (e.stack or ""))[:900]))
        page.on("console", lambda m: m.type == "error" and errs.append(m.text[:300]))
        await page.goto(URL, wait_until="load"); await page.wait_for_timeout(4000)
        print(json.dumps({"errs": errs, "invite": await page.evaluate("!!window.__invite"), "cue": await page.evaluate("!!document.querySelector('[data-testid=scroll-cue]')"), "chapters": await page.evaluate("document.querySelectorAll('.chapter').length"), "h": await page.evaluate("document.body.scrollHeight")}))
        await b.close()
asyncio.run(main())
