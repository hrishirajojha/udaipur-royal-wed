import asyncio, json, sys
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000/?guest=Priya"
JS = """(() => {
  const out = [];
  const row = (e, d) => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
    out.push({ d, tag: e.tagName, cls: String(e.className).slice(0, 50), top: Math.round(r.top + scrollY), h: Math.round(r.height), bg: cs.backgroundColor, img: cs.backgroundImage.slice(0, 40), pos: cs.position, z: cs.zIndex }); };
  for (const e of document.body.children) { row(e, 0); }
  const inv = document.querySelector('.invite');
  if (inv) for (const e of inv.children) { row(e, 1); if (e.tagName === 'MAIN' || e.classList.contains('below')) for (const c of e.children) row(c, 2); }
  return { H: document.documentElement.scrollHeight, html: getComputedStyle(document.documentElement).backgroundColor, body: getComputedStyle(document.body).backgroundColor, out };
})()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        pg = await b.new_page(viewport={"width": 1470, "height": 800})
        await pg.goto(ROOT, wait_until="load"); await pg.wait_for_timeout(4000)
        await pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); await pg.wait_for_timeout(2500)
        await pg.evaluate("window.scrollTo(0, 0)"); await pg.wait_for_timeout(1000)
        r = await pg.evaluate(JS)
        print(r["H"], r["html"], r["body"])
        for o in r["out"]: print("  " * o["d"], o["tag"], o["cls"], o["top"], o["h"], o["bg"], o["img"], o["pos"], o["z"])
        await b.close()
asyncio.run(main())
