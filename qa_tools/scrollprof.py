import asyncio, json, collections, os, glob, bisect
from playwright.async_api import async_playwright
ROOT = "http://localhost:3010/?guest=Priya"
B64 = {c: i for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")}
def vlq(seg):
    out, v, sh = [], 0, 0
    for ch in seg:
        d = B64[ch]; v += (d & 31) << sh
        if d & 32: sh += 5
        else:
            out.append(-(v >> 1) if v & 1 else v >> 1); v = sh = 0
    return out
MAPS = {}
def load_map(name):
    if name in MAPS: return MAPS[name]
    fs = glob.glob(f"/app/frontend/build/static/js/{name}.map")
    if not fs: MAPS[name] = None; return None
    m = json.load(open(fs[0])); lines = []; src = line = col = 0
    for l in m["mappings"].split(";"):
        gc = 0; segs = []
        for seg in l.split(","):
            if not seg: continue
            v = vlq(seg); gc += v[0]
            if len(v) >= 4: src += v[1]; line += v[2]; col += v[3]; segs.append((gc, src, line))
        lines.append(segs)
    MAPS[name] = (m["sources"], lines); return MAPS[name]
def where(url, ln, cn):
    name = url.split("/")[-1].split("?")[0]
    mp = load_map(name)
    if not mp or ln >= len(mp[1]): return name
    segs = mp[1][ln]; i = bisect.bisect_right([s[0] for s in segs], cn) - 1
    if i < 0: return name
    s = segs[i]; return mp[0][s[1]].split("/")[-1] + ":" + str(s[2] + 1)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/local/bin/browser-use-chromium")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
        pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        await pg.route(lambda u: "emergent.sh" in u, lambda r: r.abort())
        await pg.goto(ROOT, wait_until="load"); await pg.wait_for_timeout(5000)
        await cdp.send("Profiler.enable"); await cdp.send("Profiler.setSamplingInterval", {"interval": 500}); await cdp.send("Profiler.start")
        for i in range(int(os.environ.get("N", 34))):
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 200, "y": 650}]})
            for k in range(1, 11):
                await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": 200, "y": 650 - 50 * k}]}); await asyncio.sleep(0.03)
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); await pg.wait_for_timeout(250)
        prof = (await cdp.send("Profiler.stop"))["profile"]
        nodes = {n["id"]: n for n in prof["nodes"]}; parent = {}
        for n in prof["nodes"]:
            for c in n.get("children", []): parent[c] = n["id"]
        def name(sid):
            cf = nodes[sid]["callFrame"]; u = cf["url"]
            return (cf["functionName"] or "(anon)") + "@" + (where(u, cf["lineNumber"], cf["columnNumber"]) if u else "native")
        def stack(sid):
            out = []
            while sid in nodes: out.append(sid); sid = parent.get(sid)
            return out
        runs, cur = [], []
        for sid, d in zip(prof["samples"], prof["timeDeltas"]):
            if nodes[sid]["callFrame"]["functionName"] == "(idle)":
                if cur and sum(x[1] for x in cur) > 40000: runs.append(cur)
                cur = []
            else: cur.append((sid, d))
        runs.sort(key=lambda r: -sum(x[1] for x in r))
        for r in runs[:8]:
            selfc, incl = collections.Counter(), collections.Counter()
            for sid, d in r:
                selfc[name(sid)] += d
                for s2 in set(name(x) for x in stack(sid)): incl[s2] += d
            print("RUN", round(sum(x[1] for x in r) / 1000), "ms | self", [(k, round(v / 1000)) for k, v in selfc.most_common(5)])
            print("    incl", [(k, round(v / 1000)) for k, v in incl.most_common(12) if "(root)" not in k][:9])
        await b.close()
asyncio.run(main())
