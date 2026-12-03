import os, shutil, sys
src, dst, title = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(dst, exist_ok=True)
files = sorted(f for f in os.listdir(src) if f.endswith((".jpg", ".png")))
for f in files:
    shutil.copy(os.path.join(src, f), os.path.join(dst, f))
def label(f):
    return f.rsplit(".", 1)[0].replace("-", " · ")
groups = {}
for f in files:
    groups.setdefault(f.split("-")[0], []).append(f)
html = [f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>{title}</title>",
        "<style>body{background:#0b1230;color:#f7ebd3;font:15px/1.5 system-ui;margin:24px}h1{font-weight:400}h2{color:#c9a24b;font-weight:400;margin-top:36px}.g{display:flex;flex-wrap:wrap;gap:18px}figure{margin:0}img{display:block;max-height:420px;border:1px solid #c9a24b55}figcaption{font-size:13px;margin-top:6px;color:#e8d9b8}a{color:#e8c77a}</style>",
        f"<h1>{title}</h1>"]
for g, fs in groups.items():
    html.append(f"<h2>{g}</h2><div class=g>")
    for f in fs:
        html.append(f"<figure><a href='{f}'><img src='{f}' loading=lazy alt='{label(f)}'></a><figcaption>{label(f)}</figcaption></figure>")
    html.append("</div>")
open(os.path.join(dst, "index.html"), "w").write("".join(html))
print(len(files))
