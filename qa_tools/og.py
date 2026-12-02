import asyncio, os, sys
from playwright.async_api import async_playwright

# Usage: python3 og.py <strip base url path> <art crop top px> ; renders /app/frontend/public/og/og-image.jpg (1200x630)
BASE = os.environ.get("QA_BASE", "https://udaipur-royal-wed--4lnqkn5w.preview.emergentagent.com/").rstrip("/")
STRIP = sys.argv[1] if len(sys.argv) > 1 else "/strip-placeholder/"
TOP = int(sys.argv[2]) if len(sys.argv) > 2 else 300
EXE = "/usr/local/bin/browser-use-chromium"
K = 1200 / 1792

HTML = f"""<!doctype html><html><head>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@1,300&family=Tenor+Sans&display=block" rel="stylesheet">
<style>
html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#0b1230}}
.art{{position:absolute;left:0;top:{-TOP * K:.1f}px;width:1200px}}
.art img{{display:block;width:1200px}}
.scrim{{position:absolute;inset:0 0 auto 0;height:330px;background:linear-gradient(rgba(11,18,48,.88),rgba(11,18,48,.6) 60%,rgba(11,18,48,0))}}
h1{{position:absolute;top:70px;left:0;right:0;margin:0;text-align:center;font:italic 300 118px/1 'Cormorant Garamond',serif;color:#F7EBD3;
text-shadow:0 0 18px rgba(11,18,48,.85),0 2px 30px rgba(11,18,48,.7)}}
h1 span{{color:#F2A93B;padding:0 .04em}}
p{{position:absolute;top:222px;left:50%;transform:translateX(-50%);margin:0;padding:9px 22px;font:16px 'Tenor Sans',sans-serif;letter-spacing:.18em;color:#F7EBD3;
background:rgba(11,18,48,.8);border:1px solid rgba(201,162,75,.6);border-radius:999px;white-space:nowrap}}
</style></head><body>
<div class="art"><img src="{BASE}{STRIP}strip-01.webp"><img src="{BASE}{STRIP}strip-02.webp"></div>
<div class="scrim"></div><h1>Kabir <span>&amp;</span> Ira</h1><p>12 – 14 February 2027 · Udaipur</p>
</body></html>"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EXE)
        page = await b.new_page(viewport={"width": 1200, "height": 630})
        await page.goto(BASE + "/og/", wait_until="commit")
        await page.set_content(HTML, wait_until="networkidle")
        await page.wait_for_function("[...document.images].every(i => i.complete && i.naturalWidth)")
        await page.evaluate("document.fonts.ready")
        await page.screenshot(path="/app/frontend/public/og/og-image.jpg", type="jpeg", quality=88)
        await b.close()


asyncio.run(main())
