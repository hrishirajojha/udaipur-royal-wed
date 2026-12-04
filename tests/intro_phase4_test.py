# Phase 4 intro (real firework footage) regression checks against the preview URL. Usage: python intro_phase4_test.py
import asyncio, json, time, urllib.request
from playwright.async_api import async_playwright

BASE = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0].rstrip("/")
PHONE = dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
PROBE = """() => { window.__probe = []; const v = document.querySelector('.vt-real');
  const rec = ev => window.__probe.push({ ev, t: Math.round(performance.now()) });
  const b = document.querySelector('#vt-intro .vt-bank');
  if (b) new MutationObserver(() => rec(document.getElementById('vt-intro')?.classList.contains('vt-parted') ? 'bank-part' : 'bank-nudge')).observe(b, { attributes: true, attributeFilter: ['style'] });
  ['vt-intro-tap','vt-intro-unlock','vt-intro-done'].forEach(e => addEventListener(e, () => rec(e)));
  addEventListener('vt-intro-tap', () => { const a = document.querySelector('audio'); window.__audioAtTap = a ? { paused: a.paused, src: a.currentSrc } : null; setTimeout(() => { const a2 = document.querySelector('audio'); window.__audio300 = a2 ? { paused: a2.paused } : null; }, 600); }); }"""
RES = {}

def hook(pg, t0):
    errs, reqs = [], []
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
    pg.on("pageerror", lambda e: errs.append("PAGEERR " + str(e)))
    pg.on("request", lambda r: ("/intro/" in r.url or ".webm" in r.url or ".mp4" in r.url) and reqs.append([round((time.time() - t0[0]) * 1000), "req", r.url.split("/")[-1]]))
    pg.on("requestfinished", lambda r: "/intro/" in r.url and reqs.append([round((time.time() - t0[0]) * 1000), "done", r.url.split("/")[-1]]))
    pg.on("requestfailed", lambda r: "/intro/" in r.url and reqs.append([round((time.time() - t0[0]) * 1000), "fail", r.url.split("/")[-1]]))
    return errs, reqs

async def flow(b, name, opts, url, block=False, early=False):
    ctx = await b.new_context(**opts); pg = await ctx.new_page(); t0 = [time.time()]
    errs, reqs = hook(pg, t0)
    if block: await pg.route("**/*.{webm,mp4}", lambda r: r.abort())
    await pg.goto(url, wait_until="load")
    await pg.evaluate(PROBE)
    phone = opts is PHONE
    if early:
        await pg.wait_for_timeout(50)
    elif block:
        await pg.wait_for_timeout(3000)
    else:
        try: await pg.wait_for_function("() => { const v = document.querySelector('.vt-real'); return v && v.readyState >= 3 }", timeout=25000)
        except Exception as e: print(name, "video never ready", e)
        await pg.wait_for_timeout(300)
    pre = await pg.evaluate("() => { const v = document.querySelector('.vt-real'); return { rs: v && v.readyState, src: v && v.currentSrc.split('/').pop(), clouds: [...document.querySelectorAll('#vt-intro .vt-bank img')].filter(i=>i.complete&&i.naturalWidth).length, inIntro: v && !!v.closest('#vt-intro'), muted: v && v.muted, pi: v && v.playsInline, controls: v && v.controls, poster: v && v.poster } }")
    if phone: await pg.touchscreen.tap(195, 422)
    else: await pg.mouse.click(720, 450)
    tap = await pg.evaluate("() => performance.now()")
    await pg.wait_for_timeout(400)
    mid = await pg.evaluate("() => { const v = document.querySelector('.vt-real'); return v ? { parent: v.parentElement.tagName, blend: getComputedStyle(v).mixBlendMode, z: getComputedStyle(v).zIndex, pos: getComputedStyle(v).position, paused: v.paused, opacity: getComputedStyle(v).opacity } : null }")
    await pg.screenshot(path=f"/app/tests/shot-{name}-mid.jpg", quality=40)
    await pg.wait_for_timeout(1200)
    await pg.screenshot(path=f"/app/tests/shot-{name}-parting.jpg", quality=40)
    await pg.wait_for_timeout(4000)
    end = await pg.evaluate("() => ({ intro: !!document.getElementById('vt-intro'), vid: !!document.querySelector('.vt-real'), lock: document.documentElement.classList.contains('vt-lock'), canvases: document.querySelectorAll('canvas').length, done: !!window.__vtIntroDone, seen: localStorage.getItem('vt-intro-seen'), log: window.__vtIntroLog||[], probe: window.__probe, audioTap: window.__audioAtTap, audio600: window.__audio300, scrollH: document.documentElement.scrollHeight })")
    # scroll test: page should scroll after unlock
    if phone:
        await pg.touchscreen.tap(195, 600)
    await pg.mouse.wheel(0, 900); await pg.wait_for_timeout(800)
    sy = await pg.evaluate("scrollY")
    await pg.wait_for_timeout(1500)
    can2 = await pg.evaluate("document.querySelectorAll('canvas').length")
    await pg.screenshot(path=f"/app/tests/shot-{name}-after.jpg", quality=40)
    rel = lambda a: [dict(x, t=x["t"] - round(tap)) for x in (a or [])]
    r = {"pre": pre, "mid": mid, "end": {k: v for k, v in end.items() if k not in ("log", "probe")}, "log": rel(end["log"]), "probe": rel(end["probe"]), "scrollY_after_wheel": sy, "canvases_later": can2, "reqs": reqs, "errors": errs}
    RES[name] = r; print("=====", name); print(json.dumps(r, indent=None))
    await ctx.close()

async def ret(b, name, opts):
    ctx = await b.new_context(**opts); await ctx.add_init_script("try{localStorage.setItem('vt-intro-seen','1')}catch(e){}")
    pg = await ctx.new_page(); t0 = [time.time()]; errs, reqs = hook(pg, t0)
    await pg.goto(BASE + "/", wait_until="load"); await pg.wait_for_timeout(5000)
    r = {"reqs": reqs, "intro_el": await pg.evaluate("!!document.getElementById('vt-intro') || !!document.querySelector('.vt-real')"), "done": await pg.evaluate("!!window.__vtIntroDone"), "errors": errs}
    RES[name] = r; print("=====", name, json.dumps(r)); await ctx.close()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        await flow(b, "phone", PHONE, BASE + "/")
        await flow(b, "desktop", DESK, BASE + "/")
        await ret(b, "return-phone", PHONE); await ret(b, "return-desk", DESK)
        await flow(b, "phone-blocked", PHONE, BASE + "/?intro", block=True)
        await flow(b, "phone-early", PHONE, BASE + "/?intro", early=True)
        await flow(b, "desk-blocked", DESK, BASE + "/?intro", block=True)
        await b.close()
    for u in ("/api/openapi.json", "/qa/intro-real/index.html", "/qa/intro-real/phone-tap-recording.mp4", "/qa/intro-real/stills-phone-916.jpg"):
        try: c = urllib.request.urlopen(BASE + u, timeout=20).status
        except Exception as e: c = str(e)
        print("HTTP", u, c)
    json.dump(RES, open("/app/tests/intro_phase4_results.json", "w"), indent=1)
asyncio.run(main())
