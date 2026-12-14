# Phase 6 mobile fixes regression (butter mode by orientation, share URLs, wish counter, focus ring, player, calendar, intro). Usage: python mobile_phase6_test.py [names...]
import asyncio, json, sys, time
from playwright.async_api import async_playwright

BASE = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0].rstrip("/")
SEEN = "try{localStorage.setItem('vt-intro-seen','1')}catch(e){}"
OPEN_HOOK = "window.__opened=[];window.open=function(u){window.__opened.push(String(u));return null;};"
IPHONE_UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
STATE = """() => ({ butter: window.__butter, isButter: document.documentElement.classList.contains('is-butter'),
  lenis: document.documentElement.classList.contains('lenis') || !!window.lenis,
  canvases: document.querySelectorAll('canvas').length, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
  bodySw: document.body.scrollWidth, h: document.documentElement.scrollHeight,
  np: (e => e && (r => ({ w: Math.round(r.width), h: Math.round(r.height), cls: e.className }))(e.getBoundingClientRect()))(document.querySelector('[data-testid=now-playing]')),
  pill: (e => e && (r => ({ x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), vis: getComputedStyle(e).visibility, op: getComputedStyle(e).opacity }))(e.getBoundingClientRect()))(document.querySelector('[data-testid=player-pill]')),
  mini: (e => e && (r => ({ x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), vis: getComputedStyle(e).visibility, op: getComputedStyle(e).opacity }))(e.getBoundingClientRect()))(document.querySelector('[data-testid=player-mini-button]')),
  wide: [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > innerWidth + 1 || r.left < -1) && getComputedStyle(e).position !== 'fixed' && !e.closest('.strip,#boot-strip-clip,.sky-stack,[aria-hidden=true]'); }).slice(0, 6).map(e => (e.dataset.testid || e.className || e.tagName).toString().slice(0, 40) + ':' + Math.round(e.getBoundingClientRect().left) + '/' + Math.round(e.getBoundingClientRect().right)) })"""
VENUE = """() => { const out = []; document.querySelectorAll('body *').forEach(e => { if (e.children.length) return; const t = e.textContent || '';
  if (/Udaipur, Rajasthan|Fri 12/i.test(t) && t.length < 80) { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
    const rng = document.createRange(); rng.selectNodeContents(e); const lines = [...new Set([...rng.getClientRects()].map(x => Math.round(x.top)))].length;
    out.push({ t: t.trim(), fs: cs.fontSize, tt: cs.textTransform, lines, l: Math.round(r.left), r: Math.round(r.right), w: Math.round(r.width), html: e.innerHTML.slice(0, 120), tid: e.dataset.testid || e.parentElement.dataset.testid || '' }); } }); return out; }"""
RES = {}


async def ctx_page(b, opts, init=(SEEN,)):
    ctx = await b.new_context(**opts)
    for s in init: await ctx.add_init_script(s)
    pg = await ctx.new_page()
    errs = []
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:200]))
    pg.on("pageerror", lambda e: errs.append("PAGEERR " + str(e)[:200]))
    return ctx, pg, errs


async def scroll_all(pg, step=500):
    h = await pg.evaluate("document.documentElement.scrollHeight")
    y = 0
    while y < h:
        y += step
        await pg.mouse.wheel(0, step) if False else await pg.evaluate(f"window.scrollTo(0,{y})")
        await pg.wait_for_timeout(120)
        h = await pg.evaluate("document.documentElement.scrollHeight")
    await pg.wait_for_timeout(1500)


async def butter_case(b, name, w, h, measure_imgs=False):
    ctx, pg, errs = await ctx_page(b, dict(viewport={"width": w, "height": h}, device_scale_factor=3, is_mobile=True, has_touch=True))
    imgs = {}
    async def on_resp(r):
        if r.request.resource_type == "image" and r.url.startswith(BASE):
            try:
                body = await r.body(); imgs[r.url.split("?")[0].replace(BASE, "")] = len(body)
            except Exception: pass
    pg.on("response", lambda r: asyncio.ensure_future(on_resp(r)))
    await pg.goto(BASE + "/", wait_until="load"); await pg.wait_for_timeout(2500)
    s0 = await pg.evaluate(STATE)
    venue = await pg.evaluate(VENUE)
    await scroll_all(pg)
    s1 = await pg.evaluate(STATE)
    sy = await pg.evaluate("Math.round(scrollY)")
    await pg.screenshot(path=f"/app/tests/p6-{name}-bottom.jpg", quality=40, type="jpeg")
    await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(500)
    await pg.screenshot(path=f"/app/tests/p6-{name}-top.jpg", quality=40, type="jpeg")
    r = dict(top=s0, bottom=s1, scrollY=sy, venue=venue, errs=errs)
    if measure_imgs:
        r["img_total_kb"] = round(sum(imgs.values()) / 1024); r["img_over_200kb"] = {k: round(v / 1024) for k, v in imgs.items() if v > 200 * 1024}
        r["img_count"] = len(imgs); r["img_top"] = sorted(((round(v / 1024), k) for k, v in imgs.items()), reverse=True)[:6]
    RES[name] = r
    await ctx.close()


async def t_phone(b): await butter_case(b, "phone390", 390, 844, True)
async def t_land844(b): await butter_case(b, "land844", 844, 390, True)
async def t_land932(b): await butter_case(b, "land932", 932, 430)
async def t_phone320(b): await butter_case(b, "phone320", 320, 640)


async def t_tablet(b):
    ctx, pg, errs = await ctx_page(b, dict(viewport={"width": 768, "height": 1024}, device_scale_factor=2, is_mobile=True, has_touch=True))
    await pg.goto(BASE + "/", wait_until="load"); await pg.wait_for_timeout(4000)
    RES["tablet"] = dict(s=await pg.evaluate(STATE), errs=errs)
    await pg.screenshot(path="/app/tests/p6-tablet-top.jpg", quality=40, type="jpeg")
    await ctx.close()


async def t_desktop(b):
    ctx, pg, errs = await ctx_page(b, dict(viewport={"width": 1470, "height": 835}, device_scale_factor=2))
    await pg.goto(BASE + "/", wait_until="load"); await pg.wait_for_timeout(5000)
    s = await pg.evaluate(STATE)
    lit = await pg.evaluate("""async () => { const c = document.querySelector('canvas.sky-fw'); if (!c) return 'no canvas';
      const t = document.createElement('canvas'); t.width = 96; t.height = 54; const x = t.getContext('2d', { willReadFrequently: true }); let hits = 0;
      for (let k = 0; k < 40; k++) { x.clearRect(0,0,96,54); x.drawImage(c,0,0,96,54); const d = x.getImageData(0,0,96,54).data; for (let i = 3; i < d.length; i += 4) if (d[i] > 20) { hits++; break; } await new Promise(r => setTimeout(r, 150)); } return hits; }""")
    await pg.screenshot(path="/app/tests/p6-desktop-top.jpg", quality=40, type="jpeg")
    RES["desktop"] = dict(s=s, fw_lit_samples_of_40=lit, errs=errs)
    await ctx.close()


async def t_share_wish(b, name="share_phone", opts=None):
    opts = opts or dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    ctx, pg, errs = await ctx_page(b, opts, (SEEN, OPEN_HOOK))
    await pg.goto(BASE + "/?guest=Priya#sangeet", wait_until="load"); await pg.wait_for_timeout(2500)
    r = {}
    try:
        btn = pg.locator("[data-testid=whatsapp-share-button]")
        await btn.scroll_into_view_if_needed(); await btn.click(); await pg.wait_for_timeout(300)
        wi = pg.locator("[data-testid=wish-input]")
        await wi.scroll_into_view_if_needed(); await pg.wait_for_timeout(600)
        r["label"] = await pg.evaluate("document.querySelector('label[for=wish-input]').textContent")
        await wi.fill("x" * 79); r["c79"] = await pg.locator("[data-testid=wish-counter]").inner_text()
        await wi.fill("TEST_" + "w" * 80); r["c80"] = await pg.locator("[data-testid=wish-counter]").inner_text()
        r["len"] = await wi.evaluate("e => e.value.length")
        r["contrast"] = await pg.evaluate("""() => { const lum = c => { const m = c.match(/[\\d.]+/g).map(Number); const f = v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; return [.2126*f(m[0]) + .7152*f(m[1]) + .0722*f(m[2]), m[3] === undefined ? 1 : m[3]]; };
          const bgOf = e => { let n = e; while (n) { const b = getComputedStyle(n).backgroundColor; const m = b.match(/[\\d.]+/g); if (m && (m[3] === undefined || +m[3] > .5)) return b; n = n.parentElement; } return 'rgb(255,255,255)'; };
          return ['label[for=wish-input]', '[data-testid=wish-counter]'].map(s => { const e = document.querySelector(s); const fg = getComputedStyle(e).color, bg = bgOf(e); const [a, al] = lum(fg), [c] = lum(bg); return { s, fg, bg, alpha: al, op: getComputedStyle(e).opacity, ratio: +((Math.max(a, c) + .05) / (Math.min(a, c) + .05)).toFixed(2) }; }); }""")
        await pg.locator("[data-testid=release-lantern-button]").click()
        await pg.wait_for_selector("[data-testid=share-whatsapp-button]", timeout=20000); await pg.wait_for_timeout(1500)
        await pg.locator("[data-testid=share-whatsapp-button]").click(); await pg.wait_for_timeout(300)
        r["opened"] = await pg.evaluate("window.__opened")
    except Exception as e:
        r["err"] = str(e)[:300]
    await pg.screenshot(path=f"/app/tests/p6-{name}.jpg", quality=40, type="jpeg")
    r["errs"] = errs; RES[name] = r
    await ctx.close()


async def t_share_desk(b): await t_share_wish(b, "share_desktop", dict(viewport={"width": 1470, "height": 835}))


async def t_focus(b):
    ctx, pg, errs = await ctx_page(b, dict(viewport={"width": 1470, "height": 835}))
    await pg.goto(BASE + "/", wait_until="load"); await pg.wait_for_timeout(3500)
    order = []
    for i in range(80):
        await pg.keyboard.press("Tab"); await pg.wait_for_timeout(40)
        a = await pg.evaluate("""() => { const e = document.activeElement; const cs = getComputedStyle(e); return { id: e.dataset.testid || e.tagName + '.' + (e.className||'').toString().slice(0,20), outline: cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + cs.outlineColor, shadow: cs.boxShadow.slice(0, 60), fv: e.matches(':focus-visible') }; }""")
        order.append(a)
        if a["id"] == "footer-emergent-link": break
    ids = [o["id"] for o in order]
    RES["focus"] = dict(order=ids, wish=[o for o in order if o["id"] in ("wish-input", "release-lantern-button", "player-play-button", "player-mini-button", "save-dates-button")], errs=errs)
    await ctx.close()


async def t_ics(b):
    r = {}
    ctx, pg, errs = await ctx_page(b, dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True, user_agent=IPHONE_UA))
    await pg.goto(BASE + "/", wait_until="load"); await pg.wait_for_timeout(2500)
    btn = pg.locator("[data-testid=save-dates-button]"); await btn.scroll_into_view_if_needed()
    try:
        async with pg.expect_response(lambda x: "/api/calendar.ics" in x.url and x.request.method == "GET", timeout=10000) as resp:
            await btn.click()
        rr = await resp.value; r["ios"] = dict(url=rr.url, status=rr.status, ct=rr.headers.get("content-type"))
    except Exception as e:
        r["ios_err"] = str(e)[:200]
    r["ios_url_after"] = pg.url; r["ios_errs"] = errs
    await ctx.close()
    ctx, pg, errs = await ctx_page(b, dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True), (SEEN,))
    await pg.goto(BASE + "/", wait_until="load"); await pg.wait_for_timeout(2500)
    btn = pg.locator("[data-testid=save-dates-button]"); await btn.scroll_into_view_if_needed()
    try:
        async with pg.expect_download(timeout=10000) as dl:
            await btn.click()
        d = await dl.value; r["android"] = dict(name=d.suggested_filename, url=d.url[:40])
    except Exception as e:
        r["android_err"] = str(e)[:200]
    RES["ics"] = r
    await ctx.close()


async def t_intro(b):
    ctx, pg, errs = await ctx_page(b, dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True), ())
    await pg.goto(BASE + "/", wait_until="load"); await pg.wait_for_timeout(2500)
    r = dict(text=await pg.evaluate("(document.getElementById('vt-intro')||{}).innerText"), html_has=await pg.evaluate("document.documentElement.outerHTML.includes('You are invited')"))
    await pg.screenshot(path="/app/tests/p6-intro.jpg", quality=40, type="jpeg")
    box = await pg.locator("#vt-intro .vt-seal").bounding_box()
    await pg.touchscreen.tap(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    await pg.wait_for_timeout(6000)
    r["after"] = await pg.evaluate("({ intro: !!document.getElementById('vt-intro'), lock: document.documentElement.classList.contains('vt-lock'), seen: localStorage.getItem('vt-intro-seen'), canv: document.querySelectorAll('canvas').length, butter: window.__butter })")
    await pg.evaluate("window.scrollTo(0, 1500)"); await pg.wait_for_timeout(400)
    r["scrollY"] = await pg.evaluate("scrollY"); r["errs"] = errs
    RES["intro"] = r
    await ctx.close()


META = """() => { const e = document.querySelector('[data-testid=invitation-venue]'); e.scrollIntoView({block:'center'}); const lines = {};
  const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { for (let i = 0; i < n.length; i++) { const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1);
    const b = r.getBoundingClientRect(); if (!b.height) continue; const k = Math.round(b.top / 4); lines[k] = (lines[k] || '') + n.data[i]; } }
  const cs = getComputedStyle(e), r = e.getBoundingClientRect(); return { fs: cs.fontSize, tt: cs.textTransform, l: Math.round(r.left), r: Math.round(r.right), sw: e.scrollWidth, cw: e.clientWidth, vw: innerWidth, lines: Object.keys(lines).sort((a,b)=>a-b).map(k => lines[k].trim()) }; }"""


async def t_meta(b):
    out = {}
    for w, h in ((320, 640), (360, 740), (390, 844), (430, 932), (844, 390), (932, 430)):
        ctx, pg, errs = await ctx_page(b, dict(viewport={"width": w, "height": h}, device_scale_factor=3, is_mobile=True, has_touch=True))
        await pg.goto(BASE + "/", wait_until="load"); await pg.wait_for_timeout(2000)
        await pg.evaluate("document.querySelector('[data-testid=invitation-venue]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(800)
        out[f"{w}x{h}"] = await pg.evaluate(META)
        if w == 320: await pg.screenshot(path="/app/tests/p6-meta-320.jpg", quality=40, type="jpeg")
        await ctx.close()
    RES["meta"] = out


TESTS = dict(meta=t_meta, phone=t_phone, land844=t_land844, land932=t_land932, phone320=t_phone320, tablet=t_tablet, desktop=t_desktop,
             share=t_share_wish, sharedesk=t_share_desk, focus=t_focus, ics=t_ics, intro=t_intro)


async def main():
    names = sys.argv[1:] or list(TESTS)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for n in names:
            try: await TESTS[n](b)
            except Exception as e: RES[n + "_EXC"] = str(e)[:300]
        await b.close()
    print(json.dumps(RES, indent=1))
    json.dump(RES, open("/app/tests/mobile_phase6_results.json", "w"), indent=1)

asyncio.run(main())
