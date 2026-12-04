import asyncio, json, os, sys
from playwright.async_api import async_playwright
ROOT = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com")
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ph"
RAF = """(() => { window.__raf = { calls: 0, live: new Set() }; const o = window.requestAnimationFrame.bind(window); const c = window.cancelAnimationFrame.bind(window);
  window.requestAnimationFrame = (f) => { window.__raf.calls++; const id = o((t) => { window.__raf.live.delete(id); f(t); }); window.__raf.live.add(id); return id; };
  window.cancelAnimationFrame = (id) => { window.__raf.live.delete(id); c(id); }; })();"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
        await ctx.add_init_script("try { localStorage.setItem('vt-intro-seen', '1') } catch (e) {}"); await ctx.add_init_script(RAF); pg = await ctx.new_page()
        errs = []; reqs = []
        pg.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERR " + str(e)[:300]))
        pg.on("response", lambda r: reqs.append((r.url.split("?")[0].replace(ROOT, ""), r.headers.get("content-length"), r.request.resource_type)))
        await pg.goto(ROOT + "/?guest=Priya", wait_until="load"); await pg.wait_for_timeout(3000)
        os.makedirs(OUT, exist_ok=True)
        H = await pg.evaluate("document.documentElement.scrollHeight")
        secs = await pg.evaluate("[...document.querySelectorAll('.journey, .invitation, .chapter, .finale')].map(e => [e.className.split(' ').slice(0,2).join('.'), Math.round(e.getBoundingClientRect().top + scrollY)])")
        print("canv", await pg.evaluate("[...document.querySelectorAll('canvas')].map(c => (c.className || c.parentElement.className || c.parentElement.tagName) + ' ' + (c.dataset.testid||''))"))
        print("height", H, "butter", await pg.evaluate("window.__butter"), "canvas", await pg.evaluate("document.querySelectorAll('canvas').length"))
        print("secs", secs)
        hs = []
        y = 0
        while y < H:
            await pg.evaluate(f"window.scrollTo(0,{y})"); await pg.wait_for_timeout(120); y += 400
            hs.append(await pg.evaluate("document.documentElement.scrollHeight"))
        print("heights", sorted(set(hs)))
        for name, yy in [("opening", 0)] + [(n, t) for n, t in secs]:
            await pg.evaluate(f"window.scrollTo(0,{yy})"); await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f"{OUT}/{name.replace('.', '-')}.jpg", type="jpeg", quality=70)
        await pg.wait_for_timeout(1500)
        print("raf live", await pg.evaluate("window.__raf.live.size"), "raf calls", await pg.evaluate("window.__raf.calls"), "canvas", await pg.evaluate("document.querySelectorAll('canvas').length"))
        await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(500)
        try:
            await pg.evaluate("document.querySelector('[data-testid=player-play-button]').click()"); await pg.wait_for_timeout(2500)
            print("music on", await pg.evaluate("JSON.stringify(window.__invite.sound())"), "raf live", await pg.evaluate("window.__raf.live.size"), "raf calls", await pg.evaluate("window.__raf.calls"), "disc", await pg.evaluate("getComputedStyle(document.querySelector('.np-disc')).animationPlayState"))
        except Exception as e: print("play failed", str(e)[:120])
        js = [r for r in reqs if r[2] == "script"]
        print("scripts", [r[0][-40:] for r in js])
        print("errors", errs[:6])
        await b.close()
asyncio.run(main())
