import json, os, sys, time
import requests
from dotenv import load_dotenv

load_dotenv("/app/backend/.env")
# Fal Universal Key: queue inference through the Emergent proxy only, not Fal Platform APIs.
BASE = os.environ.get("INTEGRATION_PROXY_URL", "https://integrations.emergentagent.com").rstrip("/") + "/api/v1/fal"
H = {"Authorization": f"Bearer {os.environ['EMERGENT_LLM_KEY']}", "Content-Type": "application/json"}
EP, AR, TAG = sys.argv[1], sys.argv[2], sys.argv[3]
NEG = sys.argv[4] if len(sys.argv) > 4 else ""
PROMPT = ("Real fireworks footage, locked-off camera, pure black night sky. At 0.5 seconds one large gold champagne chrysanthemum "
          "firework bursts in the centre, thin glittering white-gold tails, stars drooping as they fade. 0.3 seconds later two matching "
          "gold chrysanthemums burst at the same moment on the left and right, slightly lower. Falling gold glitter, faint grey smoke. "
          "Photorealistic, shot on a cinema camera, high dynamic range, no ground, no people, no text, no watermark, no camera movement.")
payload = {"prompt": PROMPT, "aspect_ratio": AR, "generate_audio": False}
if "veo" in EP: payload.update(duration="4s", resolution="1080p", negative_prompt=NEG or "orange, red, multicolour, ground, buildings, city, people, water, text, watermark, lens flare, camera shake, cartoon, CGI")
else: payload.update(duration="4", negative_prompt=NEG or "orange, red, multicolour, ground, buildings, people, water, text, watermark, lens flare, camera movement, cartoon, blur")
r = requests.post(f"{BASE}/proxy", headers={**H, "X-Fal-Target-Url": f"https://queue.fal.run/{EP}"}, json=payload, timeout=120)
print(TAG, "submit", r.status_code, flush=True); r.raise_for_status(); sub = r.json()
t0 = time.time()
while time.time() - t0 < 900:
    try: s = requests.get(sub["status_url"], headers=H, timeout=30).json()
    except requests.RequestException: time.sleep(5); continue
    st = (s.get("status") or "").upper()
    if st in ("COMPLETED", "OK"): break
    if st in ("FAILED", "ERROR", "CANCELLED"): sys.exit(TAG + " failed " + json.dumps(s)[:300])
    time.sleep(5)
res = requests.get(sub["response_url"], headers=H, timeout=60).json()
open(f"/tmp/fw/gen-{TAG}.mp4", "wb").write(requests.get(res["video"]["url"], timeout=180).content)
print(TAG, "saved", int(time.time() - t0), "s", flush=True)
