# Find reception elements whose box edges align with the seam at page x~1041 / y~363
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        page = await (await b.new_context(viewport={"width": 1470, "height": 800})).new_page()
        await page.goto("https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya#reception", wait_until="load"); await page.wait_for_timeout(7000)
        r = await page.evaluate("""() => { const out=[]; document.querySelectorAll('[data-testid=chapter-reception] *').forEach(e => { const r=e.getBoundingClientRect(); if (r.width<5||r.height<5) return; const src=(e.getAttribute("src")||""); const hit=(e.tagName==="IMG" && !src.startsWith("data:")) || e.tagName==="CANVAS" || /palace|recep|hill|lake/i.test(String(e.className&&(e.className.baseVal??e.className))); if(hit){const cs=getComputedStyle(e); out.push({tag:e.tagName, cls:String(e.className&&(e.className.baseVal??e.className)).slice(0,60), src:(e.getAttribute('src')||'').slice(0,40), r:[r.left,r.top,r.right,r.bottom].map(Math.round), mask:(cs.maskImage||cs.webkitMaskImage||'').slice(0,80), filter:cs.filter.slice(0,40)})}}); return out; }""")
        for x in r: print(x)
        await b.close()
asyncio.run(main())
