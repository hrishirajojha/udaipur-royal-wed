# Phase 5 intro (ivory envelope + gold "V & T" wax seal) regression checks against the preview URL. Usage: python intro_phase5_test.py [names...]
import asyncio, json, sys, time, urllib.request
from playwright.async_api import async_playwright

BASE = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0].rstrip("/")
PHONE = dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
MAC = dict(viewport={"width": 1470, "height": 835}, device_scale_factor=2)
FHD = dict(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
SEEN = "try{localStorage.setItem('vt-intro-seen','1')}catch(e){}"
BLOCK_LS = "Object.defineProperty(window,'localStorage',{get(){throw new DOMException('blocked','SecurityError')}});"
# class + event probe; also samples site fireworks canvas for lit pixels
PROBE = """() => { window.__p = []; const rec = ev => window.__p.push({ ev, t: Math.round(performance.now()) });
  const cv = document.getElementById('vt-intro');
  if (cv) { const seen = new Set(); new MutationObserver(() => { ['vt-lit','vt-open','vt-away','vt-done'].forEach(c => { if (cv.classList.contains(c) && !seen.has(c)) { seen.add(c); rec('class:' + c); } }); }).observe(cv, { attributes: true, attributeFilter: ['class'] }); }
  ['vt-intro-tap','vt-intro-unlock','vt-intro-done'].forEach(e => addEventListener(e, () => rec(e)));
  addEventListener('vt-intro-tap', () => { setTimeout(() => { const b = document.querySelector('[data-testid=player-play-button]'); window.__music = { label: b && b.getAttribute('aria-label'), audioPaused: (document.querySelector('audio')||{}).paused }; }, 800); });
  window.__sparks = [];
  const tmp = document.createElement('canvas'); tmp.width = 96; tmp.height = 54; const tc = tmp.getContext('2d', { willReadFrequently: true });
  window.__spk = setInterval(() => { const c = document.querySelector('canvas.sky-fw:not(.fw-smoke)'); if (!c || !c.width) return;
    tc.clearRect(0,0,96,54); try { tc.drawImage(c, 0, 0, 96, 54); } catch(e) { return; }
    const d = tc.getImageData(0,0,96,54).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 20) n++;
    if (n) window.__sparks.push({ t: Math.round(performance.now()), n }); }, 100); }"""
STATE = """() => { const cv = document.getElementById('vt-intro'); const env = cv && cv.querySelector('.vt-env');
  return { intro: !!cv, lock: document.documentElement.classList.contains('vt-lock'), skip: document.documentElement.classList.contains('vt-skip'),
    done: !!window.__vtIntroDone, scrollY: Math.round(scrollY), canvases: document.querySelectorAll('canvas').length,
    noimg: !!(env && env.classList.contains('vt-noimg')), mono: cv && (cv.querySelector('.vt-mono')||{}).textContent,
    dear: cv && (cv.querySelector('.vt-dear')||{}).textContent, hint: cv && (cv.querySelector('.vt-hint')||{}).textContent,
    envRect: env && (r => [Math.round(r.width), Math.round(r.height)])(env.getBoundingClientRect()),
    imgs: cv ? [...cv.querySelectorAll('img')].map(i => [i.currentSrc.split('/').pop(), i.complete, i.naturalWidth]) : [],
    sealBox: cv && (r => [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)])(cv.querySelector('.vt-seal').getBoundingClientRect()),
    hintVisible: cv && getComputedStyle(cv.querySelector('.vt-hint')).visibility, bg: cv && getComputedStyle(cv).backgroundColor } }"""
RES = {}

def hook(pg, t0):
    errs, reqs = [], []
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:200]))
    pg.on("pageerror", lambda e: errs.append("PAGEERR " + str(e)[:200]))
    pg.on("request", lambda r: ("/intro/" in r.url or ".webm" in r.url or ".mp4" in r.url or "cloud" in r.url) and reqs.append(r.url.split("/")[-1].split("?")[0]))
    return errs, reqs

async def tap(pg, phone, box):
    x, y = box[0] + box[2] / 2, box[1] + box[3] / 2
    if phone: await pg.touchscreen.tap(x, y)
    else: await pg.mouse.click(x, y)

async def flow(b, name, opts, path="/", init=None, reduced=False, block_img=False, shots=False, hash_check=False):
    ctx = await b.new_context(**opts, reduced_motion="reduce" if reduced else "no-preference")
    if init: await ctx.add_init_script(init)
    pg = await ctx.new_page(); errs, reqs = hook(pg, [time.time()])
    if block_img: await pg.route("**/intro/*.webp", lambda r: r.abort())
    phone = opts is PHONE
    await pg.goto(BASE + path, wait_until="load")
    await pg.evaluate(PROBE)
    await pg.wait_for_timeout(2600)
    pre = await pg.evaluate(STATE)
    if shots: await pg.screenshot(path=f"/app/tests/p5-{name}-closed.jpg", quality=40)
    t_tap = await pg.evaluate("performance.now()")
    await tap(pg, phone, pre["sealBox"])
    await pg.wait_for_timeout(6000)
    end = await pg.evaluate(STATE)
    probe = await pg.evaluate("window.__p"); music = await pg.evaluate("window.__music")
    sparks = await pg.evaluate("window.__sparks")
    raf = await pg.evaluate("() => new Promise(r => { let n = 0; const o = window.requestAnimationFrame; window.requestAnimationFrame = f => { n++; return o(f); }; setTimeout(() => { window.requestAnimationFrame = o; r(n); }, 1000); })")
    if shots: await pg.screenshot(path=f"/app/tests/p5-{name}-after.jpg", quality=40)
    sy0 = end["scrollY"]
    if phone:
        await pg.touchscreen.tap(195, 700)
    await pg.mouse.wheel(0, 900); await pg.wait_for_timeout(900)
    sy = await pg.evaluate("Math.round(scrollY)")
    done_t = next((p["t"] for p in probe if p["ev"] == "vt-intro-done"), None)
    rel = [(p["ev"], p["t"] - round(t_tap)) for p in probe]
    away_t = next((p["t"] for p in probe if p["ev"] == "class:vt-away"), None)
    rel_away = [(p["ev"], p["t"] - away_t) for p in probe] if away_t else None
    r = {"pre": pre, "end": end, "events_rel_tap": rel, "events_rel_away": rel_away, "music": music, "raf_1s": raf,
         "sparks_before_done": len([s for s in sparks if done_t and s["t"] < done_t]), "first_spark_after_done_ms": next((s["t"] - done_t for s in sparks if done_t and s["t"] >= done_t), None),
         "scrollY_at_end": sy0, "scrollY_after_wheel": sy, "intro_reqs": reqs, "errors": errs}
    RES[name] = r; print("=====", name); print(json.dumps(r))
    await ctx.close()

async def ret(b, name, opts, path="/"):
    ctx = await b.new_context(**opts); await ctx.add_init_script(SEEN)
    pg = await ctx.new_page(); errs, reqs = hook(pg, [time.time()])
    await pg.goto(BASE + path, wait_until="load"); await pg.wait_for_timeout(4000)
    st = await pg.evaluate(STATE)
    r = {"state": st, "intro_reqs": reqs, "errors": errs}
    if path == "/":
        await pg.evaluate("scrollTo(0, document.documentElement.scrollHeight)"); await pg.wait_for_timeout(1500)
        pill = pg.locator("[data-testid=footer-replay-intro]")
        r["pill_count"] = await pill.count()
        if r["pill_count"]:
            r["pill_href"] = await pill.get_attribute("href")
            await pill.scroll_into_view_if_needed(); await pill.click()
            await pg.wait_for_load_state("load"); await pg.wait_for_timeout(2000)
            r["after_pill"] = {"url": pg.url.replace(BASE, ""), **(await pg.evaluate(STATE))}
            r["errors_after"] = list(errs)
    RES[name] = r; print("=====", name, json.dumps(r)); await ctx.close()

async def main(only):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        T = {
            "phone": lambda: flow(b, "phone", PHONE),
            "mac": lambda: flow(b, "mac", MAC),
            "fhd": lambda: flow(b, "fhd", FHD),
            "return-phone": lambda: ret(b, "return-phone", PHONE),
            "return-mac": lambda: ret(b, "return-mac", MAC),
            "force": lambda: flow(b, "force", PHONE, "/?intro", init=SEEN),
            "blockls": lambda: flow(b, "blockls", PHONE, init=BLOCK_LS),
            "reduced": lambda: flow(b, "reduced", PHONE, reduced=True),
            "noimg": lambda: flow(b, "noimg", PHONE, "/?intro", block_img=True),
            "hash-intro": lambda: flow(b, "hash-intro", MAC, "/#sangeet"),
            "hash-return": lambda: ret(b, "hash-return", MAC, "/#sangeet"),
            "hash-intro-phone": lambda: flow(b, "hash-intro-phone", PHONE, "/#sangeet"),
            "hash-return-phone": lambda: ret(b, "hash-return-phone", PHONE, "/#sangeet"),
            "shots-phone": lambda: flow(b, "shots-phone", PHONE, shots=True),
            "shots-mac": lambda: flow(b, "shots-mac", MAC, shots=True),
            "shots-noimg": lambda: flow(b, "shots-noimg", PHONE, "/?intro", block_img=True, shots=True),
        }
        for k, f in T.items():
            if not only or k in only:
                try: await f()
                except Exception as e: print("FAIL", k, e); RES[k] = {"exception": str(e)}
        await b.close()
    for u in ("/api/openapi.json", "/qa/envelope/index.html"):
        try: c = urllib.request.urlopen(BASE + u, timeout=20).status
        except Exception as e: c = str(e)
        print("HTTP", u, c)
    json.dump(RES, open("/app/tests/intro_phase5_results.json", "w"), indent=1)

asyncio.run(main(sys.argv[1:]))
