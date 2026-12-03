import asyncio, sys, os
from playwright.async_api import async_playwright
W, H, SECS = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 60
OUT = "/tmp/r10b"; os.makedirs(OUT, exist_ok=True)
JS = """() => { const c = document.querySelector('canvas.sky-fw'); if (!c || !document.querySelector('.gate-names') || !document.querySelector('.dates-line')) return [0, 0, -1]; const cr = c.getBoundingClientRect(); const sx = c.width / cr.width, sy = c.height / cr.height; const g = c.getContext('2d');
 const q = s => { const el = document.querySelector('.invite ' + s) || document.querySelector(s); return el.getBoundingClientRect() };
 const cnt = r => { const x = Math.max(0, Math.round((r.left - cr.left) * sx)), y = Math.max(0, Math.round((r.top - cr.top) * sy)), w = Math.round(r.width * sx), h = Math.round(r.height * sy); const d = g.getImageData(x, y, w, h).data; let k = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 30) k++; return k };
 const all = g.getImageData(0, 0, c.width, c.height).data; let t = 0; for (let i = 3; i < all.length; i += 64) if (all[i] > 30) t++;
 const pl = document.querySelector('[data-testid=now-playing] .np-pill') || document.querySelector('.np-pill'); const tot = cnt(cr); const pp = pl ? cnt(pl.getBoundingClientRect()) : 0; window.__vis = window.__vis || [0, 0]; window.__vis[0] += tot; window.__vis[1] += pp; return [cnt(q('.gate-names')), cnt(q('.dates-line')), t] }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": W, "height": H}, )
        pg = await ctx.new_page()
        await pg.goto("https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/", wait_until="load")
        print("mount opts", await pg.evaluate("window.__bootSky && [window.__bootSky.fwMinY, !!window.__bootSky.engine, window.__bootSky.lite]"))
        n = names = pill = active = 0; worst = 0; t0 = asyncio.get_event_loop().time()
        while asyncio.get_event_loop().time() - t0 < SECS:
            a, d, t = await pg.evaluate(JS)
            if t < 0: await pg.wait_for_timeout(100); continue
            n += 1; active += t > 0; names += a > 0; pill += d > 0
            if a + d > worst: worst = a + d; await pg.screenshot(path=f"{OUT}/worst-{W}.jpg", quality=70)
            if n in (40, 90, 140): await pg.screenshot(path=f"{OUT}/first-{W}-{n}.jpg", quality=72)
            await pg.wait_for_timeout(120)
        v = await pg.evaluate("window.__vis"); print("burst px behind player pill %", round(100 * v[1] / max(1, v[0]), 1), "player", await pg.evaluate("(() => { const e = document.querySelector('.np-pill'); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), Math.round(r.left), Math.round(r.right)] })()")); print(W, H, {"samples": n, "with fireworks on screen": active, "names lit": names, "pill lit": pill, "worst px": worst})
        await b.close()
asyncio.run(main())
