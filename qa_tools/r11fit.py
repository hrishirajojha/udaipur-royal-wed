import asyncio, sys
from playwright.async_api import async_playwright
R = "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/?guest=Priya"
CHK = """(() => { const o = {}; const ov = e => e.scrollWidth > e.clientWidth + 1;
 o.cd = [...document.querySelectorAll('.cd-unit')].map(u => { const l = u.querySelector('.cd-label'), a = u.querySelector('svg') || u; const lr = l.getBoundingClientRect(), ar = a.getBoundingClientRect(); return [l.textContent, Math.round(lr.width), Math.round(ar.width), lr.left >= ar.left - 0.5 && lr.right <= ar.right + 0.5] });
 const np = document.querySelector('[data-testid=now-playing]'); const pill = np && (np.querySelector('.np-pill') || np.firstElementChild); 
 o.player = pill ? { h: Math.round(pill.getBoundingClientRect().height), w: Math.round(pill.getBoundingClientRect().width), overflow: [...pill.querySelectorAll('.np-now,.np-title,.np-sub,.np-spotify')].filter(ov).map(e => e.className) } : null;
 o.wraps = [...document.querySelectorAll('.inv-label,.inv-heading,.inv-meta,.event-name,.ch-name,.ch-when,.ch-dress-label,.inv-action,.finale .kicker,.finale .btn,.mw-brand,.mw-cta,.np-now,.np-title')].filter(e => { const r = e.getBoundingClientRect(); const lh = parseFloat(getComputedStyle(e).lineHeight) || parseFloat(getComputedStyle(e).fontSize) * 1.3; return r.height > lh * 1.6 && e.textContent.trim().length < 40 }).map(e => e.className.toString().slice(0, 20) + ':' + e.textContent.trim().slice(0, 24) + ':' + Math.round(e.getBoundingClientRect().height));
 const vw = innerWidth; o.edge = [...document.querySelectorAll('.invite p, .invite span, .invite a, .invite button, .invite h1, .invite h2, .invite h3, .invite li')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && (r.left < 2 || r.right > vw - 2) && getComputedStyle(e).visibility !== 'hidden' && !e.closest('.layer,.sky-layer,.journey-strip,.boot-strip,.strip,.np-label,.np-vinyl,.myl,svg') }).map(e => e.className.toString().slice(0, 24) + ':' + e.textContent.trim().slice(0, 16)).slice(0, 10);
 o.H = document.documentElement.scrollHeight; return o })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        for w, h, ph in ((320, 700, True), (360, 780, True), (390, 844, True), (1470, 800, False)):
            pg = await (await b.new_context(viewport={"width": w, "height": h}, is_mobile=ph, has_touch=ph)).new_page()
            await pg.goto(R, wait_until="load"); await pg.wait_for_timeout(3000)
            if not ph: await pg.evaluate("window.__invite.mountChapters && window.__invite.mountChapters()"); await pg.wait_for_timeout(1500)
            print(w, await pg.evaluate(CHK))
        await b.close()
asyncio.run(main())
