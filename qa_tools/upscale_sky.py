import base64, json, os, sys, time, io
import requests
from dotenv import load_dotenv
from PIL import Image

load_dotenv("/app/backend/.env")
KEY = os.environ.get("EMERGENT_LLM_KEY")
BASE = os.environ.get("INTEGRATION_PROXY_URL", "https://integrations.emergentagent.com").rstrip("/") + "/api/v1/fal"
H = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}
EP = sys.argv[1] if len(sys.argv) > 1 else "fal-ai/esrgan"
SRC = "/app/frontend/public/sky/sky-desktop-v5.webp"

if "--schema" in sys.argv:
    r = requests.get(f"{BASE}/catalog/models", headers=H, params={"q": EP, "status": "active", "limit": 10}, timeout=30)
    for m in r.json().get("models", []):
        if m.get("endpoint_id") == EP:
            oa = m["openapi"]
            comps = oa.get("components", {}).get("schemas", {})
            for k, v in comps.items():
                if "Input" in k or "Output" in k:
                    print(k, json.dumps({p: {kk: vv for kk, vv in d.items() if kk in ("type", "enum", "default", "maximum", "minimum")} for p, d in v.get("properties", {}).items()})[:900])
    sys.exit()

buf = io.BytesIO(); Image.open(SRC).convert("RGB").save(buf, "PNG")
url = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
payload = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
payload["image_url"] = url
r = requests.post(f"{BASE}/proxy", headers={**H, "X-Fal-Target-Url": f"https://queue.fal.run/{EP}"}, json=payload, timeout=120)
print("submit", r.status_code); r.raise_for_status(); sub = r.json()
t0 = time.time()
while time.time() - t0 < 600:
    s = requests.get(sub["status_url"], headers=H, timeout=30).json()
    st = (s.get("status") or "").upper()
    if st in ("COMPLETED", "OK"): break
    if st in ("FAILED", "ERROR", "CANCELLED"): sys.exit("failed " + json.dumps(s)[:300])
    time.sleep(3)
res = requests.get(sub["response_url"], headers=H, timeout=60).json()
img = res.get("image") or (res.get("images") or [None])[0]
data = requests.get(img["url"], timeout=120).content
open("/tmp/sky-up.png", "wb").write(data)
print("got", Image.open("/tmp/sky-up.png").size)
