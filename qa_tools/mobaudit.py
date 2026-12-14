import asyncio, json, os, sys
from playwright.async_api import async_playwright

URL = os.environ.get("U", "http://localhost:3010/")
OUT = os.environ.get("OUT", "/app/frontend/public/qa/mobile-audit"); os.makedirs(OUT, exist_ok=True)
ENGINE, W, H, DPR = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
TAG = f"{ENGINE}-{W}x{H}"

DOM = r"""() => {
  const vis = e => { const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return null; let n = e; while (n && n.nodeType === 1) { const s = getComputedStyle(n); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return null; n = n.parentElement } return r };
  const name = e => (e.getAttribute('data-testid') || e.getAttribute('aria-label') || e.className && String(e.className).slice(0, 40) || e.tagName).toString();
  const txt = e => [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
  const sy = scrollY;
  // tap targets
  const taps = [...document.querySelectorAll('a[href], button, input, select, textarea, [role=button], summary, label[for]')].map(e => { const r = vis(e); return r && { e, n: name(e), w: Math.round(r.width), h: Math.round(r.height), x: r.left, y: r.top + sy, r } }).filter(Boolean);
  const small = taps.filter(t => t.w < 44 || t.h < 44).map(t => `${t.n} ${t.w}x${t.h}`);
  let close = [];
  for (let i = 0; i < taps.length; i++) for (let j = i + 1; j < taps.length; j++) { const a = taps[i], b = taps[j]; if (a.e.contains(b.e) || b.e.contains(a.e)) continue;
    const ax = a.x + a.w / 2, ay = a.y + a.h / 2, bx = b.x + b.w / 2, by = b.y + b.h / 2;
    const gx = Math.abs(ax - bx) - (a.w + b.w) / 2, gy = Math.abs(ay - by) - (a.h + b.h) / 2;
    if (gx < 8 && gy < 8 && Math.max(gx, gy) >= -1) close.push(`${a.n} / ${b.n} gap ${Math.round(Math.max(gx, gy))}px`) }
  // unlabeled controls
  const unlabeled = taps.filter(t => { const e = t.e; const lab = e.getAttribute('aria-label') || e.getAttribute('aria-labelledby') || e.title || (e.innerText || '').trim() || e.getAttribute('alt') || (e.labels && e.labels.length) || e.getAttribute('placeholder'); return !lab }).map(t => t.n);
  // fonts, contrast, line length
  const lum = c => { const v = c.map(x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4) }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2] };
  const rgba = s => { const m = s.match(/[\d.]+/g); if (!m) return null; return [+m[0], +m[1], +m[2], m[3] === undefined ? 1 : +m[3]] };
  const bgOf = e => { let n = e; while (n && n.nodeType === 1) { const s = getComputedStyle(n); if (s.backgroundImage && s.backgroundImage !== 'none') return { img: true }; const c = rgba(s.backgroundColor); if (c && c[3] > .85) return { c }; n = n.parentElement } return { c: [255, 255, 255, 1] } };
  const fonts = { lt12: [], lt14: [], lt16body: [] }, contrast = [], lines = [], inputs = [];
  let minFont = 99;
  for (const e of document.querySelectorAll('body *')) {
    const t = txt(e); if (t.length < 2) continue; const r = vis(e); if (!r) continue;
    const s = getComputedStyle(e), fs = parseFloat(s.fontSize); minFont = Math.min(minFont, fs);
    const sample = `${fs}px "${t.slice(0, 38)}"`;
    if (fs < 12) fonts.lt12.push(sample); else if (fs < 14) fonts.lt14.push(sample);
    if (fs < 16 && t.length > 60) fonts.lt16body.push(sample);
    const fg = rgba(s.color), bg = bgOf(e);
    if (fg && bg.c) { const a = fg[3] * (+s.opacity || 1); const mix = fg.slice(0, 3).map((v, i) => v * a + bg.c[i] * (1 - a)); const L1 = lum(mix), L2 = lum(bg.c);
      const ratio = (Math.max(L1, L2) + .05) / (Math.min(L1, L2) + .05); const large = fs >= 24 || (fs >= 18.66 && +s.fontWeight >= 700);
      if (ratio < (large ? 3 : 4.5)) contrast.push(`${ratio.toFixed(2)} ${fs}px "${t.slice(0, 30)}"`) }
    if (t.length > 120 && ['P', 'LI', 'DIV', 'SPAN'].includes(e.tagName)) { const lh = parseFloat(s.lineHeight) || fs * 1.4; const n = Math.max(1, Math.round(r.height / lh)); lines.push(Math.round(t.length / n)) }
  }
  for (const e of document.querySelectorAll('input, textarea, select')) { const s = getComputedStyle(e); inputs.push({ n: name(e), type: e.type, fs: parseFloat(s.fontSize), maxlength: e.maxLength, inputmode: e.inputMode, autocomplete: e.autocomplete, enterkeyhint: e.enterKeyHint }) }
  const uniq = a => [...new Set(a)];
  return { doc: { scrollW: document.documentElement.scrollWidth, innerW: innerWidth, height: document.documentElement.scrollHeight },
    taps: { total: taps.length, under44: uniq(small), closePairs: uniq(close).slice(0, 25), unlabeled: uniq(unlabeled) },
    fonts: { min: minFont, lt12: uniq(fonts.lt12).slice(0, 20), lt12n: fonts.lt12.length, lt14: uniq(fonts.lt14).slice(0, 20), lt14n: fonts.lt14.length, lt16body: uniq(fonts.lt16body).slice(0, 12) },
    contrast: uniq(contrast).slice(0, 25), contrastN: contrast.length, lineChars: { n: lines.length, max: Math.max(0, ...lines), over75: lines.filter(x => x > 75).length }, inputs }
}"""

OVER = r"""() => { const W = innerWidth, out = []; for (const e of document.querySelectorAll('body *')) { const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1 || r.bottom < 0 || r.top > innerHeight) continue;
  if (r.right > W + 1 || r.left < -1) { let n = e, clipped = false; while (n = n.parentElement) { const s = getComputedStyle(n); if (s.overflowX !== 'visible' || s.overflow === 'hidden' || s.clipPath !== 'none') { const pr = n.getBoundingClientRect(); if (pr.right <= W + 1 && pr.left >= -1) { clipped = true; break } } } if (!clipped) out.push(`${(e.getAttribute('data-testid') || String(e.className).slice(0, 30) || e.tagName)} ${Math.round(r.left)}..${Math.round(r.right)}`) } }
  return { scrollW: document.documentElement.scrollWidth, overflow: [...new Set(out)].slice(0, 8) } }"""

async def main():
    async with async_playwright() as p:
        bt = p.webkit if ENGINE == "webkit" else p.chromium
        b = await (bt.launch() if ENGINE == "webkit" else bt.launch(executable_path="/usr/local/bin/browser-use-chromium"))
        touch = W < 1000
        ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=DPR, is_mobile=touch, has_touch=touch)
        await ctx.add_init_script("""try{localStorage.setItem('vt-intro-seen','1')}catch(e){}
          window.__cls = 0; window.__shifts = []; new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) { window.__cls += e.value; if (e.value > .001) window.__shifts.push([Math.round(e.startTime), +e.value.toFixed(4), (e.sources || []).map(s => s.node && (s.node.className || s.node.nodeName)).join('|').slice(0, 60)]) } })).observe({ type: 'layout-shift', buffered: true });""")
        pg = await ctx.new_page(); errs = []
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL, wait_until="load"); await pg.wait_for_timeout(2500)
        await pg.screenshot(path=f"{OUT}/{TAG}-00.jpg", quality=60)
        H0 = await pg.evaluate("document.documentElement.scrollHeight")
        overflow, step, i, shot = {}, int(H * .8), 0, 1
        y = 0
        while y < H0 and i < 80:
            await pg.evaluate(f"window.scrollTo(0, {y})"); await pg.wait_for_timeout(260)
            o = await pg.evaluate(OVER)
            if o["overflow"] or o["scrollW"] > W: overflow[y] = o
            if i % 3 == 2 and shot < 10:
                await pg.screenshot(path=f"{OUT}/{TAG}-{shot:02d}.jpg", quality=60); shot += 1
            y += step; i += 1
            H0 = await pg.evaluate("document.documentElement.scrollHeight")
        await pg.screenshot(path=f"{OUT}/{TAG}-{shot:02d}-end.jpg", quality=60)
        dom = await pg.evaluate(DOM)
        # address-bar show/hide: shrink the viewport by 56px (bar shown) and back; how far does content move?
        await pg.evaluate("window.scrollTo(0, Math.round(document.documentElement.scrollHeight * .35))"); await pg.wait_for_timeout(400)
        probe = "() => { const els = [...document.querySelectorAll('h1,h2,h3,p')].filter(e => { const r = e.getBoundingClientRect(); return r.top > 0 && r.top < innerHeight }); return els.slice(0, 3).map(e => Math.round(e.getBoundingClientRect().top + scrollY)) }"
        before = await pg.evaluate(probe); hb = await pg.evaluate("document.documentElement.scrollHeight")
        await pg.set_viewport_size({"width": W, "height": H - 56}); await pg.wait_for_timeout(500)
        after = await pg.evaluate(probe); ha = await pg.evaluate("document.documentElement.scrollHeight")
        await pg.set_viewport_size({"width": W, "height": H}); await pg.wait_for_timeout(300)
        res = await pg.evaluate("() => ({ cls: +window.__cls.toFixed(4), shifts: window.__shifts.slice(0, 8), bytes: Math.round(performance.getEntriesByType('resource').reduce((a, e) => a + (e.transferSize || 0), 0) / 1024), mode: document.documentElement.classList.contains('is-butter') ? 'butter' : 'full', canvases: document.querySelectorAll('canvas').length })")
        res.update(tag=TAG, errors=errs[:6], overflow=overflow, dom=dom, addressBar={"doc_height_delta": ha - hb, "content_top_delta": [a - b_ for a, b_ in zip(after, before)]})
        json.dump(res, open(f"{OUT}/{TAG}.json", "w"), indent=1)
        print(json.dumps({k: res[k] for k in ("tag", "mode", "cls", "bytes", "canvases", "errors", "addressBar")}), "overflow-steps", len(overflow))
        await b.close()
asyncio.run(main())
