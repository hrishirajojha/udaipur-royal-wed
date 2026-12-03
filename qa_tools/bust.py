# Cache-bust the two unhashed static scripts in public/index.html with their content hashes.
import hashlib, re
P = "/app/frontend/public/"
s = open(P + "index.html").read()
for name, pat in (("boot-sky.js", r'src="/boot-sky\.js(\?v=[0-9a-f]+)?"'), ("vendor/fireworks.js", r'src="/vendor/fireworks\.js(\?v=[0-9a-f]+)?"')):
    h = hashlib.sha256(open(P + name, "rb").read()).hexdigest()[:10]
    s = re.sub(pat, f'src="/{name}?v={h}"', s)
open(P + "index.html", "w").write(s)
print(re.findall(r'src="/(?:boot-sky|vendor/fireworks)\.js[^"]*"', s))
