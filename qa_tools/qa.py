import asyncio, sys, json, os, statistics
from playwright.async_api import async_playwright
from PIL import Image

BASE = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
EXE = "/usr/local/bin/browser-use-chromium"
QA_DIR = "/app/frontend/public/qa"
TMP = "/app/qa_tools/out"
SETS = {"mobile": (390, 844), "desktop": (1470, 708)}
TEAL = (15, 94, 90)


async def new_page(b, w, h, **kw):
    ctx = await b.new_context(viewport={"width": w, "height": h}, **kw)
    page = await ctx.new_page()
    page.errors = []
    page.on("pageerror", lambda e: page.errors.append(str(e)))
    page.on("dialog", lambda d: (page.errors.append("DIALOG " + d.message), asyncio.ensure_future(d.dismiss())))
    return ctx, page


async def ready(page, q="?guest=Priya"):
    await page.goto(BASE + q, wait_until="networkidle")
    await page.wait_for_function("window.__invite && document.querySelector('.plate-1 img') && document.querySelector('.plate-1 img').complete && !document.querySelector('[data-testid=plate-loader]')")
    await page.evaluate("document.fonts.ready")
    await page.wait_for_timeout(1600)


async def go(page, p, settle=350):
    await page.evaluate(f"window.__invite.scrollToProgress({p})")
    await page.wait_for_timeout(settle)


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def ratio(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


async def gallery(b):
    os.makedirs(QA_DIR, exist_ok=True)
    G = f"{TMP}/gallery"
    os.makedirs(G, exist_ok=True)
    shots = []
    for name, (w, h) in SETS.items():
        ctx, page = await new_page(b, w, h)
        await ready(page)
        for pct in [5, 20, 27, 35, 45, 55, 63, 72, 80, 88, 95]:
            if (await page.evaluate("document.querySelector('[data-testid=gate]').dataset.state")) == "closed":
                await page.evaluate("window.__invite.open()")
                await page.wait_for_timeout(900)
            await go(page, pct / 100, 1000)
            fn = f"{name}-{w}x{h}-{pct:02d}.png"
            await page.screenshot(path=f"{G}/{fn}")
            shots.append({"file": fn, "viewport": f"{w}x{h}", "set": name, "pct": pct,
                          "plate": ("wash" if pct >= 87 else await page.evaluate("__invite.activePlate()")),
                          "measured": round(await page.evaluate("__invite.progress()") * 100, 2)})
        await go(page, 0.86, 900)
        await page.screenshot(path=f"{TMP}/seam-{name}.png")
        im = Image.open(f"{TMP}/seam-{name}.png").convert("RGB")
        crop = im.crop((0, int(h * 0.70), w, h))
        fn = f"seam-{name}-{w}x{h}-85-86.png"
        crop.save(f"{G}/{fn}")
        shots.append({"file": fn, "viewport": f"{w}x{h}", "set": name, "pct": "86 (seam crop, bottom 30%)",
                      "plate": "wash", "measured": round(await page.evaluate("__invite.progress()") * 100, 2)})
        print(name, "errors:", page.errors)
        await ctx.close()
    json.dump(shots, open(f"{TMP}/shots.json", "w"), indent=1)
    import shutil
    for f_ in os.listdir(QA_DIR):
        if f_.endswith(".png"): os.remove(f"{QA_DIR}/{f_}")
    for s_ in shots:
        shutil.copy(f"{G}/{s_['file']}", f"{QA_DIR}/{s_['file']}")
    print(json.dumps(shots, indent=1))


async def seam(b):
    res = {}
    for name, (w, h) in SETS.items():
        ctx, page = await new_page(b, w, h)
        await ready(page)
        await page.evaluate("window.__invite.open()")
        await page.wait_for_timeout(700)
        out = {}
        for p in [0.84, 0.85, 0.855, 0.86, 0.88, 0.92]:
            await go(page, p, 700)
            path = f"{TMP}/seam_{name}_{p}.png"
            await page.screenshot(path=path)
            inv_top = await page.evaluate("document.querySelector('[data-testid=invitation-block]').getBoundingClientRect().top")
            im = Image.open(path).convert("RGB")
            px = im.load()
            y0 = int(h * 0.05) if p >= 0.85 else int(h * 0.2)
            wash_rows = range(y0, min(h, int(inv_top)) if inv_top > 0 else y0, 3)
            inv_rows = range(max(0, int(inv_top) + 1), min(h, int(inv_top) + int(h * 0.035)), 2) if inv_top < h else range(0)
            def stats(rows):
                vals = set()
                md = 0
                for y in rows:
                    for x in range(0, w, 3):
                        c = px[x, y]
                        vals.add(c)
                        md = max(md, max(abs(c[i] - TEAL[i]) for i in range(3)))
                return md, sorted(vals)[:4], len(vals)
            wmd, wv, wn = stats(wash_rows)
            imd, iv, inn = stats(inv_rows)
            out[p] = {"inv_top": round(inv_top), "wash_max_delta": wmd, "wash_colors": [("#%02X%02X%02X" % c) for c in wv], "wash_unique": wn,
                      "inv_max_delta": imd, "inv_colors": [("#%02X%02X%02X" % c) for c in iv], "inv_unique": inn}
        bg = await page.evaluate("[getComputedStyle(document.querySelector('[data-testid=invitation-block]')).backgroundColor, getComputedStyle(document.querySelector('[data-testid=teal-wash]')).backgroundImage]")
        out["computed"] = bg
        res[name] = out
        await ctx.close()
    print(json.dumps(res, indent=1))
    json.dump(res, open(f"{TMP}/seam.json", "w"), indent=1)


async def wipes(b):
    res = {}
    for name, (w, h) in SETS.items():
        ctx, page = await new_page(b, w, h)
        await ready(page)
        await page.evaluate("window.__invite.open()")
        await page.wait_for_timeout(700)
        frames = []
        for start, n in [(0.25, 1), (0.60, 2)]:
            for i in range(15):
                p = round(start + i * 0.005, 4)
                await go(page, p, 250)
                info = await page.evaluate(f"""(() => {{
                  const vis = [1,2,3].filter(k => getComputedStyle(document.querySelector('.plate-'+k)).visibility === 'visible' && +getComputedStyle(document.querySelector('.plate-'+k)).opacity > 0);
                  const r = document.querySelector('[data-testid=wipe-lantern-{n}] .wipe-body').getBoundingClientRect();
                  const lv = getComputedStyle(document.querySelector('[data-testid=wipe-lantern-{n}]')).visibility;
                  return {{vis, top: r.top, bottom: r.bottom, left: r.left, right: r.right, lv}};
                }})()""")
                m = 30
                covered = info["lv"] == "visible" and info["top"] <= -m and info["bottom"] >= h + m and info["left"] <= -m and info["right"] >= w + m
                path = f"{TMP}/wipe_{name}_{n}_{i:02d}.png"
                await page.screenshot(path=path)
                frames.append({"wipe": n, "p": p, "plates": info["vis"], "covered": covered, "top": round(info["top"]), "bottom": round(info["bottom"])})
        bad = []
        for a, c in zip(frames, frames[1:]):
            if a["wipe"] == c["wipe"] and a["plates"] != c["plates"] and not (a["covered"] and c["covered"]):
                bad.append((a, c))
        multi = [f for f in frames if len(f["plates"]) != 1]
        res[name] = {"frames": frames, "violations": bad, "multi_plate_frames": multi}
        print(name, "violations:", len(bad), "multi:", len(multi))
        for f in frames:
            print("  ", f)
        await ctx.close()
    json.dump(res, open(f"{TMP}/wipes.json", "w"), indent=1)


async def contrast(b):
    IVORY = (247, 235, 211)
    MIDNIGHT = (11, 18, 48)
    res = {}
    for name, (w, h) in SETS.items():
        ctx, page = await new_page(b, w, h)
        await ready(page)
        items = {}
        async def measure(label, sel, fg, hide_css, p=None):
            await page.add_style_tag(content=hide_css)
            await page.wait_for_timeout(150)
            box = await page.evaluate(f"(() => {{ const rg = document.createRange(); rg.selectNodeContents(document.querySelector('{sel}')); const r = rg.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }})()")
            path = f"{TMP}/c_{name}_{label}.png"
            await page.screenshot(path=path)
            im = Image.open(path).convert("RGB")
            l, t, r, bt = [int(v) for v in box]
            crop = im.crop((max(0, l), max(0, t), min(w, r), min(h, bt)))
            brightest = max(crop.getdata(), key=lum)
            items[label] = {"box": [l, t, r, bt], "brightest_bg": "#%02X%02X%02X" % brightest, "ratio_vs_brightest": round(ratio(fg, brightest), 2)}
        await measure("names", ".gate-names", IVORY, ".gate-names, .gate-names *{color:transparent !important}")
        await measure("names-amp", ".gate-names .amp", (242, 169, 59), ".gate-names .amp{color:transparent !important}")
        await measure("greeting", ".greeting-pill", IVORY, ".greeting-pill{color:transparent !important}")
        await measure("skip", ".skip-link", IVORY, ".skip-link{color:transparent !important}")
        await measure("button", ".open-button", MIDNIGHT, ".open-button{color:transparent !important}")
        await page.evaluate("window.__invite.open()")
        await page.wait_for_timeout(700)
        await go(page, 0.14, 700)
        await measure("dates", ".dates-line", IVORY, ".dates-line{color:transparent !important}")
        await go(page, 0.24, 700)
        await measure("names-at-24pct", ".gate-names", IVORY, ".gate-names, .gate-names *{color:transparent !important}")
        await go(page, 0.40, 700)
        await measure("caption-invited", ".caption-invited", IVORY, ".caption-invited{color:transparent !important}")
        await go(page, 0.52, 700)
        await measure("caption-venue", ".caption-venue", IVORY, ".caption-venue{color:transparent !important}")
        res[name] = items
        await ctx.close()
    print(json.dumps(res, indent=1))
    json.dump(res, open(f"{TMP}/contrast.json", "w"), indent=1)


async def flows(b):
    out = {}
    w, h = SETS["desktop"]
    ctx, page = await new_page(b, w, h)
    await ready(page)
    for k in ["Space", "PageDown", "ArrowDown", "End"]:
        await page.keyboard.press(k)
    await page.mouse.move(700, 400)
    await page.mouse.wheel(0, 1500)
    await page.wait_for_timeout(600)
    out["locked_scrollY_after_input"] = await page.evaluate("scrollY")
    tabs = 0
    while tabs < 10:
        await page.keyboard.press("Tab")
        tabs += 1
        if await page.evaluate("document.activeElement && document.activeElement.dataset.testid === 'skip-intro-link'"):
            break
    out["tabs_to_skip"] = tabs
    out["skip_focus_outline"] = await page.evaluate("getComputedStyle(document.activeElement).outlineStyle + ' ' + getComputedStyle(document.activeElement).outlineColor")
    await page.screenshot(path=f"{TMP}/skip_focus.png")
    await page.keyboard.press("Enter")
    await page.wait_for_timeout(800)
    out["after_skip"] = await page.evaluate("({y: scrollY, invite_top: document.querySelector('#invite-label').getBoundingClientRect().top, vh: innerHeight, locked: document.documentElement.classList.contains('gate-locked')})")
    await page.screenshot(path=f"{TMP}/after_skip.png")
    y0 = await page.evaluate("scrollY")
    await page.mouse.wheel(0, 600)
    await page.wait_for_timeout(700)
    y1 = await page.evaluate("scrollY")
    await page.mouse.wheel(0, -2500)
    await page.wait_for_timeout(1500)
    y2 = await page.evaluate("scrollY")
    out["wheel_after_skip"] = {"start": y0, "down": y1, "up": y2, "progress_after_up": await page.evaluate("__invite.progress()")}
    await ctx.close()

    ctx, page = await new_page(b, w, h)
    await ready(page)
    await page.evaluate("window.__invite.open()")
    await page.wait_for_timeout(600)
    await go(page, 0.45, 800)
    before = await page.evaluate("({set: __invite.plateSet(), p: __invite.progress(), plate: __invite.activePlate()})")
    await page.set_viewport_size({"width": 390, "height": 844})
    await page.wait_for_timeout(2000)
    mid = await page.evaluate("({set: __invite.plateSet(), p: __invite.progress(), plate: __invite.activePlate(), img: document.querySelector('.plate-2 img') && document.querySelector('.plate-2 img').currentSrc})")
    await page.screenshot(path=f"{TMP}/resize_mobile.png")
    await page.set_viewport_size({"width": 1440, "height": 900})
    await page.wait_for_timeout(2000)
    back = await page.evaluate("({set: __invite.plateSet(), p: __invite.progress(), plate: __invite.activePlate(), img: document.querySelector('.plate-2 img') && document.querySelector('.plate-2 img').currentSrc})")
    await page.screenshot(path=f"{TMP}/resize_desktop.png")
    out["resize"] = {"before": before, "to_390": mid, "back_1440": back}
    await page.evaluate("window.__invite.scrollToProgress(0.7)")
    await page.wait_for_timeout(500)
    await page.reload(wait_until="networkidle")
    await page.wait_for_timeout(1500)
    out["reload"] = await page.evaluate("({y: scrollY, state: document.querySelector('[data-testid=gate]').dataset.state, btn: getComputedStyle(document.querySelector('[data-testid=open-button]')).visibility})")
    await ctx.close()

    for (vw, vh) in [(390, 844), (768, 1024), (1440, 900), (1920, 1080)]:
        ctx, page = await new_page(b, vw, vh)
        await ready(page, "")
        await page.evaluate("window.__invite.open()")
        await page.wait_for_timeout(500)
        mx = 0
        for p in [0, 0.1, 0.27, 0.3, 0.45, 0.62, 0.75, 0.9, 1.0]:
            await go(page, p, 150)
            mx = max(mx, await page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"))
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(300)
        mx = max(mx, await page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"))
        out[f"overflow_{vw}x{vh}"] = {"overflow_px": mx, "set": await page.evaluate("__invite.plateSet()")}
        if vw == 768:
            await page.screenshot(path=f"{TMP}/tablet_end.png")
        await ctx.close()

    for q, exp in [("?guest=Priya", "Dear Priya & family"), ("", "Dear Guest"), ("?guest=Sharma%20Family", "Dear Sharma Family"),
                   ("?guest=the%20mehtas%20and%20family", "Dear The Mehtas And Family"), ("?guest=priya%20%26%20rahul", "Dear Priya & Rahul & family"),
                   ("?guest=", "Dear Guest"), ("?guest=%20%20", "Dear Guest"), ("?guest=" + "a" * 60, None),
                   ("?guest=<img src=x onerror=alert(1)>", None), ("?guest=<script>alert(1)</script>", None)]:
        ctx, page = await new_page(b, 390, 844)
        await page.goto(BASE + q, wait_until="networkidle")
        await page.wait_for_selector("[data-testid=greeting-pill]")
        await page.wait_for_timeout(800)
        txt = await page.inner_text("[data-testid=greeting-pill]")
        inj = await page.evaluate("document.querySelectorAll('.greeting-pill *').length + document.querySelectorAll('img[src=x], body script:not([src])').length")
        pill_overflow = await page.evaluate("(() => { const r = document.querySelector('.greeting-pill').getBoundingClientRect(); return r.left < 0 || r.right > innerWidth; })()")
        out.setdefault("greeting", []).append({"q": q[:50], "text": txt, "ok": (txt == exp) if exp else True, "injected": inj, "dialogs_errors": page.errors, "pill_overflow": pill_overflow})
        await ctx.close()

    ctx, page = await new_page(b, 390, 844, reduced_motion="reduce")
    await ready(page)
    await page.evaluate("window.__invite.open()")
    await page.wait_for_timeout(500)
    rm = {}
    for p in [0.2, 0.29, 0.45, 0.64, 0.8, 0.95]:
        await go(page, p, 300)
        rm[p] = await page.evaluate("({t1: getComputedStyle(document.querySelector('.plate-1 .plate-inner')).transform, t3: getComputedStyle(document.querySelector('.plate-3 .plate-inner')).transform, lantern: getComputedStyle(document.querySelector('[data-testid=wipe-lantern-1]')).visibility, water: document.querySelectorAll('.water').length, plate: __invite.activePlate()})")
        await page.screenshot(path=f"{TMP}/reduced_{p}.png")
    out["reduced"] = rm
    await ctx.close()
    print(json.dumps(out, indent=1, default=str))
    json.dump(out, open(f"{TMP}/flows.json", "w"), indent=1, default=str)


LOAD_JS = """
window.__t = {};
(function poll(){
  const img = document.querySelector('.plate-1 img');
  const names = document.querySelector('[data-testid=gate-names]');
  if (img && img.complete && img.naturalWidth > 0 && names && names.getBoundingClientRect().height > 0 && !document.querySelector('[data-testid=plate-loader]')) {
    window.__t.visible = performance.now();
    return;
  }
  requestAnimationFrame(poll);
})();
"""


async def load(b):
    res = {}
    for name, (w, h), throttle in [("mobile", (390, 844), True), ("desktop", (1440, 900), False)]:
        runs = []
        for i in range(3):
            ctx = await b.new_context(viewport={"width": w, "height": h})
            page = await ctx.new_page()
            await page.add_init_script(LOAD_JS)
            cdp = await ctx.new_cdp_session(page)
            await cdp.send("Network.enable")
            pass
            if throttle:
                await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 170, "downloadThroughput": 9_000_000 / 8, "uploadThroughput": 3_000_000 / 8})
                await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
            reqs = []
            page.on("request", lambda r: reqs.append(r.url) if "/plates/" in r.url else None)
            await page.goto(BASE + "?guest=Priya", wait_until="commit")
            await page.wait_for_function("window.__t && window.__t.visible", timeout=60000)
            t = await page.evaluate("window.__t.visible")
            lcp = await page.evaluate("new Promise(r => new PerformanceObserver(l => { const e = l.getEntries(); r(e[e.length-1].startTime); }).observe({type: 'largest-contentful-paint', buffered: true}))")
            await page.wait_for_timeout(400)
            early = list(reqs)
            runs.append({"visible_ms": round(t), "lcp_ms": round(lcp), "plate_requests_at_visible": [u.split('/')[-1] for u in early]})
            await ctx.close()
        res[name] = {"runs": runs, "median_visible_ms": statistics.median([r["visible_ms"] for r in runs])}
    print(json.dumps(res, indent=1))
    json.dump(res, open(f"{TMP}/load{os.environ.get('QA_TAG','')}.json", "w"), indent=1)


async def main():
    os.makedirs(TMP, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EXE, args=["--force-color-profile=srgb", "--autoplay-policy=no-user-gesture-required"])
        for mode in sys.argv[1:]:
            await globals()[mode](b)
        await b.close()

if __name__ == "__main__":
    asyncio.run(main())
