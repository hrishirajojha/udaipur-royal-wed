import asyncio, json, sys
from playwright.async_api import async_playwright
ROOT = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
JS = """[...document.querySelectorAll('canvas')].map(c => { const r = c.getBoundingClientRect(); const cs = getComputedStyle(c);
  return { cls: c.className, parent: c.parentElement.className || c.parentElement.id || c.parentElement.tagName, pos: cs.position, css: [Math.round(r.width), Math.round(r.height)], backing: [c.width, c.height],
    aspectOk: c.width ? Math.abs((c.width / c.height) - (r.width / r.height)) < 0.02 : null, filter: cs.filter, transform: cs.transform, top: Math.round(r.top) }; })"""
async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for key, (w, h), mob in [("desktop", (1470, 800), False), ("mobile", (390, 844), True)]:
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
            page = await ctx.new_page()
            await page.goto(ROOT, wait_until="commit")
            await page.wait_for_function("document.querySelector('#boot-sky canvas')", polling=20)
            await page.wait_for_timeout(300)
            out[key + "-pre-react"] = {"react": await page.evaluate("!!window.__invite"), "canvases": await page.evaluate(JS)}
            await page.wait_for_function("window.__invite", timeout=20000)
            await page.wait_for_timeout(2500)
            out[key + "-top"] = await page.evaluate(JS)
            end = (await page.evaluate("window.__invite.layout().height"))
            await page.evaluate(f"window.scrollTo(0, {round(end*0.25)})"); await page.wait_for_timeout(800)
            out[key + "-25"] = await page.evaluate(JS)
            await ctx.close()
        await b.close()
    print(json.dumps(out, indent=0))
asyncio.run(main())
