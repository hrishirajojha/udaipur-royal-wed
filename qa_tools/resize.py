import asyncio, json
from playwright.async_api import async_playwright
from qa import BASE, EXE, TMP, new_page, ready, go


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EXE, args=["--force-color-profile=srgb"])
        out = []
        for (w0, h0), (w1, h1) in [((1440, 900), (390, 844)), ((390, 844), (1440, 900)), ((1440, 900), (1280, 800))]:
            ctx, page = await new_page(b, w0, h0)
            await ready(page)
            await page.evaluate("window.__invite.open()")
            await page.wait_for_timeout(600)
            await go(page, 0.45, 800)
            st = lambda: page.evaluate("({set: __invite.plateSet(), p: +__invite.progress().toFixed(4), plate: __invite.activePlate(), src: (document.querySelector('.plate-2 img')||{}).currentSrc, p2vis: getComputedStyle(document.querySelector('.plate-2')).visibility})")
            rec = {"from": f"{w0}x{h0}", "to": f"{w1}x{h1}", "before": await st()}
            await page.set_viewport_size({"width": w1, "height": h1})
            frames = []
            for i in range(8):
                await page.wait_for_timeout(150)
                frames.append(await st())
            rec["during"] = frames
            await page.screenshot(path=f"{TMP}/resize_{w0}_to_{w1}.png")
            await page.set_viewport_size({"width": w0, "height": h0})
            await page.wait_for_timeout(1500)
            rec["back"] = await st()
            await page.screenshot(path=f"{TMP}/resize_{w0}_back.png")
            rec["errors"] = page.errors
            out.append(rec)
            await ctx.close()
        await b.close()
        print(json.dumps(out, indent=1))
        json.dump(out, open(f"{TMP}/resize.json", "w"), indent=1)

asyncio.run(main())
