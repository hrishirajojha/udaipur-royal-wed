import asyncio, sys, os
from playwright.async_api import async_playwright
W, H, SECS, TAG = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
URL = os.environ.get("U") or open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0] + "/"
OUT = "/app/frontend/public/qa/sharp-sky"; os.makedirs(OUT, exist_ok=True)
JS = """() => { const c = document.querySelector('canvas.sky-fw:not(.fw-smoke)'); if (!c || !document.querySelector('.gate-names')) return [0, 0, -1]; const cr = c.getBoundingClientRect(); const sx = c.width / cr.width, sy = c.height / cr.height; const g = c.getContext('2d');
 const q = s => (document.querySelector('.invite ' + s) || document.querySelector(s)).getBoundingClientRect();
 const cnt = r => { const x = Math.max(0, Math.round((r.left - cr.left) * sx)), y = Math.max(0, Math.round((r.top - cr.top) * sy)), w = Math.round(r.width * sx), h = Math.round(r.height * sy); if (w < 1 || h < 1) return 0; const d = g.getImageData(x, y, w, h).data; let k = 0; for (let i = 0; i < d.length; i += 4) if ((d[i] + d[i+1] + d[i+2]) * d[i+3] / 255 > 240) k++; return k };
 const all = g.getImageData(0, 0, c.width, c.height).data; let t = 0; for (let i = 0; i < all.length; i += 64) if ((all[i] + all[i+1] + all[i+2]) * all[i+3] / 255 > 240) t++;
 return [cnt(q('.gate-names')), cnt(q('.dates-line')), t] }"""
INFO = """() => { const r = e => { const b = e.getBoundingClientRect(); return [e.className, e.width + 'x' + e.height, Math.round(b.top) + ',' + Math.round(b.left) + ' ' + Math.round(b.width) + 'x' + Math.round(b.height), getComputedStyle(e).filter] };
 return { sky: document.querySelector('.sky-plate').currentSrc, canvases: [...document.querySelectorAll('#boot-sky canvas, .opening-sky canvas')].map(r), dpr: devicePixelRatio } }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        await ctx.add_init_script("try{localStorage.setItem('vt-intro-seen','1')}catch(e){}")
        pg = await ctx.new_page(); errs = []
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
        await pg.goto(URL, wait_until="load"); await pg.wait_for_timeout(2500)
        print(await pg.evaluate(INFO))
        n = names = pill = active = 0; best = 0; t0 = asyncio.get_event_loop().time()
        while asyncio.get_event_loop().time() - t0 < SECS:
            a, d, t = await pg.evaluate(JS)
            if t < 0: await pg.wait_for_timeout(100); continue
            n += 1; active += t > 0; names += a > 0; pill += d > 0
            if t > best and n > 8: best = t; await pg.screenshot(path=f"{OUT}/{TAG}-{W}-burst.png")
            await pg.wait_for_timeout(250)
        print(W, H, TAG, {"samples": n, "fireworks on screen": active, "names(spark)": names, "pill(spark)": pill, "errors": errs[:3]})
        await b.close()
asyncio.run(main())
