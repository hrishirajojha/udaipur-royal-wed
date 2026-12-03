import asyncio, json, os, sys
from playwright.async_api import async_playwright
ROOT = os.environ.get("ROOT", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com")
INIT = """window.__ls = []; new PerformanceObserver(l => l.getEntries().forEach(e => window.__ls.push({ t: Math.round(e.startTime), v: +e.value.toFixed(4), input: e.hadRecentInput,
  src: (e.sources || []).map(s => { const n = s.node; let d = '?'; if (n) { d = n.nodeType === 1 ? n.tagName + (n.id ? '#' + n.id : '') + '.' + String(n.className || '').split(' ').slice(0, 3).join('.') + (n.dataset && n.dataset.testid ? '[' + n.dataset.testid + ']' : '') : '#text'; let p = n.parentElement, k = 0; while (p && k < 3) { d += ' < ' + p.tagName + (p.id ? '#' + p.id : '') + '.' + String(p.className || '').split(' ')[0]; p = p.parentElement; k++; } }
    const r = (x) => [x.x, x.y, x.width, x.height].map(Math.round); return d + ' ' + JSON.stringify([r(s.previousRect), r(s.currentRect)]); }) }))).observe({ type: 'layout-shift', buffered: true });"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h, mob in ((390, 844, True),):
            for run in range(int(os.environ.get("RUNS", 5))):
                ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob, device_scale_factor=3)
                pg = await ctx.new_page(); await pg.add_init_script(INIT)
                cdp = await ctx.new_cdp_session(pg)
                await cdp.send("Network.enable"); await cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
                await cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 400, "downloadThroughput": 400 * 1000 / 8, "uploadThroughput": 400 * 1000 / 8})
                await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 6})
                await pg.goto(ROOT + "/?guest=Priya", wait_until="commit", timeout=120000); await pg.wait_for_timeout(int(os.environ.get("WAIT", 8000)))
                ls = await pg.evaluate("window.__ls")
                st = await pg.evaluate("[Math.round((performance.getEntriesByName('first-contentful-paint')[0]||{}).startTime||-1), !!window.__invite, getComputedStyle(document.getElementById('boot-track')||document.body).visibility, !!document.querySelector('.invite')]")
                print(f"{w}x{h} run{run}", "fcp,ready,vis,react", st, "CLS", round(sum(e['v'] for e in ls), 4), [e for e in ls if e['v'] > 0.001])
                await ctx.close()
        await b.close()
asyncio.run(main())
