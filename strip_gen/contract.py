import os, json, requests, sys
from dotenv import load_dotenv
load_dotenv("/app/backend/.env")
K=os.environ.get("EMERGENT_LLM_KEY") or sys.argv[2]
BASE=os.environ.get("INTEGRATION_PROXY_URL","https://integrations.emergentagent.com").rstrip("/")+"/api/v1/fal"
ep=sys.argv[1]
r=requests.get(f"{BASE}/catalog/models",headers={"Authorization":f"Bearer {K}"},params={"q":ep,"status":"active","limit":10},timeout=30)
r.raise_for_status()
ms=r.json().get("models",[])
print([m.get("endpoint_id") for m in ms])
m=[m for m in ms if m.get("endpoint_id")==ep]
if not m: sys.exit("no exact")
o=m[0]["openapi"]; comps=o.get("components",{}).get("schemas",{})
for path,ops in o["paths"].items():
    if "/requests/" not in path and "post" in ops:
        sch=ops["post"]["requestBody"]["content"]["application/json"]["schema"]
        ref=sch.get("$ref","").split("/")[-1]
        s=comps.get(ref,sch)
        print("REQUIRED",s.get("required"))
        for k,v in s.get("properties",{}).items():
            print(" ",k, {kk:vv for kk,vv in v.items() if kk in("type","default","enum","minimum","maximum","anyOf","$ref")}, (v.get("description") or "")[:110])
