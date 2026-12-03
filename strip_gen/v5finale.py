import io, json, sys, time, requests
from PIL import Image
from gen import run
from peacock import host
EP = "fal-ai/nano-banana-pro/edit"
PROMPT = ("Repaint this painted dusk sky in exactly the same painterly style, colours and brushwork, same size. Keep the upper half as it is: indigo-to-plum sky with the round firework bursts and the glowing Indian paper sky lanterns. "
          "CRITICAL: the LOWER 46 PERCENT of the image (from 54 percent of the height down to the bottom edge) must become one clean, smooth, bright, radiant golden-amber and warm peach sunset glow, "
          "light and luminous everywhere (like the bright sky just above the setting sun, pale gold #F6C27A to warm amber #F0A04B, getting brighter towards the bottom), with NO lanterns, NO fireworks, NO clouds, NO dark streaks, "
          "NO plum or rose tones and NO dark shapes at all in that lower area, so dark text can sit on it. Blend softly from the plum sky into this golden glow around the middle. "
          "Fireworks are ROUND chrysanthemum bursts only: no star shapes, no crescent moons, no moon, no text, no letters, no people, no buildings.")
tag, seed = sys.argv[1], int(sys.argv[2])
t0 = time.time()
res = run(EP, {"prompt": PROMPT, "image_urls": [host("out/v5/finale-current.png")], "aspect_ratio": "9:16", "resolution": "2K", "seed": seed, "num_images": 1, "output_format": "png"})
im = Image.open(io.BytesIO(requests.get(res["images"][0]["url"], timeout=300).content)).convert("RGB")
im.save(f"out/v5/finale-{tag}.png")
json.dump({"endpoint": EP, "seed": seed, "prompt": PROMPT, "returned_size": list(im.size), "secs": round(time.time() - t0)}, open(f"out/v5/finale-{tag}.json", "w"), indent=1)
print(tag, im.size)
