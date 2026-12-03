import io, json, sys, time, requests
from PIL import Image
from gen import run
tag, seed = sys.argv[1], int(sys.argv[2])
P = ("A single low, wide, soft rounded heap of loose fresh flower petals lying on the ground, seen from the front at ground level, centred in the frame: red and pink rose petals, orange and yellow marigold petals and a few whole marigold heads, "
     "with a few stray petals scattered at its foot. Exactly one heap, about four times wider than tall, occupying the middle of the image with wide empty space all around. "
     "Lavish painted illustration style, fine detail, warm golden light, crisp edges. The entire background is one flat pure magenta colour #FF00FF. No ground plane, no shadow, no text, no people.")
t0 = time.time()
res = run("fal-ai/flux-2-pro", {"prompt": P, "image_size": {"width": 1536, "height": 768}, "seed": seed, "output_format": "png", "safety_tolerance": "2"})
im = Image.open(io.BytesIO(requests.get(res["images"][0]["url"], timeout=120).content)).convert("RGB")
im.save(f"out/v4/mound-f{tag}.png")
json.dump({"call": f"v4 mound flux {tag}", "endpoint": "fal-ai/flux-2-pro", "seed": seed, "prompt": P, "returned_size": list(im.size), "secs": round(time.time() - t0)}, open(f"out/v4/mound-f{tag}.json", "w"), indent=1)
print(im.size)
