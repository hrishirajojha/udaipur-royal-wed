import asyncio, json, sys
from playwright.async_api import async_playwright
from PIL import Image
from qa import EXE, TMP, SETS, new_page, ready, go, lum, ratio

TEAL = (15, 94, 90)

FRAME_JS = """
window.__rec = [];
(function loop(){
  const op = n => { const e = document.querySelector('.plate-'+n); const cs = getComputedStyle(e); return cs.visibility === 'hidden' ? 0 : +cs.opacity; };
  const sw = n => { const e = document.querySelector('[data-testid=wipe-lantern-'+n+']'); return e && getComputedStyle(e).visibility !== 'hidden'; };
  const fronts = n => { const e = document.querySelector('[data-testid=wipe-lantern-'+n+']'); if (!e) return 0; let c = 0; e.querySelectorAll('.lw-front').forEach(l => { const r = l.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight) c++; }); return c; };
  window.__rec.push({p: __invite.progress(), o: [op(1), op(2), op(3)], s1: sw(1), s2: sw(2), f1: fronts(1), f2: fronts(2)});
  if (window.__recOn) requestAnimationFrame(loop);
})();
"""


async def wheel_runs(b):
    out = {}
    for name, (w, h) in SETS.items():
        runs = []
        for run in range(3):
            for kind in ["fast", "reverse"]:
                ctx, page = await new_page(b, w, h)
                await ready(page)
                await page.evaluate("window.__invite.open()")
                await page.wait_for_timeout(500)
                await page.mouse.move(w // 2, h // 2)
                for wi, (a, c) in enumerate([(0.18, 0.36), (0.54, 0.72)]):
                    await go(page, a, 900)
                    await page.evaluate("window.__recOn = true;" + FRAME_JS)
                    D = await page.evaluate("(() => { const st = document.querySelector('[data-testid=journey]').offsetHeight - innerHeight; return st; })()")
                    dist = int((c - a) * D)
                    if kind == "fast":
                        for _ in range(4):
                            await page.mouse.wheel(0, dist / 4)
                            await page.wait_for_timeout(16)
                    else:
                        mid = int(dist * 0.55)
                        await page.mouse.wheel(0, mid)
                        await page.wait_for_timeout(350 + run * 150)
                        await page.mouse.wheel(0, -int(dist * 0.4))
                        await page.wait_for_timeout(300)
                        await page.mouse.wheel(0, int(dist * 0.6))
                    await page.wait_for_timeout(1600)
                    rec = await page.evaluate("window.__recOn = false; window.__rec")
                    k = wi + 1
                    viol = 0
                    for prev, cur in zip(rec, rec[1:]):
                        changed = any(abs(x - y) > 0.001 for x, y in zip(prev["o"], cur["o"]))
                        if changed and not cur[f"s{k}"]:
                            viol += 1
                    minfront = min([r[f"f{k}"] for r in rec if 0 < r["o"][k] < 1] or [None]) if any(0 < r["o"][k] < 1 for r in rec) else None
                    runs.append({"run": run + 1, "kind": kind, "wipe": k, "frames": len(rec), "uncovered_plate_changes": viol, "min_front_lanterns_during_crossfade": minfront})
                await ctx.close()
        out[name] = runs
    return out


async def plate2_values(b):
    out = {}
    for name, (w, h) in SETS.items():
        ctx, page = await new_page(b, w, h)
        await ready(page)
        await page.evaluate("window.__invite.open()")
        vals = {}
        for p in [0.35, 0.40, 0.45, 0.50, 0.55]:
            await go(page, p, 700)
            vals[p] = await page.evaluate("(() => { const e = document.querySelector('.plate-2 .plate-inner'); const cs = getComputedStyle(e); const m = new DOMMatrix(cs.transform); return {scale: +m.a.toFixed(4), translateY_px: +m.f.toFixed(1), translateY_pct: +(m.f / e.offsetHeight * 100).toFixed(2), origin: cs.transformOrigin}; })()")
        out[name] = vals
        await ctx.close()
    return out


def teal_only(path, w, h):
    im = Image.open(path).convert("RGB").resize((w // 2, h // 2))
    md = 0
    for c in im.getdata():
        d = max(abs(c[i] - TEAL[i]) for i in range(3))
        if d > md:
            md = d
            if md > 20:
                return False, md
    return True, md


async def teal_measure(b):
    out = {}
    for name, (w, h) in SETS.items():
        ctx, page = await new_page(b, w, h)
        await ready(page)
        await page.evaluate("window.__invite.open()")
        step = 0.0025
        p = 0.80
        flat = []
        while p <= 1.0001:
            await go(page, round(p, 4), 120)
            path = f"{TMP}/teal_{name}.png"
            await page.screenshot(path=path)
            ok, md = teal_only(path, w, h)
            if ok:
                flat.append(round(p, 4))
            p += step
        D_screens = await page.evaluate("(document.querySelector('[data-testid=journey]').offsetHeight - innerHeight) / innerHeight")
        await go(page, 0.9995, 500)
        a = await page.evaluate("document.querySelector('[data-testid=monogram-overlay]').getBoundingClientRect().top")
        await go(page, 1.0, 500)
        bb = await page.evaluate("({inv: document.querySelector('[data-testid=monogram]').getBoundingClientRect().top, invVis: getComputedStyle(document.querySelector('[data-testid=monogram]')).visibility, ovVis: getComputedStyle(document.querySelector('[data-testid=monogram-overlay]')).visibility})")
        out[name] = {"teal_only_frames": flat, "teal_only_screens": round(len(flat) * step * D_screens, 3), "journey_scroll_screens": round(D_screens, 2),
                     "overlay_top_at_99.95": round(a, 2), "page_monogram_top_at_100": round(bb["inv"], 2), "vis_at_100": bb}
        await ctx.close()
    return out


async def damask_align(b):
    out = {}
    for name, (w, h) in SETS.items():
        ctx, page = await new_page(b, w, h)
        await ready(page)
        await page.evaluate("window.__invite.open()")
        res = []
        for p in [0.93, 0.96, 0.99]:
            await go(page, p, 600)
            top = await page.evaluate("document.querySelector('[data-testid=invitation-block]').getBoundingClientRect().top")
            await page.screenshot(path=f"{TMP}/dam_a.png")
            await page.add_style_tag(content=".invitation{background:transparent !important}.invitation .damask{visibility:hidden !important}.invitation .inv-column,.invitation .inv-heading,.invitation .event-cards{visibility:hidden !important}#dm{}")
            await page.wait_for_timeout(200)
            await page.screenshot(path=f"{TMP}/dam_b.png")
            await page.evaluate("document.querySelectorAll('style').forEach(s => { if (s.textContent.includes('#dm{}')) s.remove(); })")
            A = Image.open(f"{TMP}/dam_a.png").convert("RGB").load()
            B = Image.open(f"{TMP}/dam_b.png").convert("RGB").load()
            t = int(top)
            md = 0
            for y in range(max(0, t - 20), min(h, t + 30)):
                for x in range(0, w, 2):
                    md = max(md, max(abs(A[x, y][i] - B[x, y][i]) for i in range(3)))
            res.append({"p": p, "inv_top": round(top, 1), "max_delta_across_edge_band": md})
        out[name] = res
        await ctx.close()
    return out


async def seam(b):
    out = {}
    for name, (w, h) in SETS.items():
        ctx, page = await new_page(b, w, h)
        await ready(page)
        await page.evaluate("window.__invite.open()")
        res = {}
        for p in [0.86, 0.875, 0.885, 0.9, 0.95]:
            await go(page, p, 600)
            await page.add_style_tag(content=".damask,.stage-damask,.mono-overlay,.monogram,.inv-column,.inv-heading,.event-cards{visibility:hidden !important}")
            await page.wait_for_timeout(150)
            top = await page.evaluate("document.querySelector('[data-testid=invitation-block]').getBoundingClientRect().top")
            await page.screenshot(path=f"{TMP}/seam2.png")
            im = Image.open(f"{TMP}/seam2.png").convert("RGB")
            cols = set(im.getdata())
            res[p] = {"inv_top": round(top), "unique_colours": sorted("#%02X%02X%02X" % c for c in cols)[:5], "max_delta": max(max(abs(c[i] - TEAL[i]) for i in range(3)) for c in cols)}
            await page.reload(wait_until="networkidle")
            await ready(page)
            await page.evaluate("window.__invite.open()")
        out[name] = res
        await ctx.close()
    return out


async def amp(b):
    out = {}
    for (w, h) in [(1440, 900), (1470, 708), (390, 844)]:
        ctx, page = await new_page(b, w, h)
        await ready(page)
        box = await page.evaluate("(() => { const rg = document.createRange(); rg.selectNodeContents(document.querySelector('.gate-names .amp')); const r = rg.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })()")
        await page.screenshot(path=f"{TMP}/amp_a.png")
        await page.add_style_tag(content=".gate-names .amp{color:transparent !important}")
        await page.wait_for_timeout(200)
        await page.screenshot(path=f"{TMP}/amp_b.png")
        A = Image.open(f"{TMP}/amp_a.png").convert("RGB").load()
        B = Image.open(f"{TMP}/amp_b.png").convert("RGB").load()
        l, t, r, bt = [int(v) for v in box]
        mask = set()
        for y in range(t, bt):
            for x in range(l, r):
                if max(abs(A[x, y][i] - B[x, y][i]) for i in range(3)) > 40:
                    for dy in range(-3, 4):
                        for dx in range(-3, 4):
                            mask.add((x + dx, y + dy))
        bg = [B[x, y] for (x, y) in mask if 0 <= x < w and 0 <= y < h]
        brightest = max(bg, key=lum)
        box_brightest = max((B[x, y] for y in range(t, bt) for x in range(l, r)), key=lum)
        out[f"{w}x{h}"] = {"glyph_band_brightest_bg": "#%02X%02X%02X" % brightest, "ratio_vs_glyph_band_brightest": round(ratio((242, 169, 59), brightest), 2),
                           "ratio_vs_whole_box_brightest": round(ratio((242, 169, 59), box_brightest), 2)}
        await ctx.close()
    return out


async def glyph_ratio(page, sel, fg, w, h, hide_css, dil=1):
    box = await page.evaluate(f"(() => {{ const rg = document.createRange(); rg.selectNodeContents(document.querySelector('{sel}')); const r = rg.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }})()")
    await page.screenshot(path=f"{TMP}/g_a.png")
    await page.add_style_tag(content=hide_css + "#gx{}")
    await page.wait_for_timeout(200)
    await page.screenshot(path=f"{TMP}/g_b.png")
    await page.evaluate("document.querySelectorAll('style').forEach(s => { if (s.textContent.includes('#gx{}')) s.remove(); })")
    A = Image.open(f"{TMP}/g_a.png").convert("RGB").load()
    B = Image.open(f"{TMP}/g_b.png").convert("RGB").load()
    l, t, r, bt = [max(0, int(box[0])), max(0, int(box[1])), min(w, int(box[2])), min(h, int(box[3]))]
    mask = set()
    for y in range(t, bt):
        for x in range(l, r):
            if max(abs(A[x, y][i] - B[x, y][i]) for i in range(3)) > 40:
                for dy in range(-dil, dil + 1):
                    for dx in range(-dil, dil + 1):
                        mask.add((x + dx, y + dy))
    bg = [B[x, y] for (x, y) in mask if 0 <= x < w and 0 <= y < h]
    if not bg:
        return None
    return round(ratio(fg, max(bg, key=lum)), 2)


async def captions(b):
    out = {}
    for name, (w, h) in SETS.items():
        ctx, page = await new_page(b, w, h)
        await ready(page)
        await page.evaluate("window.__invite.open()")
        await go(page, 0.48, 900)
        inv = await glyph_ratio(page, ".caption-invited span", (242, 169, 59), w, h, ".caption-invited span{visibility:hidden !important}")
        ven = await glyph_ratio(page, ".caption-venue", (247, 235, 211), w, h, ".caption-venue{color:transparent !important}")
        out[name] = {"you_are_invited_marigold_vs_brightest_bg_under_glyph": inv, "venue_vs_brightest_bg": ven}
        await ctx.close()
    return out


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EXE, args=["--force-color-profile=srgb"])
        res = {}
        for m in sys.argv[1:]:
            res[m] = await globals()[m](b)
            print(m, json.dumps(res[m], indent=1))
        await b.close()
        try:
            old = json.load(open(f"{TMP}/rev1.json"))
        except Exception:
            old = {}
        old.update(res)
        json.dump(old, open(f"{TMP}/rev1.json", "w"), indent=1)

asyncio.run(main())
