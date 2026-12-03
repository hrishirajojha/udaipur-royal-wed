import io, json, os, sys, time
import requests
from PIL import Image
from gen import run
from peacock import host

OUT = "/app/strip_gen/out/bgs"
REF = "/app/strip_gen/out/worlds/ref-style.png"
HEROES = "/app/strip_gen/out/chapters"
EP = "fal-ai/nano-banana-pro/edit"
os.makedirs(OUT, exist_ok=True)

STYLE = ("Create a brand-new image. Do not copy any object from the reference images: they are only painting-style references "
         "(the same lavish hand-painted brushwork, fine ornamental detail, clean crisp edges). Paint it as a LAYERED PAPER-CUT COLLAGE: "
         "2 to 3 layers of cut paper stacked in depth, each layer casting a soft drop shadow on the layer behind, subtle painted paper texture, "
         "the cut edges crisp, fine painted ornament on each paper layer. ")
LOW = (" Keep it LOW CONTRAST and tone-on-tone: every element is a slightly lighter or deeper tone of the same colour family, "
       "no bright highlights, no white, no saturated accents, so that a hero object and text placed on top stay clear.")
HARD = (" Absolutely no people, no faces, no hands, no animals, no figures, no text, no letters or numbers, no deity figures or statues, no religious symbols, "
        "no crescent moons, no star shapes, no sparkles or lens flares, no diyas or oil lamps, no candles.")
WIDE = (" Wide 16:9 backdrop. The CENTRE THIRD of the image, top to bottom, is a calm, plain, almost empty area of flat paper in the base colour "
        "with only a very faint texture, so that it can sit behind a centred object; all the detail is in the left and right thirds and along the edges.")
SIDE = " The ENTIRE background, edge to edge, is one single flat pure magenta colour #FF00FF with nothing else in it. The whole object inside the frame, no shadow on the background."

# kind: (text, aspect, hero reference, wide?)
PROMPTS = {
    "bg-haldi": ("a sunlit Rajasthani courtyard in cut paper, base colour warm turmeric mustard yellow #E8B400: scalloped cusped arches and carved jharokha balcony windows "
                 "in deeper ochre and mustard tones at the left and right sides, layered in depth, a low cut-paper parapet along the bottom, "
                 "and a soft warm sun glow in the top-right corner.", "16:9", "urn-a.png", True),
    "bg-mehendi": ("a garden pavilion in cut paper, base colour henna olive green #4F6B2A: a carved jharokha frame and cusped arches in deeper greens at the left and right sides, "
                   "layered in depth, with banana leaves and monstera leaves in deep greens layered in the bottom-left and bottom-right corners.", "16:9", "urn-a.png", True),
    "bg-sangeet": ("a mirror-work embroidery wall in cut paper, base colour very deep plum #2A1433, made of FLAT solid cut-paper panels in deep plum, midnight navy #0B1230 and dark wine-rose: "
                   "arched embroidered panels with hundreds of tiny round mirror discs set in thread rings in neat ornamental rows on the left and right panels. "
                   "Flat solid colour planes only, NO gradient, NO violet or lavender, NO purple glow.", "16:9", "dhol-a.png", True),
    "bg-wedding": ("a lakeside lawn at dusk in cut paper, base colour deep crimson wine #7A1428: low layered cut-paper silhouettes of a distant palace with domes and chhatris "
                   "in deep maroon and wine along the horizon at the left and right, a dark wine lake band and a lawn edge with clipped hedges in the foreground.", "16:9", "car-a.png", True),
    "bg-reception": ("night in cut paper, base colour deep indigo #141C4A: 3 layers of rolling Aravalli hills cut from indigo and deep navy paper across the lower half, "
                     "the furthest hills lightest, with a soft warm glow on the horizon behind them; the sky above is plain flat deep indigo with nothing in it.", "16:9", "palace-b.png", True),
    "side-haldi": ("ONE tall narrow cut-paper architectural panel: a carved Rajasthani jharokha balcony window above a scalloped arch on a pillar, in deep ochre and mustard tones, "
                   "with a short marigold garland draped across it.", "9:16", "urn-a.png", False),
    "side-mehendi": ("ONE lush cluster of cut-paper tropical leaves, two banana leaves and three monstera leaves overlapping, in deep greens and olive tones, "
                     "growing up from the bottom edge, with a few small pink rose buds on short stems. Only leaves and rose buds: no butterflies, no insects, no birds, no flowers floating in the air.", "1:1", "urn-a.png", False),
    "side-sangeet": ("ONE heavy theatre curtain panel of deep rani-pink velvet #8E2450, hanging in tall folds from the top edge to the bottom edge, gathered by a gold rope tie-back with a tassel, "
                     "a thin gold zari border along its edge.", "9:16", "dhol-a.png", False),
    "side-wedding": ("ONE wide floral canopy edge: a horizontal gold rail along the very top edge with many strings of red roses and orange marigolds hanging down from it in a gentle row of swags and drops, "
                     "the strings of different lengths, the lower half of the image empty.", "21:9", "car-a.png", False),
    "side-reception": ("ONE small decorated wooden Rajasthani lake boat seen from the side, ivory and gold with a small canopy on four slim posts, "
                       "hung with three round PAPER lanterns in warm amber and rose, softly glowing. The hull underside is a smooth curved wooden boat hull, exactly as it floats; NO wheels, NO cart, NO stand, NO garland or decoration below the hull, no water, no reflection.", "4:3", "car-a.png", False),
}


if __name__ == "__main__":
    kind, tag, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    text, aspect, hero, wide = PROMPTS[kind]
    prompt = STYLE + "Paint " + text + (WIDE + LOW if wide else SIDE) + HARD
    refs = [REF, f"{HEROES}/{hero}"]
    args = {"prompt": prompt, "image_urls": [host(r) for r in refs], "aspect_ratio": aspect, "resolution": "2K", "seed": seed, "num_images": 1, "output_format": "png"}
    t0 = time.time()
    res = run(EP, args)
    im = Image.open(io.BytesIO(requests.get(res["images"][0]["url"], timeout=300).content)).convert("RGB")
    im.save(f"{OUT}/{kind}-{tag}.png")
    log = {"call": f"chapter background {kind} {tag}", "endpoint": EP, "seed": seed, "prompt": prompt,
           "params": {k: v for k, v in args.items() if k not in ("prompt", "image_urls")},
           "references": ["crop (300,2500)-(1500,4700) of the LIVE main strip /strip/, resized to 1024 wide", f"chapter hero source {hero}"],
           "returned_size": list(im.size), "secs": round(time.time() - t0), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(log, open(f"{OUT}/log-{kind}-{tag}.json", "w"), indent=1)
    print(json.dumps({"kind": kind, "tag": tag, "seed": seed, "size": im.size}))
