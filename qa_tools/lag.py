import asyncio, json
from playwright.async_api import async_playwright
from PIL import Image
from qa import EXE, TMP, new_page, ready, go
TEAL=(15,94,90)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EXE, args=["--force-color-profile=srgb"])
        for (w,h) in [(390,844),(1440,900)]:
            ctx, page = await new_page(b, w, h)
            await ready(page)
            await page.evaluate("window.__invite.open()")
            await page.wait_for_timeout(500)
            await go(page, 0.80, 900)
            await page.mouse.move(w//2, h//2)
            await page.mouse.wheel(0, int(h*0.6))
            res=[]
            for i in range(6):
                await page.wait_for_timeout(60)
                path=f"{TMP}/lag_{w}_{i}.png"
                await page.screenshot(path=path)
                info = await page.evaluate("({p: __invite.progress(), tl: document.querySelector('[data-testid=teal-wash]').style.transform, inv: document.querySelector('[data-testid=invitation-block]').getBoundingClientRect().top})")
                im=Image.open(path).convert('RGB'); px=im.load()
                top=int(info['inv'])
                band=[px[x,y] for y in range(max(0,top-40), min(h,top)) for x in range(0,w,4)] if 0<top<h else []
                md=max([max(abs(c[k]-TEAL[k]) for k in range(3)) for c in band], default=None)
                res.append((round(info['p'],3), top, md))
            print(w, res)
            await ctx.close()
        await b.close()
asyncio.run(main())
