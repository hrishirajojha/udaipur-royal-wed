#!/bin/bash
# usage: lh3.sh URL TAG  -> 3 sequential Lighthouse mobile runs, summary lines
LH=/root/.npm/_npx/8003d8991b0d346b/node_modules/.bin/lighthouse
cd /app/qa_tools/lh
for i in 1 2 3; do
  timeout 110 $LH "$1" --quiet --chrome-path=/usr/local/bin/browser-use-chromium --chrome-flags="--headless=new --no-sandbox" --only-categories=performance --output=json --output-path=lh-$2-$i.json > /dev/null 2>&1
  python3 - "$2" "$i" <<'PY'
import json, sys
t, i = sys.argv[1], sys.argv[2]
d = json.load(open(f"lh-{t}-{i}.json")); a = d["audits"]
el = a["largest-contentful-paint-element"]["details"]["items"][0]["items"][0]["node"]["selector"][-45:]
sub = {x["subpart"]: round(x["duration"]) for x in a["lcp-breakdown-insight"]["details"]["items"][0]["items"]} if "lcp-breakdown-insight" in a else {}
print(t, i, round(d["categories"]["performance"]["score"] * 100), "LCP", round(a["largest-contentful-paint"]["numericValue"]), "FCP", round(a["first-contentful-paint"]["numericValue"]), "TBT", round(a["total-blocking-time"]["numericValue"]), "CLS", round(a["cumulative-layout-shift"]["numericValue"], 4), "KB", round(a["total-byte-weight"]["numericValue"] / 1024), el, sub)
PY
done
