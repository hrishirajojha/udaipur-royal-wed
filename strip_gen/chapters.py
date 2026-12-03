import io, json, os, sys, time
import requests
from PIL import Image
from gen import run
from peacock import host

OUT = "/app/strip_gen/out/chapters"
REF = "/app/strip_gen/out/worlds/ref-style.png"
EP = "fal-ai/nano-banana-pro/edit"
os.makedirs(OUT, exist_ok=True)

STYLE = ("Create a brand-new image. Do not reuse or keep any part of the first image: it is only a painting-style reference. Using it only for style "
         "(the same lavish painted brushwork, fine detail, warm gold light, rich marigold and rose decoration, clean crisp edges), paint ")
HARD = (" Absolutely no people, no faces, no hands, no figures, no text, no letters or numbers, no deity figures or statues, no religious symbols, "
        "no crescent moons, no star shapes, no sparkles or lens flares, no diyas or oil lamps. Clean crisp edges, no shadow on the background.")
BG = " The ENTIRE background, edge to edge, is one single flat pure magenta colour #FF00FF with nothing else in it. Centred, the whole object inside the frame with a clear margin."
PROMPTS = {
    "urn": ("ONE large wide-bellied polished brass urn engraved with fine floral patterns, seen from the front, overflowing with heaps of orange and yellow marigold heads "
            "and a glossy mound of bright yellow turmeric paste spilling over the rim, strands of marigold garland draping down its sides, a few rose petals.", "1:1"),
    "dhol": ("ONE decorated Indian dhol drum lying horizontally, seen from the front at a slight angle, the barrel wrapped in rani-pink and gold fabric with mirror-work embroidery, "
             "brass rings, criss-cross rope lacing, gold tassels and a small marigold garland, both drumheads cream coloured.", "1:1"),
    "disco": ("ONE mirror-mosaic disco ball made of hundreds of small square mirror tiles reflecting warm gold and rose-pink light, hanging from a short gold chain "
              "topped with a small ring of marigolds and roses. Perfectly round, no rays.", "1:1"),
    "car": ("ONE ivory-and-gold vintage open-top 1930s touring car seen straight from the FRONT, perfectly symmetrical, a tall gold grille, round chrome headlamps, white-wall tyres, "
            "an empty open cabin with cream seats, decorated with strings of orange and yellow marigolds draped across the bonnet and windscreen and rose garlands on the front bumper, "
            "no number plate.", "4:3"),
    "weddhol": ("ONE real wedding dhol drum lying horizontally in three-quarter view, warm light from the left: a polished honey-brown wooden barrel wrapped in crimson-and-gold brocade fabric, "
                "tight cream-coloured goatskin drum heads on both ends, criss-cross natural rope lacing pulled taut over the barrel, gold tassels hanging from the ropes and a small fresh orange marigold garland around the middle. Photo-real painted detail, real wood grain, real fabric texture.", "1:1"),
    "trumpet": ("ONE real polished brass band trumpet angled upward at about 35 degrees as if being played, seen from the side: gleaming yellow brass with real reflections and highlights, "
                "three piston valves with pearl caps, a flared bell, the mouthpiece at the lower left, a tiny orange marigold tassel hanging from the bell. Photo-real painted detail.", "4:3"),
    "pigeons": ("EXACTLY THREE small realistic white pigeons in flight, side view facing right, evenly spaced in one horizontal row with wide empty gaps between them, all the same size: "
                "the first with both wings raised high above its back, the second with wings level and spread out to the sides, the third with wings pushed down below its body. "
                "Soft white feathers with pale grey wing tips, pink feet tucked in, small dark eye. These are three animation frames of the same bird.", "16:9"),
    "palace": ("a grand ivory Rajasthani lake palace at night seen across a calm lake: domes, chhatri pavilions and scalloped arcades with hundreds of glowing warm amber windows, "
               "the palace occupying the middle band of the image, its golden lights reflected as long shimmering reflections in the dark indigo lake water that fills the lower 40% of the image to the bottom edge. "
               "The SKY above the palace is one single flat pure magenta colour #FF00FF with nothing in it: no moon, no stars, no clouds, no fireworks, no lanterns. Only ONE palace, its silhouette crisp against the flat magenta with no glow, no haze, no mist and no halo in the sky.", "4:3"),
}


if __name__ == "__main__":
    kind, tag, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    text, aspect = PROMPTS[kind]
    prompt = STYLE + text + ("" if kind == "palace" else BG) + HARD
    args = {"prompt": prompt, "image_urls": [host(REF)], "aspect_ratio": aspect, "resolution": "2K", "seed": seed, "num_images": 1, "output_format": "png"}
    t0 = time.time()
    res = run(EP, args)
    im = Image.open(io.BytesIO(requests.get(res["images"][0]["url"], timeout=300).content)).convert("RGB")
    im.save(f"{OUT}/{kind}-{tag}.png")
    log = {"call": f"chapter {kind} {tag}", "endpoint": EP, "seed": seed, "prompt": prompt, "params": {k: v for k, v in args.items() if k not in ("prompt", "image_urls")},
           "references": ["crop (300,2500)-(1500,4700) of the LIVE main strip /strip/, resized to 1024 wide"], "returned_size": list(im.size), "secs": round(time.time() - t0),
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(log, open(f"{OUT}/log-{kind}-{tag}.json", "w"), indent=1)
    print(json.dumps({"kind": kind, "tag": tag, "seed": seed, "size": im.size}))
