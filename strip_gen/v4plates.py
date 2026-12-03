import io, json, sys, time, requests
from PIL import Image
from gen import run
from peacock import host
EP = "fal-ai/nano-banana-pro/edit"
HARD = (" Fireworks are ROUND chrysanthemum bursts only (spherical sprays of glowing sparks): absolutely no star shapes, no five-pointed stars, no crescent moons, no moon, "
        "no text, no letters, no people, no faces, no buildings added. Rich painted style with fine brushwork, matching the first image exactly in colour and light.")
P = {
 "sky": ("Keep this dusk sky painting EXACTLY as it is (same colours, gradient, clouds and composition, same size). Paint into it about twenty glowing Indian paper sky lanterns (warm orange and gold, softly glowing, "
         "small to medium, drifting upwards at different distances, more in the middle and lower half, a few tiny far ones), and three round firework bursts in gold, rose and soft white high in the sky: "
         "one upper left, one upper right, one smaller near the centre. Leave the area just below the top third calm enough for large title text." + HARD, "9:16", "out/v4/sky-phone-base.png"),
 "finale": ("Keep this smooth dusk gradient exactly (deep indigo at the top through plum and rose to warm orange-gold at the bottom). Paint into it about eighteen glowing Indian paper sky lanterns "
            "(warm orange and gold, softly glowing, rising, of varied sizes, spread across the whole height with more in the lower half), and three round firework bursts in gold and rose in the upper third. "
            "Soft painted clouds are fine; keep the centre column softer so a card can sit on top." + HARD, "9:16", "out/v4/finale-base.png"),
}
k, tag, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
prompt, ar, ref = P[k]
t0 = time.time()
res = run(EP, {"prompt": prompt, "image_urls": [host(ref)], "aspect_ratio": ar, "resolution": "2K", "seed": seed, "num_images": 1, "output_format": "png"})
im = Image.open(io.BytesIO(requests.get(res["images"][0]["url"], timeout=300).content)).convert("RGB")
im.save(f"out/v4/plate-{k}-{tag}.png")
json.dump({"call": f"plate {k} {tag}", "endpoint": EP, "seed": seed, "prompt": prompt, "aspect_ratio": ar, "reference": ref, "returned_size": list(im.size), "secs": round(time.time() - t0)}, open(f"out/v4/plate-{k}-{tag}.json", "w"), indent=1)
print(k, tag, im.size)
