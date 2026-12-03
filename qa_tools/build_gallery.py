import json, html, os
from datetime import datetime, timezone

TMP = "/app/qa_tools/out"
QA = "/app/frontend/public/qa"
shots = json.load(open(f"{TMP}/shots.json"))
seam = json.load(open(f"{TMP}/seam.json"))
load = json.load(open(f"{TMP}/load.json"))
wipes = json.load(open(f"{TMP}/wipes.json"))
contrast = json.load(open(f"{TMP}/contrast.json"))

def card(s):
    pct = s["pct"]
    label = f"{s['viewport']} · {pct}%" if isinstance(pct, int) else f"{s['viewport']} · {pct}"
    plate = s["plate"]
    if plate != "wash":
        sub = f"{s['set']} set · plate {plate} · measured progress {s['measured']}%"
    elif isinstance(pct, int):
        sub = f"{s['set']} set · plate 3 hidden under teal wash, invitation rising · measured progress {s['measured']}%"
    else:
        sub = f"{s['set']} set · wash/invitation boundary · measured progress {s['measured']}%"
    cls = "shot desk" if s["set"] == "desktop" else "shot"
    return f'''<figure class="{cls}"><a href="{s['file']}" target="_blank" rel="noopener"><img src="{s['file']}" alt="{html.escape(label)}" loading="lazy"></a><figcaption><b>{html.escape(label)}</b><span>{html.escape(sub)}</span></figcaption></figure>'''

rows = []
for name in ["mobile", "desktop"]:
    for p, v in seam[name].items():
        if p == "computed":
            continue
        inv = (", ".join(v["inv_colors"]) + f" (max Δ {v['inv_max_delta']})") if v["inv_colors"] else "not on screen yet"
        rows.append(f"<tr><td>{name}</td><td>{float(p)*100:.1f}%</td><td>{', '.join(v['wash_colors'])} (max Δ {v['wash_max_delta']})</td><td>{inv}</td></tr>")

lrows = "".join(f"<tr><td>{k}</td><td>{v['median_visible_ms']} ms</td><td>{', '.join(str(r['visible_ms']) for r in v['runs'])}</td></tr>" for k, v in load.items())
wrows = "".join(f"<tr><td>{k}</td><td>{len(v['frames'])}</td><td>{len(v['violations'])}</td><td>{len(v['multi_plate_frames'])}</td></tr>" for k, v in wipes.items())
crows = "".join(f"<tr><td>{s}</td><td>{k}</td><td>{x['ratio_vs_brightest']}:1</td></tr>" for s, v in contrast.items() for k, x in v.items())

page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>QA · Vihaan &amp; Tara · Phase 1</title>
<style>
body{{margin:0;background:#0B1230;color:#F7EBD3;font:16px/1.5 Georgia,serif;padding:32px 20px 80px}}
h1{{font-weight:400;font-size:28px;margin:0 0 4px}} h2{{font-weight:400;font-size:18px;margin:44px 0 14px;color:#F2A93B}}
p.meta{{opacity:.75;margin:0 0 20px;font-size:14px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:18px;align-items:start}}
.grid.d{{grid-template-columns:repeat(auto-fill,minmax(420px,1fr))}}
figure{{margin:0;background:#1C2760;border-radius:10px;overflow:hidden}} figure img{{display:block;width:100%;height:auto;background:#000}}
figcaption{{padding:10px 12px;font-size:13px}} figcaption b{{display:block;font-size:15px}} figcaption span{{opacity:.75}}
table{{border-collapse:collapse;font-size:14px;margin:6px 0}} td,th{{border:1px solid rgba(247,235,211,.2);padding:6px 10px;text-align:left}}
</style></head><body>
<h1>QA gallery · Phase 1 · The Cinematic Journey</h1>
<p class="meta">Real Chromium screenshots via window.__invite.scrollToProgress(p) after opening the gate, ?guest=Priya. Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}. Not linked from the invitation.</p>
<h2>Mobile set · 390×844</h2><div class="grid">{''.join(card(s) for s in shots if s['set']=='mobile')}</div>
<h2>Desktop set · 1440×900</h2><div class="grid d">{''.join(card(s) for s in shots if s['set']=='desktop')}</div>
<h2>Seam sampling (wash vs invitation background, target #0F5E5A)</h2>
<table><tr><th>set</th><th>progress</th><th>wash pixels</th><th>invitation background pixels</th></tr>{''.join(rows)}</table>
<h2>Lantern wipe coverage (frames every 0.5% through 25–32% and 60–67%)</h2>
<table><tr><th>set</th><th>frames</th><th>swap outside full cover</th><th>frames with 2 plates visible</th></tr>{wrows}</table>
<h2>Load: plate 1 + names visible (median of 3 cold loads)</h2>
<table><tr><th>set</th><th>median</th><th>runs (ms)</th></tr>{lrows}</table>
<p class="meta">Mobile: CDP throttle 9 Mbps / 170 ms RTT / CPU 4×. Desktop: unthrottled.</p>
<h2>Contrast (text colour vs brightest pixel behind the glyph box)</h2>
<table><tr><th>set</th><th>element</th><th>ratio</th></tr>{crows}</table>
</body></html>'''
open(f"{QA}/index.html", "w").write(page)
print("ok", len(shots))
