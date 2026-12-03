import asyncio, base64, json, os
from playwright.async_api import async_playwright
R = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com"
OUT = "/tmp/r9"; os.makedirs(OUT, exist_ok=True)
NAME40 = "Alexandria Montgomery-Wellington Smythes"
WISH80 = ("<img src=x onerror=alert(1)> May your days overflow with laughter, love & chai")[:80]
async def card(pg, tag):
    await pg.evaluate("document.querySelector('[data-testid=finale]').scrollIntoView()"); await pg.wait_for_timeout(500)
    data = await pg.evaluate("""async () => { const i = document.querySelector('[data-testid=share-card-image]') || null; const c = document.querySelector('[data-testid=share-card-canvas]');
      if (c) return c.toDataURL('image/jpeg', 0.85); const b = await (await fetch(i.src)).blob(); return await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(b) }) }""")
    open(f"{OUT}/card-{tag}.jpg", "wb").write(base64.b64decode(data.split(",")[1]))
async def release(pg, wish):
    await pg.evaluate("document.querySelector('[data-testid=finale]').scrollIntoView()"); await pg.wait_for_timeout(800)
    await pg.fill("[data-testid=wish-input]", wish); await pg.click("[data-testid=release-lantern-button]")
    await pg.wait_for_selector("[data-testid=share-download-button]:not([disabled])", timeout=20000); await pg.wait_for_timeout(1500)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        dialogs = []
        for tag, q, wish in (("priya-short", "?guest=Priya", "Many happy years"), ("long-name-80", "?guest=" + NAME40.replace(" ", "%20"), WISH80), ("no-guest", "", "Love you both")):
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True); pg = await ctx.new_page()
            pg.on("dialog", lambda d: (dialogs.append(d.message), asyncio.ensure_future(d.dismiss())))
            await pg.goto(R + "/" + q, wait_until="load"); await pg.wait_for_timeout(2500)
            await release(pg, wish); await card(pg, tag)
            print(tag, "canvases", await pg.evaluate("document.querySelectorAll('canvas').length"), "alt", (await pg.evaluate("document.querySelector('[data-testid=share-card-image]').alt"))[:120])
            if tag == "priya-short":
                await pg.reload(wait_until="load"); await pg.wait_for_timeout(3000)
                await pg.evaluate("document.querySelector('[data-testid=finale]').scrollIntoView()"); await pg.wait_for_timeout(2500)
                await card(pg, "priya-reloaded"); print("reloaded state", await pg.evaluate("JSON.stringify(window.__invite.finaleState())"))
            await ctx.close()
        print("dialogs (XSS check)", dialogs)
        # desktop keepsake (canvas path)
        ctx = await b.new_context(viewport={"width": 1470, "height": 800}); pg = await ctx.new_page()
        await pg.goto(R + "/?guest=Priya", wait_until="load"); await pg.wait_for_timeout(3000); await pg.evaluate("window.__invite.mountChapters()"); await pg.wait_for_timeout(1500)
        await pg.evaluate("window.__invite.skip && window.__invite.skip()")
        await release(pg, "Many happy years"); await pg.wait_for_timeout(4000); await card(pg, "desktop-priya")
        await ctx.close(); await b.close()
asyncio.run(main())
