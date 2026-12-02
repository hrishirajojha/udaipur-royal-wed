import io, json, os, sys, time
import requests
from PIL import Image, ImageFilter
from dotenv import load_dotenv

load_dotenv("/app/backend/.env")
KEY = os.environ["EMERGENT_LLM_KEY"]
# Fal Universal Key supports queue inference through the Emergent proxy only, not Fal Platform APIs.
BASE = os.environ.get("INTEGRATION_PROXY_URL", "https://integrations.emergentagent.com").rstrip("/") + "/api/v1/fal"
PUB = "/app/frontend/public/strip-gen-tmp"
PUB_URL = os.environ["PREVIEW_URL"].rstrip("/") + "/strip-gen-tmp"
OUT = "/app/strip_gen/out"
os.makedirs(PUB, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

STYLE = ("Grand Rajasthani lake-palace wedding at dusk, richly painted cinematic illustration, warm ivory and sandstone architecture, "
         "marigold and rose garlands, glowing amber windows, deep indigo-to-rose sky. Clean shapes, crisp edges, high detail, no people, "
         "no text, no deity figures or statues, no religious symbols, no crescent moons, no star shapes, no diyas, no lanterns in the sky. "
         "Main subject centred in the middle half of the frame.")
SEG = {
    1: "Top of one tall vertical panorama. A vast open dusk sky, deep indigo at the top edge melting into rose and soft amber lower down, a few long painterly clouds catching rose light, lots of calm empty sky. Only in the bottom quarter, centred, the topmost golden finials and tips of the highest palace domes begin to rise into view, lit warmly from below.",
    2: "Continue the same scene straight downward: the crown of the palace — a large central golden dome ringed by smaller cupolas and open pavilions, ornate sandstone parapets, marigold and rose garlands draped between them, glowing amber windows; the same sky colours and light continue behind.",
    3: "Continue straight downward: the grand palace facade — tiers of carved ivory and sandstone balconies and latticed windows glowing amber, rows of scalloped arches hung with marigold and rose garlands, a tall central arched gateway with deep red curtains at the bottom centre.",
    4: "Continue straight downward, through the gateway into a marble courtyard: a tiered fountain in the centre with floating rose petals, flower urns on pedestals, glowing arcades on both sides, garlands overhead, warm amber light on polished marble.",
    5: "Continue straight downward: the marble floor gives way to a wide deep-teal carpet runway with a thin gold border running toward the viewer, the courtyard edges falling softly into shadow; the lower part of the frame becomes plain, flat, deep teal with no detail.",
}
EXTEND = ("This is one section of a single tall vertical painting being extended downward. The top band of the image is existing artwork: "
          "keep it unchanged and continue it seamlessly with identical style, colours and lighting. Replace the flat grey area below it with: ")
W, H, CTX = 1792, 1344, 448


def headers(extra=None):
    h = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}
    if extra:
        h.update(extra)
    return h


def run(endpoint, payload, timeout=900):
    r = requests.post(f"{BASE}/proxy", headers=headers({"X-Fal-Target-Url": f"https://queue.fal.run/{endpoint}"}), json=payload, timeout=60)
    if r.status_code == 402:
        sys.exit("Insufficient Universal Key credits")
    r.raise_for_status()
    sub = r.json()
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            s = requests.get(sub["status_url"], headers=headers(), timeout=30)
        except requests.RequestException:
            time.sleep(3)
            continue
        s.raise_for_status()
        st = (s.json().get("status") or "").upper()
        if st in {"COMPLETED", "OK"}:
            res = requests.get(sub["response_url"], headers=headers(), timeout=60)
            res.raise_for_status()
            return res.json()
        if st in {"FAILED", "CANCELLED", "CANCELED", "ERROR"}:
            sys.exit(f"generation failed: {s.json()}")
        time.sleep(3)
    sys.exit("timeout")


def fetch(url):
    return Image.open(io.BytesIO(requests.get(url, timeout=120).content)).convert("RGB")


TILE1_EXTRA = ("Composition: about 80 percent of the frame is empty sky. Only the very tips of three central golden domes and their finials "
               "peek up from the bottom edge, centred in the middle third; the left and right bottom corners show only sky and soft cloud.")


def tile1(tag, seed):
    extra = f" {TILE1_EXTRA}" if tag.startswith("d") else ""
    res = run("fal-ai/flux-2-pro", {"prompt": f"{SEG[1]}{extra} {STYLE}", "image_size": {"width": W, "height": H}, "seed": seed, "output_format": "png", "safety_tolerance": "2"})
    im = fetch(res["images"][0]["url"])
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    im.save(f"{OUT}/raw-01{tag}.png")
    return im


def extend(n, prev, tag, seed):
    canvas = Image.new("RGB", (W, CTX + H), (128, 128, 128))
    canvas.paste(prev.crop((0, H - CTX, W, H)), (0, 0))
    name = f"canvas-{n:02d}{tag}-{int(time.time())}.jpg"
    canvas.save(f"{PUB}/{name}", quality=95)
    url = f"{PUB_URL}/{name}"
    for _ in range(20):
        if requests.get(url, timeout=20).status_code == 200:
            break
        time.sleep(2)
    res = run("fal-ai/flux-2-pro/edit", {"prompt": EXTEND + SEG[n] + " " + STYLE, "image_urls": [url], "image_size": {"width": W, "height": CTX + H}, "seed": seed, "output_format": "png", "safety_tolerance": "2"})
    im = fetch(res["images"][0]["url"])
    if im.size != (W, CTX + H):
        im = im.resize((W, CTX + H), Image.LANCZOS)
    im.save(f"{OUT}/raw-{n:02d}{tag}.png")
    return im


def host(im, name):
    im.save(f"{PUB}/{name}", quality=95)
    url = f"{PUB_URL}/{name}"
    for _ in range(20):
        if requests.get(url, timeout=20).status_code == 200:
            break
        time.sleep(2)
    return url


STEER = ("Keep this image's composition, perspective, architecture placement, colours and lighting exactly; do not add or repeat domes "
         "or sky. Only refine the lower three quarters so it clearly shows: ")


def extend_op(n, prev, tag, seed, steer):
    url = host(prev.crop((0, H - CTX, W, H)), f"ctx-{n:02d}{tag}-{int(time.time())}.jpg")
    res = run("fal-ai/flux-2-pro/outpaint", {"image_url": url, "expand_bottom": H, "mode": "high", "output_format": "png"})
    im = fetch(res["images"][0]["url"])
    if im.size != (W, CTX + H):
        im = im.resize((W, CTX + H), Image.LANCZOS)
    im.save(f"{OUT}/op-{n:02d}{tag}.png")
    if steer:
        url2 = host(im, f"op-{n:02d}{tag}-{int(time.time())}.jpg")
        res = run("fal-ai/flux-2-pro/edit", {"prompt": STEER + SEG[int(os.environ.get("SEGN", n))] + " " + STYLE, "image_urls": [url2], "image_size": {"width": W, "height": CTX + H}, "seed": seed, "output_format": "png", "safety_tolerance": "2"})
        im = fetch(res["images"][0]["url"])
        if im.size != (W, CTX + H):
            im = im.resize((W, CTX + H), Image.LANCZOS)
    im.save(f"{OUT}/raw-{n:02d}{tag}.png")
    return im


SMEAR = ("This is one tall continuous painting seen from a single viewpoint. Keep the top quarter exactly as it is. Repaint the soft blurred lower "
         "three quarters with crisp detail so it continues seamlessly from the top with the same floor, perspective, colours and dusk lighting, showing: ")


def extend_sm(n, prev, tag, seed):
    from PIL import ImageFilter
    ctx = prev.crop((0, H - CTX, W, H))
    canvas = Image.new("RGB", (W, CTX + H))
    canvas.paste(ctx, (0, 0))
    canvas.paste(ctx.crop((0, CTX - 96, W, CTX)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(24)), (0, CTX))
    canvas.save(f"{OUT}/canvas-{n:02d}{tag}.png")
    url = host(canvas, f"sm-{n:02d}{tag}-{int(time.time())}.jpg")
    res = run("fal-ai/flux-2-pro/edit", {"prompt": SMEAR + SEG[int(os.environ.get("SEGN", n))] + " " + STYLE, "image_urls": [url], "image_size": {"width": W, "height": CTX + H}, "seed": seed, "output_format": "png", "safety_tolerance": "2"})
    im = fetch(res["images"][0]["url"])
    if im.size != (W, CTX + H):
        im = im.resize((W, CTX + H), Image.LANCZOS)
    im.save(f"{OUT}/raw-{n:02d}{tag}.png")
    return im


if __name__ == "__main__":
    n, tag, seed = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    if n == 1:
        tile1(tag, seed)
    else:
        prev = Image.open(sys.argv[4]).convert("RGB")
        if tag.startswith("sm"):
            extend_sm(n, prev, tag, seed)
        elif tag.startswith("op"):
            extend_op(n, prev, tag, seed, steer=len(sys.argv) > 5)
        else:
            extend(n, prev, tag, seed)
    print("done", n, tag)
