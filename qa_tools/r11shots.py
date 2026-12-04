import asyncio, os, sys
from playwright.async_api import async_playwright
R = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/"
OUT = "/tmp/r11"; os.makedirs(OUT, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h, ph in ((390, 844, True), (1470, 800, False)):
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=ph, has_touch=ph, device_scale_factor=2 if ph else 1)
            fonts = []
            pg = await ctx.new_page()
            pg.on("response", lambda r: fonts.append((r.url.split('/')[-1], r.headers.get('content-length'))) if r.url.endswith('.woff2') or 'fonts.g' in r.url else None)
            await pg.goto(R + "?guest=Priya", wait_until="load"); await pg.wait_for_timeout(5000)
            await pg.screenshot(path=f"{OUT}/{w}-header.jpg", quality=78)
            await pg.click("[data-testid=now-playing] button[aria-label*='Play' i], [data-testid=now-playing-toggle]"); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"{OUT}/{w}-player.jpg", quality=78)
            await pg.evaluate("window.scrollBy(0, innerHeight * 0.6)"); await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f"{OUT}/{w}-player-row.jpg", quality=78)
            if not ph: await pg.evaluate("window.__invite.mountChapters && window.__invite.mountChapters()"); await pg.wait_for_timeout(1500)
            await pg.evaluate("document.querySelector('[data-testid=event-cards]').scrollIntoView({block: 'center'})"); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"{OUT}/{w}-celebrations.jpg", quality=78)
            await pg.evaluate("location.hash = '#sangeet'"); await pg.wait_for_timeout(2500)
            if not ph: await pg.mouse.wheel(0, 500); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"{OUT}/{w}-sangeet.jpg", quality=78)
            await pg.evaluate("location.hash = '#wedding'"); await pg.wait_for_timeout(2500)
            if not ph: await pg.mouse.wheel(0, 500); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"{OUT}/{w}-wedding.jpg", quality=78)
            await pg.evaluate("document.querySelector('[data-testid=finale]').scrollIntoView()"); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"{OUT}/{w}-finale.jpg", quality=78)
            await pg.fill("[data-testid=wish-input]", "Wishing you a lifetime of laughter & chai"); await pg.click("[data-testid=release-lantern-button]")
            await pg.wait_for_selector("[data-testid=share-download-button]:not([disabled])", timeout=20000); await pg.wait_for_timeout(1800)
            await pg.screenshot(path=f"{OUT}/{w}-finale-released.jpg", quality=78)
            await pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"{OUT}/{w}-footer.jpg", quality=78)
            print(w, "fonts", sorted(set(fonts)))
            await ctx.close()
        await b.close()
asyncio.run(main())
