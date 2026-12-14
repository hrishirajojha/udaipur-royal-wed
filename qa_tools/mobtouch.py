import asyncio, json, os, sys
from playwright.async_api import async_playwright
URL = os.environ.get("U", "http://localhost:3010/")
OUT = os.environ.get("OUT", "/app/frontend/public/qa/mobile-audit")
ENGINE = sys.argv[1]

async def tap(pg, sel):
    el = pg.locator(sel).first
    await el.scroll_into_view_if_needed(); await pg.wait_for_timeout(250)
    bb = await el.bounding_box()
    await pg.touchscreen.tap(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
    return {k: round(v) for k, v in bb.items()}

async def main():
    async with async_playwright() as p:
        bt = p.webkit if ENGINE == "webkit" else p.chromium
        b = await (bt.launch() if ENGINE == "webkit" else bt.launch(executable_path="/usr/local/bin/browser-use-chromium"))
        o = dict(p.devices["iPhone 13"]) if ENGINE == "webkit" else dict(is_mobile=True, has_touch=True, device_scale_factor=3)
        o.update(viewport={"width": 390, "height": 844}, accept_downloads=True)
        ctx = await b.new_context(**o)
        await ctx.add_init_script("try{localStorage.setItem('vt-intro-seen','1')}catch(e){}")
        pg = await ctx.new_page(); errs, popups, r = [], [], {}
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e)))
        async def onpage(np):
            try: await np.wait_for_load_state("commit", timeout=4000)
            except Exception: pass
            popups.append(np.url[:160]); await np.close()
        ctx.on("page", lambda np: asyncio.ensure_future(onpage(np)))
        await ctx.route("https://wa.me/**", lambda rt: rt.fulfill(status=200, body="wa"))
        await ctx.route("https://api.whatsapp.com/**", lambda rt: rt.fulfill(status=200, body="wa"))
        await pg.goto(URL + "?guest=Priya#sangeet", wait_until="load"); await pg.wait_for_timeout(2500)
        audio = "() => { const a = document.querySelector('audio'); return a ? { paused: a.paused, t: +a.currentTime.toFixed(2), src: (a.currentSrc || '').split('/').pop() } : null }"
        # player
        sel = "[data-testid=player-play-button], [data-testid=player-play-chip], [data-testid=player-mini-button]"
        vis = [s for s in sel.split(", ") if await pg.locator(s).count() and await pg.locator(s).first.is_visible()]
        r["player_visible_controls"] = vis
        if vis:
            r["player_tap_box"] = await tap(pg, vis[0]); await pg.wait_for_timeout(1500)
            r["audio_after_tap"] = await pg.evaluate(audio)
            r["media_session"] = await pg.evaluate("() => navigator.mediaSession ? { state: navigator.mediaSession.playbackState, title: navigator.mediaSession.metadata && navigator.mediaSession.metadata.title, artwork: navigator.mediaSession.metadata && navigator.mediaSession.metadata.artwork.length } : 'unsupported'")
        # save the dates (.ics)
        try:
            async with pg.expect_download(timeout=4000) as dl:
                r["save_dates_box"] = await tap(pg, "[data-testid=save-dates-button]")
            d = await dl.value; r["save_dates"] = {"file": d.suggested_filename}
        except Exception as e: r["save_dates"] = {"error": str(e)[:120]}
        # whatsapp share (invite + finale)
        for t in ("whatsapp-share-button",):
            popups.clear()
            try:
                r[t + "_box"] = await tap(pg, f"[data-testid={t}]"); await pg.wait_for_timeout(1200)
                r[t] = popups[:1]
            except Exception as e: r[t] = str(e)[:120]
        r["share_native_visible"] = await pg.locator("[data-testid=share-native-button]").count() and await pg.locator("[data-testid=share-native-button]").first.is_visible()
        r["navigator_share"] = await pg.evaluate("typeof navigator.share")
        # chapter jump links
        jumps = await pg.evaluate("[...document.querySelectorAll('[data-testid^=jump-to-]')].map(e => e.dataset.testid)")
        r["jumps"] = {}
        for j in jumps[:5]:
            await tap(pg, f"[data-testid={j}]"); await pg.wait_for_timeout(1200)
            slug = j.replace("jump-to-", "")
            r["jumps"][j] = await pg.evaluate(f"() => {{ const s = document.querySelector('[data-chapter={slug}]') || document.getElementById('{slug}'); return {{ hash: location.hash, top: s ? Math.round(s.getBoundingClientRect().top) : null }} }}")
        # wish input
        await tap(pg, "[data-testid=wish-input]"); await pg.wait_for_timeout(300)
        await pg.keyboard.type("x" * 85)
        r["wish"] = await pg.evaluate("() => { const i = document.querySelector('[data-testid=wish-input]'); const c = document.querySelector('[data-testid=wish-counter]'); return { len: i.value.length, max: i.maxLength, counter: c && c.innerText, focused: document.activeElement === i, fontSize: getComputedStyle(i).fontSize, viewportScale: visualViewport.scale } }")
        await pg.screenshot(path=f"{OUT}/{ENGINE}-390-wish-limit.jpg", quality=60)
        # release a wish -> keepsake share card
        await pg.fill("[data-testid=wish-input]", "Wishing you a lifetime of joy")
        try:
            await tap(pg, "[data-testid=release-lantern-button]"); await pg.wait_for_timeout(3000)
            r["share_card"] = await pg.evaluate("() => Object.fromEntries(['share-card','share-card-image','share-whatsapp-button','share-download-button','share-native-button'].map(t => { const e = document.querySelector(`[data-testid=${t}]`); return [t, !!e && e.getBoundingClientRect().height > 0] }))")
            popups.clear(); await tap(pg, "[data-testid=share-whatsapp-button]"); await pg.wait_for_timeout(1500)
            r["finale_whatsapp_popup"] = popups[:1]
            await pg.screenshot(path=f"{OUT}/{ENGINE}-390-share-card.jpg", quality=60)
        except Exception as e: r["share_card"] = str(e)[:160]
        # replay pill
        await tap(pg, "[data-testid=footer-replay-intro]"); await pg.wait_for_load_state("load"); await pg.wait_for_timeout(1200)
        r["replay"] = await pg.evaluate("() => ({ url: location.pathname + location.search, intro: !!document.getElementById('vt-intro') })")
        # focus order (keyboard) on a fresh return visit
        await pg.goto(URL, wait_until="load"); await pg.wait_for_timeout(1500)
        order = []
        for _ in range(22):
            await pg.keyboard.press("Tab")
            order.append(await pg.evaluate("() => { const e = document.activeElement; if (!e || e === document.body) return 'body'; const s = getComputedStyle(e); return (e.dataset.testid || e.getAttribute('aria-label') || e.tagName) + (s.outlineStyle === 'none' && s.boxShadow === 'none' ? ' [no visible focus?]' : '') }"))
        r["focus_order"] = order
        r["errors"] = errs
        json.dump(r, open(f"{OUT}/touch-{ENGINE}.json", "w"), indent=1); print(json.dumps(r)[:3000])
        await b.close()
asyncio.run(main())
