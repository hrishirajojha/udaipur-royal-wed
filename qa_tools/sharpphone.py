import asyncio
from playwright.async_api import async_playwright
URL = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0] + "/"
async def run(p, first):
    b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    if not first: await ctx.add_init_script("try{localStorage.setItem('vt-intro-seen','1')}catch(e){}")
    pg = await ctx.new_page(); reqs = []
    pg.on("request", lambda r: reqs.append(r.url))
    await pg.goto(URL, wait_until="load")
    if first:
        await pg.wait_for_timeout(2500); await pg.mouse.click(195, 420)
    await pg.wait_for_timeout(9000)
    st = await pg.evaluate("""() => new Promise(res => { let n = 0; const o = window.requestAnimationFrame; window.requestAnimationFrame = f => { n++; return o(f) };
      setTimeout(() => res({ canvas: document.querySelectorAll('canvas').length, rafCallsIn1s: n, sky: (document.querySelector('.sky-plate') || {}).currentSrc }), 1000) })""")
    print("first" if first else "return", st, "@2x reqs", [u for u in reqs if "@2x" in u], "fireworks.js", any("fireworks.js" in u for u in reqs))
    await b.close()
async def main():
    async with async_playwright() as p:
        await run(p, True); await run(p, False)
asyncio.run(main())
