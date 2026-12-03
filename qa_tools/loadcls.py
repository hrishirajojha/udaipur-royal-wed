import asyncio, json, os, sys
from playwright.async_api import async_playwright
ROOT = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com")
INIT = """window.__ls = []; new PerformanceObserver(l => l.getEntries().forEach(e => window.__ls.push({ t: Math.round(e.startTime), v: +e.value.toFixed(4), input: e.hadRecentInput,
  src: (e.sources || []).map(s => { const n = s.node; let d = '?'; if (n) { d = n.nodeType === 1 ? n.tagName + (n.id ? '#' + n.id : '') + '.' + String(n.className || '').split(' ').slice(0, 3).join('.') + (n.dataset && n.dataset.testid ? '[' + n.dataset.testid + ']' : '') : '#text'; let p = n.parentElement, k = 0; while (p && k < 3) { d += ' < ' + p.tagName + (p.id ? '#' + p.id : '') + '.' + String(p.className || '').split(' ')[0]; p = p.parentElement; k++; } }
    const r = (x) => [x.x, x.y, x.width, x.height].map(Math.round); return d + ' ' + JSON.stringify([r(s.previousRect), r(s.currentRect)]); }) }))).observe({ type: 'layout-shift', buffered: true });"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h, mob in ((390, 844, True), (1470, 800, False)):
            for run in range(int(os.environ.get("RUNS", 3))):
                ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1)
                pg = await ctx.new_page(); await pg.add_init_script(INIT)
                await pg.goto(ROOT + "/?guest=Priya", wait_until="load"); await pg.wait_for_timeout(4000)
                ls = await pg.evaluate("window.__ls")
                print(f"{w}x{h} run{run}", "CLS", round(sum(e['v'] for e in ls if not e['input']), 4), [e for e in ls if e['v'] > 0.001])
                await ctx.close()
        await b.close()
asyncio.run(main())
