# Opening v5 regression: gate removal, sky canvases, tap vs swipe, flash, hashes, finale, venue wrap.
import asyncio, json, os, hashlib, sys
from playwright.async_api import async_playwright

BASE = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
OUT = "/app/test_reports/opening_v5"
os.makedirs(OUT, exist_ok=True)
FLASH_OBS = """document.addEventListener('DOMContentLoaded', () => { window.__flashes = 0; window.__flashLife = [];
 new MutationObserver((ms) => { for (const m of ms) { for (const n of m.addedNodes) if (n.classList && n.classList.contains('shutter-flash')) { window.__flashes++; n.__t = performance.now(); }
   for (const n of m.removedNodes) if (n.classList && n.classList.contains('shutter-flash')) window.__flashLife.push(Math.round(performance.now() - n.__t)); } })
 .observe(document.documentElement, { childList: true, subtree: true }); });"""
R = {}
def rec(k, ok, info=""):
    R[k] = {"ok": bool(ok), "info": info}
    print(("PASS " if ok else "FAIL ") + k + " :: " + str(info)[:400])

async def new(b, w, h, mob):
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob, device_scale_factor=1)
    page = await ctx.new_page()
    page.errors = []
    page.on("console", lambda m: m.type == "error" and page.errors.append(m.text))
    page.on("pageerror", lambda e: page.errors.append(str(e)))
    await page.add_init_script(FLASH_OBS)
    return ctx, page

async def taps(page):
    return await page.evaluate("document.querySelector('[data-testid=opening-sky]').dataset.taps || '0'")

async def first_screen(b, key, w, h, mob):
    ctx, page = await new(b, w, h, mob)
    await page.goto(BASE + "?guest=Priya", wait_until="load")
    await page.wait_for_timeout(3500)
    s = await page.evaluate("""() => ({
      openBtn: !!document.querySelector('[data-testid=open-button]'), toran: document.querySelectorAll('.toran').length,
      clickOpen: /click to open|skip intro/i.test(document.body.innerText),
      greet: (document.querySelector('[data-testid=greeting-pill]')||{}).textContent,
      cue: (document.querySelector('[data-testid=scroll-cue]')||{}).textContent, cueVis: (()=>{const e=document.querySelector('[data-testid=scroll-cue]'); if(!e) return false; const r=e.getBoundingClientRect(); return r.height>0 && r.bottom<=innerHeight+2 && getComputedStyle(e).opacity>0.1})(),
      tip: (()=>{const e=document.querySelector('[data-testid=tap-sky-tip]'); if(!e) return null; const r=e.getBoundingClientRect(); return {t:e.textContent, vis: r.height>0 && r.top<innerHeight, op:getComputedStyle(e).opacity}})(),
      sound: (()=>{const e=document.querySelector('[data-testid=sound-toggle]'); const r=e.getBoundingClientRect(); return {right: innerWidth-r.right, bottom: innerHeight-r.bottom, on: window.__invite.sound().on}})(),
      sky: window.__invite.sky(), q: window.__invite.quality(),
      svg: document.querySelectorAll('use[href="#lantern-art"], use[href="#guest-art"], #lantern-art').length,
      sprites: document.querySelectorAll('img.sprite-lantern').length,
      overflow: getComputedStyle(document.documentElement).overflow + '/' + getComputedStyle(document.body).overflow,
      names: (document.querySelector('[data-testid=gate-names]')||{}).textContent, dates: (document.querySelector('[data-testid=dates-line]')||{}).textContent })""")
    rec(f"{key}_no_gate", not s["openBtn"] and s["toran"] == 0 and not s["clickOpen"], s)
    rec(f"{key}_greeting", s["greet"] and "Dear Priya & family" in s["greet"], s["greet"])
    rec(f"{key}_cue_visible", s["cueVis"] and "SCROLL TO ENTER" in (s["cue"] or "").upper(), s["cue"])
    rec(f"{key}_tip_visible", s["tip"] and s["tip"]["vis"] and "Tap the sky" in s["tip"]["t"], s["tip"])
    rec(f"{key}_sound_br_off", s["sound"]["on"] is False and s["sound"]["right"] < 80 and s["sound"]["bottom"] < 120, s["sound"])
    exp = [34, 8] if mob else [60, 14]
    lan = s["sky"]["lanterns"] if s["sky"] else None
    okl = lan == exp or (not mob and lan == [30, 14] and s["q"]["reduced"]) or (mob and lan == [17, 8] and s["q"]["reduced"])
    rec(f"{key}_sky_running_lanterns", s["sky"] and s["sky"]["running"] and okl, {"sky": s["sky"], "q": s["q"]})
    rec(f"{key}_no_svg_lanterns", s["svg"] == 0 and s["sprites"] > 0, {"svg": s["svg"], "sprites": s["sprites"]})
    await page.screenshot(path=f"{OUT}/{key}-first.jpg", quality=40, type="jpeg")
    # sha
    txt = await page.evaluate("fetch('/vendor/fireworks.js').then(r=>r.arrayBuffer()).then(b=>Array.from(new Uint8Array(b)))")
    sha = hashlib.sha256(bytes(txt)).hexdigest()
    rec(f"{key}_fireworks_sha", sha == "51c82e83447174888fc2c707c43525f8b2ca9e96cbc14df485eb6f469d981de8", sha)

    # swipe / drag must not launch
    t0 = await taps(page)
    if mob:
        cdp = await ctx.new_cdp_session(page)
        x, y0 = 195, 600
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y0}]})
        for i in range(1, 16):
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y0 - 20 * i}]})
            await page.wait_for_timeout(16)
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    else:
        await page.mouse.move(900, 300); await page.mouse.down()
        for i in range(1, 7):
            await page.mouse.move(900 + 10 * i, 300, steps=1); await page.wait_for_timeout(16)
        await page.mouse.up()
    await page.wait_for_timeout(900)
    sy = await page.evaluate("scrollY")
    t1 = await taps(page)
    fl = await page.evaluate("window.__flashes")
    rec(f"{key}_swipe_no_launch", t0 == "0" and t1 == "0" and fl == 0, {"taps": t1, "flashes": fl, "scrollY": sy})
    if mob:
        rec(f"{key}_swipe_scrolls", sy > 50, sy)
    # scroll back to top, real taps
    await page.evaluate("window.__invite.scrollToY(0)"); await page.wait_for_timeout(600)
    if not mob:
        await page.mouse.wheel(0, 400); await page.wait_for_timeout(700)
        sy = await page.evaluate("scrollY"); rec(f"{key}_wheel_scrolls", sy > 50, sy)
        await page.evaluate("window.__invite.scrollToY(0)"); await page.wait_for_timeout(600)
    cue_gone = await page.evaluate("document.querySelector('[data-testid=scroll-cue]').className")
    rec(f"{key}_cue_is_gone_after_scroll", "is-gone" in cue_gone, cue_gone)
    if mob:
        await page.tap("[data-testid=opening-sky]", position={"x": 120, "y": 300})
    else:
        await page.mouse.click(1100, 260)
    await page.wait_for_timeout(500)
    a = await page.evaluate("({t: document.querySelector('[data-testid=opening-sky]').dataset.taps, f: window.__flashes, life: window.__flashLife, left: document.querySelectorAll('.shutter-flash').length})")
    rec(f"{key}_first_tap_launch_flash", a["t"] == "1" and a["f"] == 1 and a["left"] == 0, a)
    await page.wait_for_timeout(400)
    if mob:
        await page.tap("[data-testid=opening-sky]", position={"x": 250, "y": 250})
    else:
        await page.mouse.click(700, 300)
    await page.wait_for_timeout(500)
    a = await page.evaluate("({t: document.querySelector('[data-testid=opening-sky]').dataset.taps, f: window.__flashes})")
    rec(f"{key}_second_tap_no_flash", a["t"] == "2" and a["f"] == 1, a)

    # guest lantern near dome
    L = await page.evaluate("window.__invite.layout()")
    await page.evaluate(f"window.__invite.scrollToY({L['dome'] - 0.55 * L['vh']})"); await page.wait_for_timeout(1200)
    g = await page.evaluate("""() => {const e=document.querySelector('[data-testid=guest-lantern-text]'); const w=document.querySelector('[data-testid=guest-lantern]'); const r=(w||e).getBoundingClientRect();
      return {t: e && e.textContent, r: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], op: getComputedStyle(w||e).opacity, font: getComputedStyle(e).fontFamily, color: getComputedStyle(e).color, sprite: !!(w && w.querySelector('img.sprite-lantern'))}}""")
    inview = g["r"][1] < h and g["r"][1] + g["r"][3] > 0 and g["r"][2] > 0 and float(g["op"]) > 0.2
    rec(f"{key}_guest_lantern_priya", g["t"] and "Priya" in g["t"] and inview, g)
    await page.screenshot(path=f"{OUT}/{key}-dome.jpg", quality=40, type="jpeg")
    # finale
    await page.evaluate("document.querySelector('[data-testid=wish-card]').scrollIntoView({block:'center'})"); await page.wait_for_timeout(1200)
    f0 = await page.evaluate("window.__flashes")
    await page.fill("[data-testid=wish-input]", "TEST_ Rooftop chai at sunrise")
    await page.click("[data-testid=release-lantern-button]")
    try:
        await page.wait_for_function("window.__invite.finaleState().phase === 3", timeout=15000)
    except Exception as e:
        pass
    await page.wait_for_timeout(500)
    fs = await page.evaluate("({fs: window.__invite.finaleState(), f: window.__flashes, card: !!document.querySelector('[data-testid=share-card]')})")
    rec(f"{key}_finale_card_flash", fs["fs"] and fs["fs"]["phase"] == 3 and fs["f"] == f0 + 1 and fs["card"], {"phase": fs["fs"] and fs["fs"]["phase"], "flashes": fs["f"], "before": f0, "card": fs["card"]})
    await page.screenshot(path=f"{OUT}/{key}-finale.jpg", quality=40, type="jpeg")
    # regression bits
    reg = await page.evaluate("""() => ({cd: !!document.querySelector('[data-testid=countdown]'), cdText: (document.querySelector('[data-testid=countdown]')||{}).textContent,
      ics: !!document.querySelector('[data-testid=save-dates-button]'), wa: (document.querySelector('[data-testid=whatsapp-share-button]')||{}).href || (document.querySelector('[data-testid=whatsapp-share-button]')||{}).tagName,
      peacock: !!document.querySelector('[data-testid=peacock]'), chapters: ['haldi','mehendi','sangeet','wedding','reception'].map(s=>!!document.querySelector('[data-testid=chapter-'+s+']')),
      cards: document.querySelectorAll('[data-testid^=event-card-]').length, swa: (document.querySelector('[data-testid=share-whatsapp-button]')||{}).href || null})""")
    rec(f"{key}_regression_elements", reg["cd"] and reg["ics"] and reg["wa"] and reg["peacock"] and all(reg["chapters"]) and reg["cards"] >= 5, reg)
    # ICS download
    try:
        await page.evaluate("document.querySelector('[data-testid=save-dates-button]').scrollIntoView({block:'center'})"); await page.wait_for_timeout(500)
        async with page.expect_download(timeout=6000) as d:
            await page.click("[data-testid=save-dates-button]", force=True)
        dl = await d.value
        p = await dl.path(); body = open(p).read()
        rec(f"{key}_ics_download", "BEGIN:VCALENDAR" in body and body.count("BEGIN:VEVENT") >= 5, {"name": dl.suggested_filename, "events": body.count("BEGIN:VEVENT")})
    except Exception as e:
        rec(f"{key}_ics_download", False, str(e)[:200])
    rec(f"{key}_console_errors", len(page.errors) == 0, page.errors[:5])
    await ctx.close()

async def no_guest(b):
    ctx, page = await new(b, 390, 844, True)
    await page.goto(BASE, wait_until="load"); await page.wait_for_timeout(3000)
    L = await page.evaluate("window.__invite.layout()")
    await page.evaluate(f"window.__invite.scrollToY({L['dome'] - 0.55 * L['vh']})"); await page.wait_for_timeout(1000)
    t = await page.evaluate("[(document.querySelector('[data-testid=guest-lantern-text]')||{}).textContent, (document.querySelector('[data-testid=greeting-pill]')||{}).textContent]")
    rec("noguest_with_love", t[0] and "With love" in t[0], t)
    await ctx.close()

async def hashes(b, w, h, mob, key):
    for hsh, exp in [("#mehendi", "mehendi"), ("#reception", "reception"), ("#haldi", "haldi"), ("#nope", None)]:
        ctx, page = await new(b, w, h, mob)
        await page.goto(BASE + "?guest=Priya" + hsh, wait_until="load"); await page.wait_for_timeout(4500)
        r = await page.evaluate("({c: window.__invite.chapter(), y: scrollY})")
        if exp:
            rec(f"{key}_hash_{exp}", r["c"] == exp, r)
            if exp == "reception" and not mob:
                await page.wait_for_timeout(1500)
                await page.screenshot(path=f"{OUT}/{key}-reception.jpg", quality=60, type="jpeg")
        else:
            rec(f"{key}_hash_unknown_top", r["y"] == 0, r)
        await ctx.close()

async def venues(b):
    for w in (360, 390):
        ctx, page = await new(b, w, 800, True)
        await page.goto(BASE, wait_until="load"); await page.wait_for_timeout(3000)
        res = []
        for s in ["haldi", "mehendi", "sangeet", "wedding", "reception"]:
            await page.evaluate(f"window.__invite.scrollToY(window.__invite.chapterPins()['{s}'] ? window.__invite.chapterPins()['{s}'].start + 2 : 0)")
            await page.wait_for_timeout(300)
        res = await page.evaluate("""() => Array.from(document.querySelectorAll('.ch-venue')).map(e => { const lh = parseFloat(getComputedStyle(e).lineHeight) || parseFloat(getComputedStyle(e).fontSize)*1.3; const rects = e.getClientRects(); return {t: e.textContent, lines: rects.length, h: Math.round(e.getBoundingClientRect().height), lh: Math.round(lh), ws: getComputedStyle(e).whiteSpace, overflow: e.getBoundingClientRect().right > innerWidth}})""")
        ok = all(r["lines"] <= 1 and not r["overflow"] for r in res) and len(res) == 5
        rec(f"venue_one_line_{w}", ok, res)
        await ctx.close()

async def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        if which in ("all", "mob"): await first_screen(b, "mobile", 390, 844, True)
        if which in ("all", "desk"): await first_screen(b, "desktop", 1470, 800, False)
        if which in ("all", "misc"):
            await no_guest(b); await hashes(b, 390, 844, True, "mobile"); await hashes(b, 1470, 800, False, "desktop"); await venues(b)
        await b.close()
    json.dump(R, open(f"{OUT}/results_{which}.json", "w"), indent=1)
    print("TOTAL", sum(v["ok"] for v in R.values()), "/", len(R))
asyncio.run(main())
