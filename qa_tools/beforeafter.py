import asyncio, io, os, json
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
ROOT = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
OLD = """html,body{background:#0f5e5a!important}.invitation{background:transparent!important}.chapters{background:none!important}.journey{background:none!important}
#boot-track{top:0!important}.sky-stack{top:0!important;height:100svh!important;background:none!important}#boot-sky,.opening-sky{top:0!important}"""
async def shots(b, mob, old):
    w, h = (390, 844) if mob else (1470, 800)
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob, reduced_motion="reduce")
    pg = await ctx.new_page(); await pg.goto(ROOT, wait_until="load"); await pg.wait_for_timeout(3500)
    for _ in range(3):
        await pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)"); await pg.wait_for_timeout(1500)
    await pg.evaluate("window.scrollTo(0, 0)"); await pg.wait_for_timeout(800)
    if old:
        await pg.add_style_tag(content=OLD)
        await pg.evaluate("(() => { const i = document.querySelector('.invite'); i.style.background = i.style.background.replace('rgb(11, 18, 48)', '#0f5e5a'); })()")
        await pg.wait_for_timeout(400)
    L = await pg.evaluate("""(() => { const inv = document.querySelector('.invitation'); const ch = [...document.querySelectorAll('.chapter')];
      const top = e => Math.round(e.getBoundingClientRect().top + scrollY);
      return { inv: top(inv), invEnd: top(inv) + inv.offsetHeight, ch: ch.map(top), fin: top(document.querySelector('.finale')), H: document.documentElement.scrollHeight }; })()""")
    pts = {"top": 0, "inv-start": L["inv"] - h // 2, "inv-mid": L["inv"] + 300, "inv-end": L["invEnd"] - h // 2, "fin": L["fin"] - h // 2, "foot": L["H"] - h, **{f"ch{i}": c - h // 2 for i, c in enumerate(L["ch"])}, "ch-end": L["fin"] - h // 3}
    out = {}
    for k, y in pts.items():
        await pg.evaluate(f"window.scrollTo(0,{y})"); await pg.wait_for_timeout(900)
        r = await pg.evaluate("(() => { const n = document.querySelector('.gate-names'); const r = n && n.getBoundingClientRect(); return r ? [Math.round(r.top), Math.round(r.left), Math.round(r.height)] : null })()")
        out[k] = (np.asarray(Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")).astype(int), r)
    await ctx.close()
    return out
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for mob in (False, True):
            a = await shots(b, mob, True); n = await shots(b, mob, False)
            for k in a:
                d = np.abs(a[k][0] - n[k][0]).mean(-1)
                print("mobile" if mob else "desktop", k, "meanDiff", round(d.mean(), 2), "px>24", int((d > 24).sum()), "names", a[k][1], n[k][1])
                if k in ("inv-mid", "ch0") and mob:
                    Image.fromarray(np.concatenate([a[k][0], n[k][0]], 1).astype("uint8")).save(f"out_v7/ba-{'m' if mob else 'd'}-{k}.png")
        await b.close()
asyncio.run(main())
