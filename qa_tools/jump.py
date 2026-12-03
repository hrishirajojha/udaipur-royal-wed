import asyncio, json, os, sys, time
from playwright.async_api import async_playwright
ROOT = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com") + "/?guest=Priya"
STEP = int(os.environ.get("STEP", 260))
CPU = float(os.environ.get("CPU", 4))
VIDEO = os.environ.get("VIDEO")
INIT = """window.__ls = []; window.__lt = []; window.__sy = [];
new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) window.__ls.push({ t: Math.round(e.startTime), v: +e.value.toFixed(4), y: Math.round(scrollY),
  src: (e.sources || []).map(s => { const n = s.node; return n ? (n.id ? '#' + n.id : n.nodeName + '.' + String(n.className || '').split(' ').slice(0, 2).join('.')) + ' ' + JSON.stringify([s.previousRect.y, s.currentRect.y, s.previousRect.height, s.currentRect.height].map(Math.round)) : '?' }) }); })).observe({ type: 'layout-shift', buffered: true });
new PerformanceObserver(l => l.getEntries().forEach(e => window.__lt.push([Math.round(e.startTime), Math.round(e.duration), Math.round(scrollY)]))).observe({ type: 'longtask', buffered: true });
addEventListener('scroll', () => window.__sy.push([Math.round(performance.now()), Math.round(scrollY), document.documentElement.scrollHeight]), { passive: true });"""
async def drag(cdp, x, y0, y1, steps=10):
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y0}]})
    for k in range(1, steps + 1):
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y0 + (y1 - y0) * k / steps}]})
        await asyncio.sleep(0.03)
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        DESK = os.environ.get("DESK")
        kw = dict(viewport={"width": 1470, "height": 800}) if DESK else dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
        ctx = await b.new_context(**kw)
        pg = await ctx.new_page()
        cons = []
        pg.on("console", lambda m: cons.append(f"{m.type}: {m.text[:160]}") if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: cons.append("pageerror: " + str(e)[:160]))
        await pg.add_init_script(INIT)
        if os.environ.get("BLOCK"): await pg.route(lambda u: "emergent.sh" in u, lambda r: r.abort())
        cdp = await ctx.new_cdp_session(pg)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": CPU})
        frames = []
        if VIDEO:
            async def on_frame(ev):
                frames.append((ev["metadata"]["timestamp"], ev["data"]))
                try: await cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
                except Exception: pass
            cdp.on("Page.screencastFrame", lambda ev: asyncio.ensure_future(on_frame(ev)))
            await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 80, "maxWidth": 780, "maxHeight": 1688, "everyNthFrame": 1})
        await pg.goto(ROOT, wait_until="load"); await pg.wait_for_timeout(4000)
        h0 = await pg.evaluate("document.documentElement.scrollHeight")
        lenis = await pg.evaluate("[document.documentElement.className, document.body.className, window.__invite && window.__invite.lenis && window.__invite.lenis()]")
        t0 = time.time()
        down = []
        for i in range(400):
            y = await pg.evaluate("scrollY"); H = await pg.evaluate("document.documentElement.scrollHeight - innerHeight")
            if y >= H - 2: break
            if DESK: await pg.mouse.move(700, 400); await pg.mouse.wheel(0, STEP); await pg.wait_for_timeout(int(os.environ.get("PAUSE", 250)))
            else: await drag(cdp, 200, 600, 600 - STEP); await pg.wait_for_timeout(int(os.environ.get("PAUSE", 250)))
            down.append(await pg.evaluate("scrollY"))
        await pg.wait_for_timeout(1500)
        hb = await pg.evaluate("document.documentElement.scrollHeight")
        mark = await pg.evaluate("performance.now()")
        up = []
        for i in range(0 if os.environ.get("DOWNONLY") else 400):
            y = await pg.evaluate("scrollY")
            if y <= 1: break
            if DESK: await pg.mouse.wheel(0, -STEP); await pg.wait_for_timeout(250)
            else: await drag(cdp, 200, 250, 250 + STEP); await pg.wait_for_timeout(250)
            up.append(await pg.evaluate("scrollY"))
        await pg.wait_for_timeout(1500)
        ht = await pg.evaluate("document.documentElement.scrollHeight")
        ls = await pg.evaluate("window.__ls"); lt = await pg.evaluate("window.__lt"); sy = await pg.evaluate("window.__sy")
        # self-jumps: scroll events that go the wrong way
        jd = [(a, b2) for a, b2 in zip(sy, sy[1:]) if b2[0] < mark and b2[1] < a[1] - 1]
        ju = [(a, b2) for a, b2 in zip(sy, sy[1:]) if a[0] > mark and b2[1] > a[1] + 1]
        out = {"lenis_classes": lenis, "heights": [h0, hb, ht], "cls_total": round(sum(e["v"] for e in ls), 4), "shifts": sorted(ls, key=lambda e: -e["v"])[:25],
               "longtasks_over50": [x for x in lt if x[1] > 50], "jumps_down": jd[:10], "jumps_up": ju[:10], "n_scroll_events": len(sy), "secs": round(time.time() - t0), "console": cons[:20]}
        json.dump({**out, "scroll_log": sy}, open(os.environ.get("OUT", "/app/qa_tools/jump-out.json"), "w"))
        print(json.dumps({k: out[k] for k in ("heights", "cls_total", "shifts")}))
        if VIDEO:
            await cdp.send("Page.stopScreencast")
            import base64, io as _io, imageio_ffmpeg, numpy as np
            from PIL import Image
            fps = 30; frames.sort(); t0 = frames[0][0]; size = Image.open(_io.BytesIO(base64.b64decode(frames[0][1]))).size
            size = (size[0] // 2 * 2, size[1] // 2 * 2)
            w = imageio_ffmpeg.write_frames(VIDEO, size, fps=fps, codec="libx264", pix_fmt_out="yuv420p", quality=7, macro_block_size=2)
            w.send(None); k = 0; n = int((frames[-1][0] - t0) * fps) + 1
            cur = None
            for f in range(n):
                t = t0 + f / fps
                while k < len(frames) and frames[k][0] <= t:
                    cur = np.asarray(Image.open(_io.BytesIO(base64.b64decode(frames[k][1]))).convert("RGB").resize(size)); k += 1
                if cur is not None: w.send(np.ascontiguousarray(cur))
            w.close(); print("VIDEO", VIDEO, len(frames), "frames", round(n / fps, 1), "s")
        await ctx.close()
        await b.close()
asyncio.run(main())
