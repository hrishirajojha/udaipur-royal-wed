import asyncio, io, sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
R = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/"
def lum(c):
    c = np.asarray(c, float) / 255; c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
def hexrgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
async def shot(pg): return np.asarray(Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")).astype(float)
async def measure(pg, sel, stops, hide):
    r = await pg.evaluate(f"(() => {{ const b = document.querySelector('{sel}').getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom].map(Math.round) }})()")
    A = await shot(pg)
    await pg.evaluate(f"document.querySelectorAll('{hide}').forEach(e => e.style.visibility = 'hidden')"); await pg.wait_for_timeout(150)
    B = await shot(pg)
    await pg.evaluate(f"document.querySelectorAll('{hide}').forEach(e => e.style.visibility = '')")
    x0, y0, x1, y1 = max(0, r[0]), max(0, r[1]), min(A.shape[1], r[2]), min(A.shape[0], r[3])
    a, b = A[y0:y1, x0:x1], B[y0:y1, x0:x1]
    ink = np.abs(a - b).sum(-1) > 90
    xs = np.broadcast_to(np.linspace(0, 1, x1 - x0)[None, :], ink.shape)
    s0, s1 = hexrgb(stops[0]), hexrgb(stops[-1]); fg = s0[None, None] * (1 - xs[..., None]) + s1[None, None] * xs[..., None]
    cr = (np.maximum(lum(fg), lum(b)) + 0.05) / (np.minimum(lum(fg), lum(b)) + 0.05)
    v = cr[ink]
    return {"ink px": int(ink.sum()), "worst": round(float(v.min()), 2), "p1": round(float(np.percentile(v, 1)), 2), "median": round(float(np.median(v)), 2), "darkest bg": [int(t) for t in b[ink][np.argmin(lum(b[ink]))]]}
async def pill(pg):
    await pg.evaluate("document.querySelectorAll('[data-testid=footer-chapters] a').forEach(a => a.style.color = 'transparent')"); await pg.wait_for_timeout(100)
    r = await pg.evaluate("(() => { const b = document.querySelector('[data-testid=footer-chapters-haldi]').getBoundingClientRect(); return [b.left + 10, b.top + 8, b.right - 10, b.bottom - 8].map(Math.round) })()")
    B = await shot(pg); await pg.evaluate("document.querySelectorAll('[data-testid=footer-chapters] a').forEach(a => a.style.color = '')")
    bg = B[r[1]:r[3], r[0]:r[2]].reshape(-1, 3); Lb = lum(bg); fg = lum(hexrgb("#3a1f4f"))
    return {"pill bg darkest": [int(t) for t in bg[np.argmin(Lb)]], "worst": round(float((Lb.min() + 0.05) / (fg + 0.05)), 2), "median": round(float((np.median(Lb) + 0.05) / (fg + 0.05)), 2)}
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h, ph in [tuple(map(int, a.split("x"))) + (int(a.split("x")[0]) < 700,) for a in sys.argv[1:]]:
            pg = await (await br.new_context(viewport={"width": w, "height": h}, is_mobile=ph, has_touch=ph)).new_page()
            await pg.goto(R, wait_until="load"); await pg.wait_for_timeout(3000)
            if not ph: await pg.evaluate("window.__invite.mountChapters && window.__invite.mountChapters()"); await pg.wait_for_timeout(1500)
            await pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); await pg.wait_for_timeout(3500)
            if not ph: await pg.evaluate("window.__invite.finaleFx && window.__invite.finaleFx('pause')")
            await pg.screenshot(path=f"/tmp/r10b/footer-{w}.jpg", quality=80)
            out = {"closing": await measure(pg, "[data-testid=closing-line]", ["#3a1f4f", "#5a1c38"], "[data-testid=closing-line]"),
                   "brand": await measure(pg, ".made-with .mw-brand", ["#3a1f4f"], ".made-with .mw-brand"),
                   "cta": await measure(pg, ".made-with .mw-cta", ["#3a1f4f"], ".made-with .mw-cta"),
                   "pill": await pill(pg)}
            for k, v in out.items(): print(w, k, v)
        await br.close()
asyncio.run(main())
