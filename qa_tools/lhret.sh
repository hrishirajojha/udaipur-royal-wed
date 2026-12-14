#!/bin/bash
# return visit: same Chrome profile, intro flag set, HTTP cache warm, storage not reset
LH=/root/.npm/_npx/8003d8991b0d346b/node_modules/.bin/lighthouse
cd /app/qa_tools/lh
for i in 1 2 3; do
  rm -rf /tmp/lhprof; /usr/local/bin/browser-use-chromium --headless=new --no-sandbox --remote-debugging-port=9333 --user-data-dir=/tmp/lhprof about:blank > /dev/null 2>&1 &
  CP=$!; sleep 2
  python3 - <<'PY'
import asyncio
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b = await p.chromium.connect_over_cdp("http://localhost:9333"); ctx = b.contexts[0]; pg = await ctx.new_page()
        await pg.goto("http://localhost:3010/", wait_until="load"); await pg.evaluate("localStorage.setItem('vt-intro-seen','1')"); await pg.wait_for_timeout(1500); await pg.close()
asyncio.run(m())
PY
  timeout 110 $LH http://localhost:3010/ --port=9333 --disable-storage-reset --quiet --only-categories=performance --output=json --output-path=lh-ret-$i.json > /dev/null 2>&1
  kill $CP; wait $CP 2>/dev/null
  python3 - "$i" <<'PY'
import json, sys
d = json.load(open(f"lh-ret-{sys.argv[1]}.json")); a = d["audits"]
el = a["largest-contentful-paint-element"]["details"]["items"][0]["items"][0]["node"]["selector"][-50:]
print("ret", sys.argv[1], round(d["categories"]["performance"]["score"] * 100), "LCP", round(a["largest-contentful-paint"]["numericValue"]), "FCP", round(a["first-contentful-paint"]["numericValue"]), "TBT", round(a["total-blocking-time"]["numericValue"]), "CLS", round(a["cumulative-layout-shift"]["numericValue"], 4), "KB", round(a["total-byte-weight"]["numericValue"] / 1024), el)
PY
done
