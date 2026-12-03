import asyncio, io, json, os
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
U = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com") + "/?guest=Priya"
Q = "/tmp/qa-final2"; os.makedirs(Q, exist_ok=True)
BAD = {"teal": (15, 94, 90), "body": (11, 18, 48)}
def scan(png):
    a = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)[-80:]
    out = {}
    for k, c in BAD.items():
        rows = ((np.abs(a - np.array(c)) < 9).all(-1).mean(1) > 0.6)
        out[k] = int(rows.sum())
    return out
async def drag(cdp, y0, y1):
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 200, "y": y0}]})
    for k in range(1, 9):
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": 200, "y": y0 + (y1 - y0) * k / 8}]}); await asyncio.sleep(0.03)
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        if os.environ.get("SKIP1"): pass
        # 1) palace stretch, 4x CPU
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2); pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
        await pg.add_init_script("window.__lt=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>__lt.push([Math.round(e.startTime),Math.round(e.duration),Math.round(scrollY)]))).observe({type:'longtask',buffered:true});window.__fr=0;(function f(){__fr++;requestAnimationFrame(f)})();")
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(4000)
        carpet = await pg.evaluate("window.__invite.layout().carpet || 2800")
        t0 = await pg.evaluate("performance.now()"); f0 = await pg.evaluate("__fr"); samples = []
        while await pg.evaluate("scrollY") < carpet:
            await drag(cdp, 600, 300); await pg.wait_for_timeout(200)
            samples.append([await pg.evaluate("Math.round(scrollY)"), await pg.evaluate("JSON.stringify(window.__invite.loops())")])
        t1 = await pg.evaluate("performance.now()"); f1 = await pg.evaluate("__fr")
        lt = [x for x in await pg.evaluate("__lt") if x[0] > t0]
        print("PALACE fps", round((f1 - f0) / ((t1 - t0) / 1000), 1), "longtasks>50", [x for x in lt if x[1] > 50][:10])
        print("LOOPS", [(y, json.loads(l)["loops"], json.loads(l)["tasks"], json.loads(l).get("engines")) for y, l in samples][::2])
        for frac in (0.25, 0.40):
            await pg.evaluate(f"window.scrollTo(0, {int(carpet * frac)})"); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"{Q}/palace-after-{int(frac*100)}.jpg", quality=78, type="jpeg")
        await ctx.close()
        # 2) lvh: bar shown (844) and hidden (900), plus a mid-scroll toggle
        for H in (844, 900):
            ctx = await b.new_context(viewport={"width": 390, "height": H}, is_mobile=True, has_touch=True); pg = await ctx.new_page()
            await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(2500)
            pins = await pg.evaluate("Object.fromEntries([...document.querySelectorAll('.ch-track')].map(t=>[t.dataset.track,{start:Math.round(t.getBoundingClientRect().top+scrollY)}]))")
            res = []
            for slug, r in pins.items():
                for f in (-0.6, -0.2, 0.05, 0.5, 1.0, 1.4):
                    y = int(r["start"] + f * H)
                    if H == 900 and f == 0.5: await pg.set_viewport_size({"width": 390, "height": 844}); await pg.wait_for_timeout(300); await pg.set_viewport_size({"width": 390, "height": 900})
                    await pg.evaluate(f"window.scrollTo(0,{y})"); await pg.wait_for_timeout(700)
                    s = scan(await pg.screenshot()); res.append((slug, f, s))
                await pg.evaluate(f"window.scrollTo(0,{int(r['start'] + 0.3 * H)})"); await pg.wait_for_timeout(2500)
                if H == 900: await pg.screenshot(path=f"{Q}/lvh-{slug}-390x900.jpg", quality=78, type="jpeg")
            bad = [x for x in res if x[2]["teal"] or x[2]["body"]]
            print("LVH", H, "frames", len(res), "bad", bad[:8])
            await ctx.close()
        # 3) settled car
        for w, h, mob in ((1470, 800, False), (390, 844, True)):
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob); pg = await ctx.new_page()
            await pg.goto(U, wait_until="load"); await pg.wait_for_timeout(2500)
            y = await pg.evaluate("(Object.fromEntries([...document.querySelectorAll('.ch-track')].map(t=>[t.dataset.track,{start:Math.round(t.getBoundingClientRect().top+scrollY)}]))).wedding.start")
            await pg.evaluate(f"window.scrollTo(0,{y}-300)"); await pg.wait_for_timeout(1200); await pg.evaluate(f"window.scrollTo(0,{y}+30)"); await pg.wait_for_timeout(3500)
            print("CAR", w, await pg.evaluate("(() => { const i = document.querySelector('.ch-car'); const r = i.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), innerHeight, i.currentSrc.split('/').slice(-2).join('/')] })()"))
            await pg.screenshot(path=f"{Q}/wedding-car-settled-{w}x{h}.jpg", quality=80, type="jpeg"); await ctx.close()
        await b.close()
asyncio.run(main())
