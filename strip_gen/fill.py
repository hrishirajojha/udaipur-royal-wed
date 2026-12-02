import io, json, os, sys, time
import requests
from gen import run as gen_run
from PIL import Image, ImageFilter

EP = "fal-ai/flux-pro/v1/fill"
PUB = "/app/frontend/public/strip-gen-tmp"
PUB_URL = os.environ["PREVIEW_URL"].rstrip("/") + "/strip-gen-tmp"
OUT = "/app/strip_gen/out/f3"
W, T, CTX = 1232, 924, 308
T2I = "fal-ai/flux-pro/v1.1"
FRAMING = "Full-bleed painted background plate, edge to edge, no border, no frame, no typography, no UI."
os.makedirs(PUB, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

STYLE = ("Grand Rajasthani lake-palace wedding at dusk, richly painted cinematic illustration, warm ivory and sandstone architecture, marigold and rose garlands, "
         "glowing amber windows, deep indigo-to-rose sky. Clean shapes, crisp edges, high detail, no people, no text, no deity figures or statues, no religious symbols, "
         "no crescent moons, no star shapes, no diyas, no lanterns in the sky. Main subject centred in the middle half of the frame.")
RICH = ("scalloped arches, carved jharokha balconies, small domed chhatri pavilions, mirror-work inlay catching the light, dense marigold and rose garlands, "
        "glowing amber windows; clean crisp edges, clear light and shadow shapes, not noisy texture")
HARD = "no people, no text, no deity figures or statues, no religious symbols, no crescent moons, no star shapes, no diyas, no lanterns in the sky"
SEG = {
    1: "Open dusk sky, deep indigo at top fading to rose and amber, soft painted clouds, upper 60% empty. At the bottom edge only the gilded tips of three palace domes and two chhatri cupolas rise into frame.",
    2: "Continuing straight down: the palace crown, large central ivory dome with gold finial, flanking chhatri pavilions, jharokha balconies with pink-red canopies, garlands between towers, windows glowing amber.",
    3: "Continuing straight down the same palace front: tiers of scalloped arched galleries, hanging brass lamps in the arches, the grand central archway with crimson curtains tied back, ending at the palace's ground-level plinth and wide marble steps.",
    4: "Continuing straight down, the marble forecourt in front of the steps, seen from the same eye level: a three-tier fountain centred directly below the archway, rose bushes in brass urns on both sides, lamp posts, and the start of a deep teal carpet (#0F5E5A) with a thin gold border running from the fountain toward the viewer.",
    5: "Continuing straight down, the teal carpet comes closer and widens until it fills the full width, then the bottom 25% is plain flat #0F5E5A with no texture.",
}


def prompt(n):
    body = f"{SEG[n]} {STYLE} {RICH}. {HARD}."
    return f"{FRAMING} {body}" if n == 1 else body


def host(im, name):
    im.save(f"{PUB}/{name}")
    url = f"{PUB_URL}/{name}"
    for _ in range(30):
        if requests.get(url, timeout=20).status_code == 200:
            return url
        time.sleep(2)
    raise RuntimeError("not served " + url)


def run(ep, args):
    return gen_run(ep, args)


def fill(n, tag, seed, prev=None):
    if n == 1:
        canvas = Image.new("RGB", (W, T))
        for y in range(T):
            t = y / T
            c = (int(20 + 150 * t * t), int(22 + 70 * t * t), int(62 + 40 * t))
            canvas.paste(c, (0, y, W, y + 1))
        mask = Image.new("L", (W, T), 255)
    else:
        ctx = prev.crop((0, T - CTX, W, T))
        canvas = Image.new("RGB", (W, CTX + T))
        canvas.paste(ctx, (0, 0))
        canvas.paste(ctx.crop((0, CTX - 64, W, CTX)).resize((W, T), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30)), (0, CTX))
        mask = Image.new("L", (W, CTX + T), 0)
        mask.paste(255, (0, CTX, W, CTX + T))
    stamp = int(time.time())
    if n == 1:
        ep = T2I
        args = {"prompt": prompt(1), "image_size": {"width": W, "height": T}, "seed": seed, "num_images": 1,
                "output_format": "png", "safety_tolerance": "2", "enhance_prompt": False}
        return finish(n, tag, seed, ep, args, run(ep, args), (W, T), "none (text-to-image)")
    ep = EP
    args = {
        "prompt": prompt(n),
        "image_url": host(canvas, f"c{n}{tag}-{stamp}.png"),
        "mask_url": host(mask, f"m{n}{tag}-{stamp}.png"),
        "seed": seed,
        "num_images": 1,
        "output_format": "png",
        "safety_tolerance": "2",
        "enhance_prompt": False,
    }
    return finish(n, tag, seed, ep, args, run(ep, args), canvas.size, f"rows {CTX}-{CTX + T} masked, top {CTX}px = previous tile bottom (unmasked)")


def finish(n, tag, seed, ep, args, res, size, mask_note):
    im = Image.open(io.BytesIO(requests.get(res["images"][0]["url"], timeout=120).content)).convert("RGB")
    raw_size = im.size
    if im.size != size:
        im = im.resize(size, Image.LANCZOS)
    im.save(f"{OUT}/raw-{n:02d}{tag}.png")
    log = {"tile": n, "attempt": tag, "endpoint": ep, "seed": seed, "prompt": args["prompt"],
           "params": {k: v for k, v in args.items() if k not in ("prompt", "image_url", "mask_url")},
           "canvas": list(size), "mask": mask_note, "returned_size": list(raw_size), "stored_size": list(im.size)}
    json.dump(log, open(f"{OUT}/log-{n:02d}{tag}.json", "w"), indent=1)
    print(json.dumps({k: log[k] for k in ("tile", "attempt", "seed", "returned_size")}))
    return im


CROWN_NOTE = ("Composition: the top of the main dome's gold finial sits about 15% below the top edge of the frame, the dome centred exactly on the "
              "vertical centre line, with clean open sky above it.")


def crown(tag, seed):
    p = f"{FRAMING} {SEG[2]} {CROWN_NOTE} {STYLE} {RICH}. {HARD}."
    args = {"prompt": p, "image_size": {"width": 1280, "height": 960}, "seed": seed, "num_images": 1,
            "output_format": "png", "safety_tolerance": "2", "enhance_prompt": False}
    return finish(2, tag, seed, T2I, args, run(T2I, args), (W, T), "none (text-to-image at 1280x960, Lanczos to 1232x924)")


def sky_up(tag, seed, crown_im):
    ctx = crown_im.crop((0, 0, W, CTX))
    canvas = Image.new("RGB", (W, T + CTX))
    canvas.paste(ctx.crop((0, 0, W, 48)).resize((W, T), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30)), (0, 0))
    canvas.paste(ctx, (0, T))
    mask = Image.new("L", (W, T + CTX), 0)
    mask.paste(255, (0, 0, W, T))
    stamp = int(time.time())
    args = {"prompt": f"{FRAMING} {SEG[1]} {STYLE} {RICH}. {HARD}.", "image_url": host(canvas, f"su{tag}-{stamp}.png"),
            "mask_url": host(mask, f"sm{tag}-{stamp}.png"), "seed": seed, "num_images": 1, "output_format": "png",
            "safety_tolerance": "2", "enhance_prompt": False}
    return finish(1, tag, seed, EP, args, run(EP, args), canvas.size, f"rows 0-{T} masked (upward), bottom {CTX}px = crown tile top (unmasked)")


if __name__ == "__main__":
    if sys.argv[1] == "crown":
        crown(sys.argv[2], int(sys.argv[3]))
        sys.exit()
    if sys.argv[1] == "skyup":
        sky_up(sys.argv[2], int(sys.argv[3]), Image.open(sys.argv[4]).convert("RGB"))
        sys.exit()
    n, tag, seed = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    prev = Image.open(sys.argv[4]).convert("RGB") if len(sys.argv) > 4 else None
    fill(n, tag, seed, prev)
