import io, json, os, sys
import requests
from PIL import Image
from gen import run
from peacock import host
src, out = sys.argv[1], sys.argv[2]
args = {"image_url": host(src), "model": "General Use (Heavy)", "operating_resolution": "2048x2048", "refine_foreground": True, "output_format": "png"}
res = run("fal-ai/birefnet/v2", args)
im = Image.open(io.BytesIO(requests.get(res["image"]["url"], timeout=120).content)).convert("RGBA")
im.save(out)
json.dump({"call": f"cutout {os.path.basename(src)}", "endpoint": "fal-ai/birefnet/v2", "params": {k: v for k, v in args.items() if k != "image_url"}, "returned_size": list(im.size)}, open(out + ".json", "w"), indent=1)
print(im.size, im.getbbox())
