import json, os, sys
from PIL import Image
sys.path.insert(0, ".")
import gen
src = Image.open("out/chapters/car-a.png").convert("RGB")
W, H = src.size
pad = Image.new("RGB", (W + 400, H + 420), (255, 0, 255)); pad.paste(src, (200, 0))
pad = pad.resize((1600, round(1600 * pad.height / pad.width)), Image.LANCZOS); pad.save("out/chapters/car-pad.png")
url = gen.host(pad, "car-pad.png")
P = ("Outpaint this image. Keep the decorated vintage wedding car EXACTLY as it is: same painting style, colours, marigold garlands, angle and size; do not redraw it. "
     "Only complete what is missing below it: both front and rear tyres fully round, black rubber with gold hubs, down to where they touch the ground, and the lower edge of the bodywork and the hanging garland under the car. "
     "Everything else stays a perfectly flat solid magenta background (#FF00FF): no ground, no floor, no shadow, no extra objects.")
res = gen.run("fal-ai/flux-2-pro/edit", {"prompt": P, "image_urls": [url], "image_size": {"width": pad.width, "height": pad.height}, "seed": 7, "output_format": "png", "safety_tolerance": "2"})
im = gen.fetch(res["images"][0]["url"]); im.save("out/chapters/car-out.png"); print(im.size, pad.size)
