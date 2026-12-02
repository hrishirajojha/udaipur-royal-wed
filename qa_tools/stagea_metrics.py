import asyncio, io, json, os, statistics
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright

BASE = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/")
EXE = "/usr/local/bin/browser-use-chromium"
VIEWS = {"desktop": (1470, 708), "mobile": (390, 844)}

SCROLL_FPS = """async (speed) => {
  const max = document.documentElement.scrollHeight - innerHeight;
  const ts = [];
  const t0 = performance.now();
  await new Promise((done) => {
    const step = (t) => {
      ts.push(t);
      const y = Math.min(max, (t - t0) / 1000 * speed);
      window.scrollTo(0, y);
      if (y >= max) return done();
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });
  const d = ts.slice(1).map((t, i) => t - ts[i]).sort((a, b) => a - b);
  const med = d[Math.floor(d.length / 2)];
  const p90 = d[Math.floor(d.length * 0.9)];
  return { frames: ts.length, median_fps: +(1000 / med).toFixed(1), p10_fps: +(1000 / p90).toFixed(1), secs: +((ts[ts.length - 1] - ts[0]) / 1000).toFixed(1) };
}"""


async def run(b, key):
    w, h = VIEWS[key]
    ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=key == "mobile", has_touch=key == "mobile")
    page = await ctx.new_page()
    await page.goto(BASE + "?guest=Priya", wait_until="load")
    await page.wait_for_function("window.__invite")
    await page.evaluate("window.__invite.open()")
    await page.wait_for_timeout(600)
    live = {}
    maxy = await page.evaluate("document.documentElement.scrollHeight - innerHeight")
    for pct in range(0, 100, 10):
        await page.evaluate(f"window.__invite.scrollToY({maxy * pct / 100})")
        await page.wait_for_timeout(700)
        a = np.asarray(Image.open(io.BytesIO(await page.screenshot())).convert("L")).astype(int)
        await page.wait_for_timeout(500)
        c = np.asarray(Image.open(io.BytesIO(await page.screenshot())).convert("L")).astype(int)
        live[pct] = round(float((np.abs(a - c) > 12).mean() * 100), 2)
    out = {"liveliness_changed_pct_by_point": live, "static_points": [p for p, v in live.items() if v < 0.05]}
    if key == "mobile":
        cdp = await ctx.new_cdp_session(page)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    await page.evaluate("window.__invite.scrollToY(0)")
    await page.wait_for_timeout(500)
    out["scroll_fps"] = await page.evaluate(SCROLL_FPS, 700)
    out["particles"] = await page.evaluate("window.__invite.particles()")
    # teal seam: strip bottom vs page background
    end = await page.evaluate("window.__invite.layout().height")
    y = await page.evaluate(f"window.__invite.scrollToY({end} - innerHeight / 2)")
    await page.wait_for_timeout(800)
    im = np.asarray(Image.open(io.BytesIO(await page.screenshot())).convert("RGB")).astype(int)
    row = int(round(end - y))
    edge = np.r_[0:20, w - 70:w - 50]
    strip_rows = im[max(0, row - 8):min(h, row)][:, edge].reshape(-1, 3)
    page_rows = im[row:min(h, row + 8)][:, edge].reshape(-1, 3) if row < h else None
    teal = np.array([15, 94, 90])
    def stat(px):
        vals, cnt = np.unique(px, axis=0, return_counts=True)
        top = vals[cnt.argmax()]
        return {"mode": "#%02X%02X%02X" % tuple(top), "share": round(float(cnt.max() / cnt.sum()), 4), "delta": int(np.abs(top - teal).max())}
    out["teal_seam"] = {"boundary_row": row, "strip_side": stat(strip_rows),
                        "page_side": stat(page_rows) if page_rows is not None and len(page_rows) else "n/a: page ends at strip bottom",
                        "html_bg": await page.evaluate("getComputedStyle(document.querySelector('.invite')).backgroundColor")}
    await ctx.close()
    return out


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EXE, args=["--force-color-profile=srgb"])
        res = {k: await run(b, k) for k in VIEWS}
        await b.close()
    print(json.dumps(res, indent=1))


asyncio.run(main())
