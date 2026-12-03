import asyncio, json, os, sys
from playwright.async_api import async_playwright

ROOT = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
OUT = os.environ.get("QA_OUT", "/tmp/qa_pass1b")
os.makedirs(OUT, exist_ok=True)
SIZES = {"desktop": (1470, 800), "mobile": (390, 844)}
SLUGS = ["haldi", "mehendi", "sangeet", "wedding", "reception"]
# Contrast of copy against what is actually painted behind it (hero/text hidden).
CONTRAST = """async (slug) => {
  const sec = document.querySelector(`[data-chapter=${slug}]`);
  const els = [...sec.querySelectorAll('.ch-name, .ch-when, .ch-dress')];
  const ink = getComputedStyle(els[0]).color.match(/\\d+/g).map(Number);
  return els.map((e) => { const r = e.getBoundingClientRect(); return { t: e.className, box: [r.left, r.top, r.width, r.height].map(Math.round) }; }).concat([{ ink }]);
}"""


async def run(b, key, only):
    w, h = SIZES[key]
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=key == "mobile", has_touch=key == "mobile", reduced_motion="reduce" if only == "reduced" else "no-preference")
    page = await ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: m.type == "error" and errs.append(m.text))
    await page.goto(ROOT + "?guest=Priya", wait_until="load")
    await page.wait_for_function("window.__invite && window.__invite.chapterPins")
    await page.wait_for_timeout(2600)
    await page.evaluate("window.__invite.skip()")
    await page.wait_for_timeout(2500)
    pins = await page.evaluate("window.__invite.mountChapters().then(() => window.__invite.chapterPins())")
    res = {"chapters": {}, "errors": errs}
    for s in SLUGS:
        red = s not in pins
        st = pins[s]["start"] if not red else await page.evaluate(f"document.querySelector('[data-chapter={s}]').getBoundingClientRect().top + scrollY")
        if only == "mid1":
            for y in (st - h * 0.9, st - h * 0.32):
                await page.evaluate(f"window.__invite.scrollToY({y})")
                await page.wait_for_timeout(900)
            await page.wait_for_timeout(1200)
            await page.screenshot(path=f"{OUT}/{key}-{s}-entering.jpg", quality=72, type="jpeg")
        for y in (st - h * 0.45, st + (0 if red else h * 0.4)):
            await page.evaluate(f"window.__invite.scrollToY({y})")
            await page.wait_for_timeout(700)
        await page.evaluate(f"window.__invite.scrollToY({st + (0 if red else h * 0.42)})")
        await page.wait_for_timeout(2200)
        tag = f"{key}{'-reduced' if only == 'reduced' else ''}-{s}"
        await page.screenshot(path=f"{OUT}/{tag}-mid.jpg", quality=72, type="jpeg")
        p = await page.evaluate("window.__invite.particles()")
        res["chapters"][s] = {"at": await page.evaluate("window.__invite.chapter()"), "movers": p.get("chapters", {}).get(s), "maxMovers": p.get("chaptersMax", {}).get(s), "text": await page.evaluate(CONTRAST, s)}
        # backdrop only, for contrast sampling
        await page.evaluate(f"document.querySelector('[data-chapter={s}]').classList.add('qa-bg-only')")
        await page.add_style_tag(content=".qa-bg-only .ch-copy, .qa-bg-only .ch-hero, .qa-bg-only .bd-fx { visibility: hidden !important }")
        await page.wait_for_timeout(200)
        await page.screenshot(path=f"/tmp/qa_pass1b_bg/{tag}.png")
        await page.evaluate(f"document.querySelector('[data-chapter={s}]').classList.remove('qa-bg-only')")
    await ctx.close()
    return res


async def main():
    os.makedirs("/tmp/qa_pass1b_bg", exist_ok=True)
    keys = sys.argv[1].split(",")
    only = sys.argv[2] if len(sys.argv) > 2 else ""
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        out = {k: await run(b, k, only) for k in keys}
        await b.close()
    print(json.dumps(out))

asyncio.run(main())
