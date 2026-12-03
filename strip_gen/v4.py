import io, json, os, sys, time
import requests
from PIL import Image
from gen import run
from peacock import host

OUT = "/app/strip_gen/out/v4"
os.makedirs(OUT, exist_ok=True)
REF = "/app/strip_gen/out/worlds/ref-style.png"
EP = "fal-ai/nano-banana-pro/edit"
STYLE = ("Using the first image only as a painting-style reference (the same lavish painted brushwork, fine detail, warm gold light, rich marigold and rose decoration, clean crisp edges), paint ")
HARD = (" Absolutely no people, no faces, no hands, no figures, no text, no letters or numbers, no sparkles or lens flares. Clean crisp edges, no cast shadow on the background.")
BG = " The ENTIRE background, edge to edge, is one single flat pure magenta colour #FF00FF with nothing else in it."
PROMPTS = {
    "aisle": (STYLE + "ONE long straight wedding aisle runner carpet seen from a standing eye level looking straight down the aisle, in strong one-point perspective: "
              "the runner fills the full width of the bottom edge of the image and narrows smoothly and symmetrically to about one fifth of the image width at the top edge. "
              "Deep crimson velvet with a fine gold damask pattern, a thin antique-gold woven border running along both long edges, and scattered red and pink rose petals and orange and yellow marigold petals lying flat on it, "
              "denser near the bottom. Only the runner: no floor, no walls, no chairs, no flowers beside it." + BG + HARD, "4:3", [REF]),
    "heaps": (STYLE + "EXACTLY ONE single long low horizontal drift (only one, not repeated, not stacked) in the vertical middle of the image of loose fresh flower petals lying on the ground, seen from the front at ground level: red and pink rose petals, orange and yellow marigold petals and a few whole marigold heads, "
              "heaped into two soft rounded mounds on the left and the right with a lower, thinner trail of petals joining them in the middle. The drift spans the full width of the image, is low and wide, "
              "with soft irregular edges of individual loose petals all round, including a few stray petals scattered at the bottom edge; wide empty magenta space above and below the drift. Photo-real painted petals with soft shading." + BG + HARD, "21:9", [REF]),
    "mound": (STYLE + "EXACTLY ONE single low, wide, soft rounded heap of loose fresh flower petals lying on the ground, seen from the front at ground level, centred: red and pink rose petals, orange and yellow marigold petals and three or four whole marigold heads. "
              "The heap is about four times wider than it is tall, with a softly rounded top, loose individual petals at its edges and a few stray petals scattered on the ground at its foot. Only one heap; wide empty magenta space on every side. Photo-real painted petals with soft shading." + BG + HARD, "16:9", [REF]),
    "car": ("Repaint the car in the first image as a brand-new full painting, keeping its design: an ivory-and-gold 1930s open-top touring car with chrome details and glowing warm headlamps, "
            "turned slightly to a three-quarter front view. It has a COMPLETE chrome windscreen frame: two upright chrome side posts AND a full horizontal chrome top bar joining them across the top, "
            "and a thick garland of orange and yellow marigolds hangs draped from that top bar. Marigold garlands are draped across the bonnet, and a red-rose-and-marigold garland runs across the front bumper. "
            "Show the WHOLE car including ALL FOUR wheels, complete and perfectly round, white-wall tyres with gold hubs, the full tyres down to the ground. Exactly four wheels. "
            "Keep the car exactly as small and as centred as in the first image: it occupies only the central 60 percent of the square canvas, with wide empty magenta space on every side (left, right, above and below the tyres); nothing touches or comes near the edges. "
            "Rich lavish painted style, fine detail, warm gold light, crisp edges. No ground, no road, no shadow. No number plate." + BG + HARD, "1:1", None),
}

if __name__ == "__main__":
    kind, tag, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    prompt, aspect, refs = PROMPTS[kind]
    refs = refs or [sys.argv[4]]
    args = {"prompt": prompt, "image_urls": [host(r) for r in refs], "aspect_ratio": aspect, "resolution": "2K", "seed": seed, "num_images": 1, "output_format": "png"}
    t0 = time.time()
    res = run(EP, args)
    im = Image.open(io.BytesIO(requests.get(res["images"][0]["url"], timeout=300).content)).convert("RGB")
    im.save(f"{OUT}/{kind}-{tag}.png")
    json.dump({"call": f"v4 {kind} {tag}", "endpoint": EP, "seed": seed, "prompt": prompt, "params": {k: v for k, v in args.items() if k not in ("prompt", "image_urls")},
               "references": refs, "returned_size": list(im.size), "secs": round(time.time() - t0)}, open(f"{OUT}/{kind}-{tag}.json", "w"), indent=1)
    print(kind, tag, im.size, round(time.time() - t0))
