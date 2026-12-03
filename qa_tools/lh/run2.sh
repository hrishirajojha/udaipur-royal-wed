#!/bin/bash
# Lighthouse mobile (default: simulated slow 4G + 4x CPU), N runs against $1, outputs lh-$2-$i.json
for i in $(seq 1 ${3:-3}); do
  CHROME_PATH=/usr/local/bin/browser-use-chromium npx --yes lighthouse@12 "$1" --quiet --chrome-flags="--headless=new --no-sandbox" --only-categories=performance $EXTRA --output=json --output-path=lh-$2-$i.json > /dev/null 2>&1
done
python3 - "$2" "${3:-3}" <<'PY'
import json, sys, statistics
tag, n = sys.argv[1], int(sys.argv[2])
rows = []
for i in range(1, n + 1):
    d = json.load(open(f"lh-{tag}-{i}.json")); a = d["audits"]
    items = a["network-requests"]["details"]["items"]
    urls = [it["url"] for it in items]
    dup = sorted({u for u in urls if urls.count(u) > 1})
    js = sum(it.get("transferSize", 0) for it in items if it.get("resourceType") == "Script")
    rows.append({"score": round(d["categories"]["performance"]["score"] * 100), "lcp": round(a["largest-contentful-paint"]["numericValue"]), "tbt": round(a["total-blocking-time"]["numericValue"]),
                 "cls": round(a["cumulative-layout-shift"]["numericValue"], 3), "kb": round(a["total-byte-weight"]["numericValue"] / 1024), "js_kb": round(js / 1024), "dups": dup,
                 "lcp_el": (a.get("largest-contentful-paint-element", {}).get("details", {}).get("items", [{}])[0].get("items", [{}])[0].get("node", {}).get("snippet", ""))[:120]})
med = {k: statistics.median([r[k] for r in rows]) for k in ("score", "lcp", "tbt", "cls", "kb", "js_kb")}
print(json.dumps({"runs": rows, "median": med}, indent=1))
PY
