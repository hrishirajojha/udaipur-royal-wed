import asyncio, pathlib
import markdown
from playwright.async_api import async_playwright

SRC = pathlib.Path("/app/memory/product/assets/envelope-ref/envelope-intro-masterprompt.md")
OUT = pathlib.Path("/app/frontend/public/downloads/vihaan-tara-envelope-intro-masterprompt.pdf")
FONTS = "file:///app/frontend/public/fonts"
body = markdown.markdown(SRC.read_text(encoding="utf-8"), extensions=["extra", "sane_lists"])

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: "CG"; src: url({FONTS}/cormorant-garamond-normal-500.woff2) format("woff2"); font-weight: 500; }}
@font-face {{ font-family: "CG"; src: url({FONTS}/cormorant-garamond-italic-500.woff2) format("woff2"); font-weight: 500; font-style: italic; }}
@page {{ size: A4; margin: 22mm 20mm 22mm 20mm; background: #FBF6EC; }}
html {{ background: #FBF6EC; }}
body {{ margin: 0; color: #2b2128; font: 10.6pt/1.58 "Bitstream Charter", "DejaVu Serif", serif; }}
h1, h2, h3 {{ font-family: "CG", "Bitstream Charter", serif; font-weight: 500; color: #3A1F3D; line-height: 1.15; break-after: avoid; }}
h1 {{ font-size: 27pt; margin: 0 0 8pt; padding-bottom: 10pt; border-bottom: 1.2pt solid #B8913A; }}
h2 {{ font-size: 17pt; margin: 20pt 0 6pt; padding-bottom: 4pt; border-bottom: .6pt solid #B8913A; }}
h3 {{ font-size: 13.5pt; margin: 14pt 0 4pt; }}
hr {{ border: 0; border-top: 1pt solid #B8913A; margin: 16pt 0; }}
p {{ margin: 0 0 7pt; }}
ul, ol {{ margin: 0 0 8pt; padding-left: 16pt; }}
li {{ margin: 0 0 4pt; }}
li::marker {{ color: #B8913A; }}
strong {{ color: #3A1F3D; }}
code {{ font: 8.9pt "DejaVu Sans Mono", monospace; background: #F1E7D3; color: #4a2d4c; padding: .5pt 3pt; border-radius: 2pt; }}
pre {{ background: #F1E7D3; padding: 8pt 10pt; border-left: 2pt solid #B8913A; white-space: pre-wrap; }}
pre code {{ background: none; padding: 0; }}
table {{ border-collapse: collapse; margin: 6pt 0 10pt; }} td, th {{ border: .5pt solid #d8c7a0; padding: 3pt 6pt; }}
blockquote {{ margin: 0 0 8pt; padding-left: 10pt; border-left: 2pt solid #B8913A; color: #4b3b45; }}
</style></head><body>{body}</body></html>"""

async def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path("/tmp/masterprompt.html"); tmp.write_text(html, encoding="utf-8")
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        pg = await b.new_page()
        await pg.goto(tmp.as_uri(), wait_until="load")
        await pg.evaluate("document.fonts.ready")
        await pg.pdf(path=str(OUT), format="A4", print_background=True, prefer_css_page_size=True,
                     display_header_footer=True, header_template="<span></span>",
                     footer_template='<div style="width:100%;text-align:center;font:8pt Charter,serif;color:#B8913A"><span class="pageNumber"></span> / <span class="totalPages"></span></div>')
        await b.close()
    print(OUT, OUT.stat().st_size)
asyncio.run(main())
