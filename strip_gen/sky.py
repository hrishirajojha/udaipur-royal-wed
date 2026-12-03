import io, json, os, sys, time
import requests
from PIL import Image
from gen import run
from peacock import host

OUT = "/app/strip_gen/out/sky"
EP = "fal-ai/nano-banana-pro/edit"
PROMPT = ("Create a brand-new image. The reference image is ONLY a painting-style reference (the same soft hand-painted brushwork, smooth gradients and warm light); "
          "do not copy its palace or any building. Paint ONLY an open dusk SKY, edge to edge, with no land, no buildings, no horizon objects: "
          "deep indigo at the very top, then layered soft painterly clouds in long horizontal bands across the middle, their undersides lit rose-pink and warm amber, "
          "and a soft glowing orange-gold and rose band of light near the bottom edge, as if the sun has just set below it. "
          "Keep the top third calm and fairly plain deep indigo. Absolutely NO lanterns, NO fireworks, NO moon, NO stars, NO birds, NO sparkles or lens flares, "
          "no people, no text, no letters, no symbols.")

if __name__ == "__main__":
    tag, seed = sys.argv[1], int(sys.argv[2])
    args = {"prompt": PROMPT, "image_urls": [host(f"{OUT}/ref-strip01.png")], "aspect_ratio": "3:2", "resolution": "4K", "seed": seed, "num_images": 1, "output_format": "png"}
    t0 = time.time()
    res = run(EP, args)
    im = Image.open(io.BytesIO(requests.get(res["images"][0]["url"], timeout=300).content)).convert("RGB")
    im.save(f"{OUT}/sky-{tag}.png")
    json.dump({"call": f"opening sky plate {tag}", "endpoint": EP, "seed": seed, "prompt": PROMPT, "params": {k: v for k, v in args.items() if k not in ("prompt", "image_urls")},
               "references": ["/strip/strip-01.webp (top tile of the live strip: sky + domes), resized to 1024x768"], "returned_size": list(im.size), "secs": round(time.time() - t0),
               "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(f"{OUT}/log-sky-{tag}.json", "w"), indent=1)
    print(json.dumps({"tag": tag, "size": im.size}))
