import asyncio, json, os
from playwright.async_api import async_playwright
ROOT = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
OUT = os.environ.get("QA_OUT", "/app/qa_tools/out_open")
os.makedirs(OUT, exist_ok=True)
# Holds each shutter flash on its first frame so a screenshot can catch the 120ms flash.
HOLD = """new MutationObserver((ms) => { for (const m of ms) for (const n of m.addedNodes) if (n.classList && n.classList.contains('shutter-flash')) {
  n.style.animationPlayState = 'paused'; window.__flashes = (window.__flashes || 0) + 1; const rm = n.remove.bind(n); n.remove = () => setTimeout(rm, 1500); } })
  .observe(document.documentElement, { childList: true, subtree: true });"""


async def run(b, key, w, h, mob):
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
    page = await ctx.new_page()
    await page.add_init_script(f"document.addEventListener('DOMContentLoaded', () => {{ {HOLD} }});")
    await page.goto(ROOT + "?guest=Priya", wait_until="load")
    await page.wait_for_timeout(2000)
    r = {}
    if mob:
        await page.tap("[data-testid=opening-sky]", position={"x": 120, "y": 300})
    else:
        await page.mouse.click(1100, 260)
    await page.wait_for_selector(".shutter-flash", state="attached", timeout=3000)
    await page.wait_for_timeout(60)
    await page.screenshot(path=f"{OUT}/{key}-2-first-tap-flash.jpg", quality=80, type="jpeg")
    r["first_tap_flashes"] = await page.evaluate("window.__flashes || 0")
    await page.wait_for_timeout(1700)
    await page.evaluate("window.__invite.mountChapters()")
    await page.evaluate("document.querySelector('[data-testid=wish-card]').scrollIntoView({block: 'center'})")
    await page.wait_for_timeout(900)
    await page.fill("[data-testid=wish-input]", "Rooftop chai at sunrise")
    await page.click("[data-testid=release-lantern-button]")
    await page.wait_for_function("(window.__flashes || 0) >= 2", timeout=12000)
    await page.wait_for_timeout(60)
    await page.screenshot(path=f"{OUT}/{key}-6-share-card-shutter.jpg", quality=80, type="jpeg")
    await page.wait_for_timeout(1800)
    await page.screenshot(path=f"{OUT}/{key}-7-share-card-after.jpg", quality=80, type="jpeg")
    r["finale"] = await page.evaluate("window.__invite.finaleState()")
    r["flashes_total"] = await page.evaluate("window.__flashes || 0")
    await ctx.close()
    return r


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        out = {"mobile": await run(b, "mobile", 390, 844, True), "desktop": await run(b, "desktop", 1470, 800, False)}
        await b.close()
    print(json.dumps(out))
asyncio.run(main())
