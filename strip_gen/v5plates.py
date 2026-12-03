import io, json, sys, time, requests
from PIL import Image
from gen import run
from peacock import host
EP = "fal-ai/nano-banana-pro/edit"
HARD = (" Fireworks are ROUND chrysanthemum bursts only (spherical sprays of glowing sparks): absolutely no star shapes, no five-pointed stars, no crescent moons, no moon, "
        "no text, no letters, no people, no faces, no buildings added. Rich painted style with fine brushwork, matching the first image exactly in colour and light.")
CALM = ("CRITICAL LAYOUT RULE: the top 32 percent of the image height, across the central 80 percent of the width, must stay a completely calm, smooth, "
        "slightly darker deep indigo sky: no fireworks, no sparks, no lanterns, no bright clouds, no dark smudges or shadows, nothing at all, because large title text sits there. ")
P = {
 "phone": ("Keep this dusk sky painting EXACTLY as it is (same colours, gradient, clouds and composition, same size). " + CALM +
           "Paint two small round firework bursts tucked into the very top-left and top-right corners (inside the outer 10 percent of the width only), "
           "and two larger round firework bursts in gold and rose at the far left and far right edges just below the calm band, at about 36 to 48 percent of the height. "
           "Paint about eighteen glowing Indian paper sky lanterns (warm orange and gold, softly glowing, small to medium, at different distances) only in the lower half of the image." + HARD,
           "9:16", "out/v4/sky-phone-base.png"),
 "desktop": ("Keep this dusk sky painting EXACTLY as it is (same colours, gradient, pink clouds and composition). " + CALM +
           "Paint two small round firework bursts whose centres sit exactly ON the top-left and top-right corners of the image, so each is cut off by the image edges and only a quarter of each burst is visible, never reaching more than 8 percent of the width in from the side. "
           "Paint two larger round firework bursts in gold and rose hugging the far left and far right edges (partly cut off by the edges), just below the calm band, at about 36 to 50 percent of the height. "
           "Paint about twelve small glowing Indian paper sky lanterns (warm orange and gold, softly glowing) only in the lower 45 percent of the image, spread wide." + HARD,
           "3:2", "out/v5/sky-desktop-base.png"),
}
k, tag, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
prompt, ar, ref = P[k]
t0 = time.time()
res = run(EP, {"prompt": prompt, "image_urls": [host(ref)], "aspect_ratio": ar, "resolution": "2K", "seed": seed, "num_images": 1, "output_format": "png"})
im = Image.open(io.BytesIO(requests.get(res["images"][0]["url"], timeout=300).content)).convert("RGB")
im.save(f"out/v5/plate-{k}-{tag}.png")
json.dump({"endpoint": EP, "seed": seed, "prompt": prompt, "aspect_ratio": ar, "reference": ref, "returned_size": list(im.size), "secs": round(time.time() - t0)}, open(f"out/v5/plate-{k}-{tag}.json", "w"), indent=1)
print(k, tag, im.size)
