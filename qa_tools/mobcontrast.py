import asyncio, io, json, os, sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
URL = os.environ.get("U", "http://localhost:3010/")
OUT = os.environ.get("OUT", "/app/frontend/public/qa/mobile-audit")
W, H = int(sys.argv[1]), int(sys.argv[2])
JS = r"""() => { const out = []; const txt = e => [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
  for (const e of document.querySelectorAll('body *')) { const t = txt(e); if (t.length < 3) continue; const r = e.getBoundingClientRect(); if (r.width < 4 || r.height < 4 || r.top < 0 || r.bottom > innerHeight || r.left < 0 || r.right > innerWidth) continue;
    let n = e, hidden = false, op = 1; while (n && n.nodeType === 1) { const s = getComputedStyle(n); if (s.display === 'none' || s.visibility === 'hidden') { hidden = true; break } op *= +s.opacity; n = n.parentElement } if (hidden || op < .05) continue;
    const s = getComputedStyle(e); const c = s.color.match(/[\d.]+/g).map(Number);
    out.push({ t: t.slice(0, 40), x: r.left, y: r.top, w: r.width, h: r.height, fs: parseFloat(s.fontSize), fw: +s.fontWeight, c: c.slice(0, 3), a: (c[3] === undefined ? 1 : c[3]) * op, shadow: s.textShadow !== 'none' }) } return out }"""

def lum(c):
    c = np.asarray(c, float) / 255; c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return c @ np.array([.2126, .7152, .0722])

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=1, is_mobile=True, has_touch=True)
        await ctx.add_init_script("try{localStorage.setItem('vt-intro-seen','1')}catch(e){}")
        pg = await ctx.new_page(); await pg.goto(URL, wait_until="load"); await pg.wait_for_timeout(2500)
        total = await pg.evaluate("document.documentElement.scrollHeight"); y = 0; seen = {}; low = []
        while y < total:
            await pg.evaluate(f"scrollTo(0,{y})"); await pg.wait_for_timeout(500)
            img = np.asarray(Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")).astype(float)
            for e in await pg.evaluate(JS):
                key = e["t"]
                if key in seen: continue
                x0, y0, x1, y1 = int(e["x"]), int(e["y"]), int(e["x"] + e["w"]), int(e["y"] + e["h"])
                reg = img[y0:y1, x0:x1].reshape(-1, 3)
                if len(reg) < 20: continue
                d = np.abs(reg - np.array(e["c"])).sum(1); bg = reg[d > 90]
                if len(bg) < 10: continue
                Lt = lum(e["c"]); Lb = lum(bg)
                rat = (np.maximum(Lt, Lb) + .05) / (np.minimum(Lt, Lb) + .05)
                med, p10 = float(np.median(rat)), float(np.percentile(rat, 10))
                large = e["fs"] >= 24 or (e["fs"] >= 18.66 and e["fw"] >= 700); need = 3 if large else 4.5
                seen[key] = round(med, 2)
                if med < need or (e["a"] < .99 and med < need + 1): low.append({"text": e["t"], "scrollY": y, "fs": e["fs"], "median_ratio": round(med, 2), "p10_ratio": round(p10, 2), "need": need, "alpha": round(e["a"], 2), "shadow": e["shadow"]})
            y += int(H * .9)
        r = {"viewport": f"{W}x{H}", "texts_checked": len(seen), "below_threshold": low}
        json.dump(r, open(f"{OUT}/contrast-{W}x{H}.json", "w"), indent=1); print(json.dumps(r)[:3500])
        await b.close()
asyncio.run(main())
