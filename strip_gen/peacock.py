import io, json, os, sys, time
import requests
from PIL import Image
from gen import run

PUB = "/app/frontend/public/strip-gen-tmp"
PUB_URL = os.environ["PREVIEW_URL"].rstrip("/") + "/strip-gen-tmp"
OUT = "/app/strip_gen/out/peacock"
EP = "fal-ai/nano-banana-pro/edit"
os.makedirs(PUB, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

RULES = "Bird only: no text, no rail, no stairs, no plants, no other objects, no shadow on the background. Clean crisp edges."
PROMPTS = {
    "folded": ("Create a brand-new image. Do not reuse or keep any part of the first image: it is only a painting-style reference. Using the first image only as the painting-style reference (same painted brushwork, warm dusk lighting, palette and level of detail), paint ONE elegant Indian peacock, "
               "full body seen from the side, facing left, standing perched as if on a handrail, slender curved neck, small crest of fine feathers with blue tips, jewel royal-blue neck and breast, "
               "bronze-green wings, a long folded train of green and gold feathers with small eye-spots hanging straight down below its feet. "
               "Centred, the whole bird including the full train inside the frame with margin. The ENTIRE background, top to bottom and edge to edge, is one single flat pure magenta colour #FF00FF with nothing else in it. " + RULES),
    "fanned": ("The image is a peacock. Paint the SAME peacock in the same painted style, same size, same position of the body, legs and head, facing left, "
               "but now with its tail fully fanned open behind it in a wide upright semicircle of long feathers with iridescent eye-spots (gold ring, teal, deep blue centre), "
               "the fan centred behind the body. The background is a single flat pure magenta colour #FF00FF, edge to edge. " + RULES),
}


def host(path):
    name = f"{int(time.time())}-{os.path.basename(path)}"
    Image.open(path).save(f"{PUB}/{name}")
    url = f"{PUB_URL}/{name}"
    for _ in range(30):
        if requests.get(url, timeout=20).status_code == 200:
            return url
        time.sleep(2)
    raise RuntimeError(url)


if __name__ == "__main__":
    kind, tag, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    refs = [host(sys.argv[4])] if kind == "fanned" else [host("/app/strip_gen/out/nb/ref-rail.png")]
    args = {"prompt": PROMPTS[kind], "image_urls": refs, "aspect_ratio": "1:1", "resolution": "2K", "seed": seed, "num_images": 1, "output_format": "png"}
    res = run(EP, args)
    im = Image.open(io.BytesIO(requests.get(res["images"][0]["url"], timeout=120).content)).convert("RGB")
    im.save(f"{OUT}/{kind}-{tag}.png")
    log = {"call": f"peacock {kind} {tag}", "endpoint": EP, "seed": seed, "prompt": args["prompt"], "params": {k: v for k, v in args.items() if k not in ("prompt", "image_urls")},
           "references": ["folded peacock output (folded-b)"] if kind == "fanned" else ["strip crop (900,3950)-(1600,4650) of the LIVE strip"], "returned_size": list(im.size)}
    json.dump(log, open(f"{OUT}/log-{kind}-{tag}.json", "w"), indent=1)
    print(json.dumps({"kind": kind, "tag": tag, "size": im.size}))
