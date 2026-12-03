import asyncio, sys, os
from playwright.async_api import async_playwright
W, H, N = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
TAG = sys.argv[4] if len(sys.argv) > 4 else "x"
OUT = "/tmp/r10c"; os.makedirs(OUT, exist_ok=True)
JS = """() => { const out = {};
 for (const [k, sel] of [['spark', 'canvas.sky-fw:not(.fw-smoke)'], ['smoke', 'canvas.fw-smoke'], ['tap', 'canvas.sky-fw-tap']]) { const c = document.querySelector(sel); if (!c || !document.querySelector('.gate-names') || !document.querySelector('.dates-line')) return null; const cr = c.getBoundingClientRect(); const sx = c.width / cr.width, sy = c.height / cr.height; const g = c.getContext('2d');
  const cnt = s => { const el = document.querySelector('.invite ' + s) || document.querySelector(s); const r = el.getBoundingClientRect(); const L = Math.max(r.left, cr.left), T = Math.max(r.top, cr.top), Rr = Math.min(r.right, cr.right), Bt = Math.min(r.bottom, cr.bottom); if (Rr <= L || Bt <= T) return 0; const x = Math.round((L - cr.left) * sx), y = Math.round((T - cr.top) * sy), w = Math.max(1, Math.round((Rr - L) * sx)), h = Math.max(1, Math.round((Bt - T) * sy)); const d = g.getImageData(x, y, w, h).data; let n = 0; for (let i = 0; i < d.length; i += 4) if ((d[i] + d[i+1] + d[i+2]) * d[i+3] / 255 > 240) n++; return n };
  out[k] = [cnt('.gate-names'), cnt('.dates-line')] } return out }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        pg = await b.new_page(viewport={"width": W, "height": H})
        await pg.goto("https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/", wait_until="load"); await pg.wait_for_timeout(1000)
        n = 0; res = {"names(spark)": 0, "pill(spark)": 0, "names(smoke)": 0, "pill(smoke)": 0, "names(tap)": 0, "pill(tap)": 0}; worst = 0
        while n < N:
            r = await pg.evaluate(JS)
            if r is None: await pg.wait_for_timeout(250); continue
            n += 1
            res["names(spark)"] += r['spark'][0] > 0; res["pill(spark)"] += r['spark'][1] > 0; res["names(smoke)"] += r['smoke'][0] > 0; res["pill(smoke)"] += r['smoke'][1] > 0; res["names(tap)"] += r['tap'][0] > 0; res["pill(tap)"] += r['tap'][1] > 0
            s = r['spark'][0] + r['spark'][1]
            if s > worst: worst = s; await pg.screenshot(path=f"{OUT}/worst-{W}-{TAG}.jpg", quality=70)
            await pg.wait_for_timeout(250)
        print(W, H, TAG, "samples", n, res, "worst spark px", worst, "canvas", await pg.evaluate("(() => { const c = document.querySelector('canvas.sky-fw:not(.fw-smoke)').getBoundingClientRect(); const d = (document.querySelector('.invite .dates-line') || document.querySelector('.dates-line')).getBoundingClientRect(); return {fwTop: Math.round(c.top), pillBottom: Math.round(d.bottom)} })()"))
        await b.close()
asyncio.run(main())
