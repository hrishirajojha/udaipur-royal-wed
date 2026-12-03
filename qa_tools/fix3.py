import asyncio, io
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
U = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
def lum(c):
    c = np.asarray(c, float) / 255; c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h in ((320, 640), (360, 740), (390, 844)):
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True); pg = await ctx.new_page()
            await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(2000)
            await pg.evaluate("window.__invite.mountChapters()"); await pg.wait_for_timeout(1200)
            await pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); await pg.wait_for_timeout(2500)
            await pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); await pg.wait_for_timeout(1500)
            r = await pg.evaluate("""(() => { const b = s => { const r = document.querySelector(s).getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)] };
              const a = b('[data-testid=footer-emergent-link]'), l = b('[data-testid=closing-line]'), m = b('[data-testid=player-mini-button]');
              const hit = (x, y) => !(x[2] <= y[0] || y[2] <= x[0] || x[3] <= y[1] || y[3] <= x[1]);
              return { link: a, line: l, vinyl: m, overlapLink: hit(a, m), overlapLine: hit(l, m), gap: m[1] - a[3], html: getComputedStyle(document.documentElement).backgroundColor }; })()""")
            print(f"{w}x{h}", r)
            await pg.screenshot(path=f"/tmp/qa-fin/ours-{w}x{h}-footer-clear.jpg", quality=80, type="jpeg")
            await ctx.close()
        for w, h in ((1470, 800), (1920, 1080)):
            pg = await b.new_page(viewport={"width": w, "height": h})
            await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(2000)
            await pg.evaluate("window.__invite.mountChapters()"); await pg.wait_for_timeout(1200)
            y = await pg.evaluate("(window.__invite.chapterPins || window.__invite.pins)().wedding.start")
            await pg.evaluate(f"window.scrollTo(0, {y} - 300)"); await pg.wait_for_timeout(1000)
            await pg.evaluate(f"window.scrollTo(0, {y} + 30)"); await pg.wait_for_timeout(3000)
            png = await pg.screenshot(); await pg.screenshot(path=f"/tmp/qa-wed/wedding-{w}x{h}-canopy-fade.jpg", quality=80, type="jpeg")
            info = await pg.evaluate("""(() => { const e = [...document.querySelectorAll('.ch-wedding .ch-copy *')].find(x => /DRESS|Dress/.test(x.textContent) && x.children.length <= 2); const r = e.getBoundingClientRect(); const c = document.querySelector('.ch-wedding .bd-canopy').getBoundingClientRect();
              return { r: [r.left, r.top, r.right, r.bottom].map(Math.round), color: getComputedStyle(e).color, canopyBottom: Math.round(c.bottom) }; })()""")
            a = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(float)
            x0, y0, x1, y1 = info["r"]
            band = np.concatenate([a[max(0, y0 - 6):y0, x0:x1].reshape(-1, 3), a[y1:y1 + 6, x0:x1].reshape(-1, 3)])
            bg = band[np.argsort(band.sum(1))[-max(1, len(band) // 10):]].mean(0)
            col = [int(v) for v in info["color"][info["color"].index("(") + 1:-1].split(",")[:3]]
            L1, L2 = lum(col), lum(bg); cr = (max(L1, L2) + 0.05) / (min(L1, L2) + 0.05)
            rows = a[:, :, :].mean(1); jump = np.abs(np.diff(rows.sum(1)))[int(h * 0.15):int(h * 0.4)]
            print(f"{w}x{h}", info, "brightest bg near dress code", bg.round(), "contrast", round(cr, 2), "max row step 15-40%", round(jump.max(), 1))
            await pg.close()
        await b.close()
asyncio.run(main())
