import json, os, sys, time
import requests
from dotenv import load_dotenv

load_dotenv("/app/backend/.env")
BASE = os.environ.get("INTEGRATION_PROXY_URL", "https://integrations.emergentagent.com").rstrip("/") + "/api/v1/fal"
H = {"Authorization": f"Bearer {os.environ['EMERGENT_LLM_KEY']}", "Content-Type": "application/json"}
EP, OUT = sys.argv[1], sys.argv[2]; PAYLOAD = json.loads(open(sys.argv[3][1:]).read() if sys.argv[3].startswith("@") else sys.argv[3])
r = requests.post(f"{BASE}/proxy", headers={**H, "X-Fal-Target-Url": f"https://queue.fal.run/{EP}"}, json=PAYLOAD, timeout=120)
print(OUT, "submit", r.status_code, flush=True); r.raise_for_status(); sub = r.json()
t0 = time.time()
while time.time() - t0 < 600:
    try: s = requests.get(sub["status_url"], headers=H, timeout=30).json()
    except requests.RequestException: time.sleep(4); continue
    st = (s.get("status") or "").upper()
    if st in ("COMPLETED", "OK"): break
    if st in ("FAILED", "ERROR", "CANCELLED"): sys.exit(OUT + " failed " + json.dumps(s)[:300])
    time.sleep(4)
res = requests.get(sub["response_url"], headers=H, timeout=60).json()
img = res.get("image") or res["images"][0]
open(OUT, "wb").write(requests.get(img["url"], timeout=180).content)
print(OUT, "saved", int(time.time() - t0), "s", flush=True)
