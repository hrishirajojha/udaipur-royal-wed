import io, json, os, sys, time
import requests
from PIL import Image
from gen import run
from fill import STYLE, RICH, HARD, FRAMING

OUT = "/app/strip_gen/out/nb"
os.makedirs(OUT, exist_ok=True)
EP = "fal-ai/nano-banana-pro"

LAYOUT = (
    "One tall vertical painting: a single straight-on view of a grand Rajasthani palace, the camera looking straight at it and only tilting down the same scene. "
    "The central axis is exactly centred left to right: the main dome directly above the grand archway, directly above the three-tier fountain, directly above the centre line of the carpet. "
    "Vertical layout from top to bottom: "
    "0-15%: open dusk sky, smooth and empty, deep indigo at the top warming to rose lower down, darker than glowing lanterns, clean space for a title. "
    "15-37%: the palace crown, a large central ivory dome with gold finial flanked by chhatri pavilions and smaller domes, spanning the full width. "
    "37-60%: the palace facade, tiers of scalloped arched galleries, carved jharokha balconies, the grand central archway with crimson curtains tied back, wide marble steps at its base; the wings reach both the left and right edges, slightly darker and quieter at the sides, the richest detail on the central axis. "
    "60-82%: a wide open marble forecourt, about 22% of the image height, seen from the same eye level; the three-tier fountain stands well clear of the steps, in the middle of the open marble, about 40% of the image width; brass urns of roses and lamp posts on both sides; this is the brightest, warmest part of the image. "
    "82-100%: a deep teal carpet (#0F5E5A) widening toward the viewer, thin gold borders converging on the fountain, a faint woven pattern that fades into plain flat #0F5E5A with no texture at the very bottom. "
    "The palace is big and fills the full width, not a small palace floating in the sky. Warmer dusk light, with many more glowing amber windows and arches across the crown and facade. The light warms progressively downward."
)


def prompt():
    return f"{FRAMING} {LAYOUT} {STYLE} {RICH}. {HARD}."


if __name__ == "__main__":
    tag, seed = sys.argv[1], int(sys.argv[2])
    args = {"prompt": prompt(), "aspect_ratio": "1:4", "resolution": "4K", "seed": seed, "num_images": 1, "output_format": "png"}
    res = run(EP, args)
    im = Image.open(io.BytesIO(requests.get(res["images"][0]["url"], timeout=300).content)).convert("RGB")
    im.save(f"{OUT}/raw-{tag}.png")
    log = {"call": f"one-shot {tag}", "prompt_version": "v2 (forecourt + dusk strengthened)" if tag != "a" else "v1", "endpoint": EP, "seed": seed, "prompt": args["prompt"],
           "params": {k: v for k, v in args.items() if k != "prompt"}, "returned_size": list(im.size), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(log, open(f"{OUT}/log-{tag}.json", "w"), indent=1)
    print(json.dumps({"tag": tag, "seed": seed, "returned_size": im.size}))
