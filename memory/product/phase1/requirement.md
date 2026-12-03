# Phase 1 — The Painted Strip Journey (REBUILD, v2)
Version: phase-1 (v2 — replaces the 3-plate pinned journey, lantern wipes and teal wash entirely)

## Goal
The page is one continuous painted world the camera tilts down through: sky → palace dome → facade → courtyard → teal carpet, and the carpet IS the invitation background. No cuts, wipes, crossfades or pinned sections — native scroll smoothed by Lenis. Live SVG lanterns (3 depth layers + one guest-name lantern), peony fireworks around the dome, petals over the courtyard, and a gold arch monogram drawn on the carpet. Product context, palette, fonts and hard rules: `../overview.md`.

Step order inside this phase:
- **1A Strip generation (fal.ai, Emergent Universal Key)**: generate 5 tiles, then STOP for user review before wiring them in.
- **1B Scroll system** on a placeholder strip, built while the user reviews; the approved tiles are swapped in afterwards.

Kept as built and approved (do not change): gate copy, fonts, palette, guest greeting rules, config object, celebrations cards and the teal invitation page below the invitation top.
Retired from v1: REQ-8..REQ-15 (plate sets), REQ-26..REQ-54 and REQ-77..REQ-99 (pinned journey, wipes, wash, ripple, plate finish), REQ-17 (opening names now sit on the sky layer, size unchanged). The old plates m1–m3 / d1–d3 are not used anywhere in the scroll.
Still valid from v1: REQ-1..REQ-7, REQ-16 (names over top scrim), REQ-18..REQ-25, REQ-55..REQ-76, REQ-100..REQ-104.

## 1A — Strip generation (asset pipeline, not app runtime)
- REQ-105 [always] The system shall produce the strip with fal.ai using the Emergent Universal Key and one model family for every tile.
- REQ-106 [always] The system shall generate tile 1 (1792x1344) by text-to-image from the SKY prompt plus the shared style line.
- REQ-107 [always] The system shall generate tiles 2–5 by outpainting downward from the previous tile, feeding its bottom 448px as context and adding 1344px each, never by separate text-to-image.
- REQ-108 [always] The system shall use the segment prompts in order: CROWN (tile 2), FACADE (tile 3), COURTYARD (tile 4), CARPET (tile 5), each plus the shared style line.
- REQ-109 [always] The system shall stitch the tiles into one 1792x6720 strip with zero gap.
- REQ-110 [always] The system shall cut the strip into 5 WebP tiles `/strip/strip-01.webp` … `strip-05.webp`, each 1792x1344.
- REQ-111 [always] The system shall make the bottom 25% of tile 05 exactly #0F5E5A (sampled and corrected in code), with a soft feathered blend above it.
- REQ-112 [always] The system shall keep tile 01 under 300 KB and tiles 02–05 under 450 KB each.
- REQ-113 [unwanted] If a tile shows a seam, a lighting/colour jump at a boundary, melted windows, warped domes, extra floating objects, text, figures or any hard-rule violation, then the system shall regenerate that tile only.
- REQ-114 [unwanted] If outpainting fails to hold the architecture after 2 tries on a tile, then the system shall stop and report that tile with both attempts (no fallback to separate text-to-image or the old plates).
- REQ-115 [event] When generation finishes, the system shall publish all 5 tiles, the full stitched strip and seam close-ups at `/strip-review/index.html` (noindex, unlinked) without wiring them into the page.

Prompts (drafted by the orchestrator from the user's concept; shared style line = user's own text):
- **Shared style line:** "Grand Rajasthani lake-palace wedding at dusk, richly painted cinematic illustration, warm ivory and sandstone architecture, marigold and rose garlands, glowing amber windows, deep indigo-to-rose sky. Clean shapes, crisp edges, high detail, no people, no text, no deity figures or statues, no religious symbols, no crescent moons, no star shapes, no diyas, no lanterns in the sky. Main subject centred in the middle half of the frame."
- **SKY (tile 1):** "Top of one tall vertical panorama. A vast open dusk sky, deep indigo at the top edge melting into rose and soft amber lower down, a few long painterly clouds catching rose light, lots of calm empty sky. Only in the bottom quarter, centred, the topmost golden finials and tips of the highest palace domes begin to rise into view, lit warmly from below."
- **CROWN (tile 2):** "Continue the same scene straight downward: the crown of the palace — a large central golden dome ringed by smaller cupolas and open pavilions, ornate sandstone parapets, marigold and rose garlands draped between them, glowing amber windows; the same sky colours and light continue behind."
- **FACADE (tile 3):** "Continue straight downward: the grand palace facade — tiers of carved ivory and sandstone balconies and latticed windows glowing amber, rows of scalloped arches hung with marigold and rose garlands, a tall central arched gateway with deep red curtains at the bottom centre."
- **COURTYARD (tile 4):** "Continue straight downward, through the gateway into a marble courtyard: a tiered fountain in the centre with floating rose petals, flower urns on pedestals, glowing arcades on both sides, garlands overhead, warm amber light on polished marble."
- **CARPET (tile 5):** "Continue straight downward: the marble floor gives way to a wide deep-teal carpet runway with a thin gold border running toward the viewer, the courtyard edges falling softly into shadow; the lower part of the frame becomes plain, flat, deep teal with no detail."

## 1B — Scroll system
### Strip & layout
- REQ-116 [always] The system shall stack the strip tiles with zero gap (display:block, no line-height gaps).
- REQ-117 [state] While the viewport is ≥900px wide and landscape, the system shall render the strip at 100vw.
- REQ-118 [state] While the viewport is a phone or portrait, the system shall render the strip at 200vw, centred (margin-left −50vw), with overflow-x hidden.
- REQ-119 [always] The system shall load tiles 1–2 eagerly and lazy-load the rest with async decoding.
- REQ-120 [always] The system shall show the dome tips just peeking up from the bottom of the first screen on both phone and desktop (interpreted: desktop may start the strip with a negative top offset that crops plain sky to match).
- REQ-121 [always] The system shall start the invitation content on the flat teal at the bottom of the strip and continue it on #0F5E5A with the 6% damask, with no visible line.
- REQ-122 [always] The system shall not apply CSS filters, blend overlays or a vignette over the teal part of the strip or the page (interpreted: keeps the teal match exact).
- REQ-123 [always] The system shall apply a light film grain over the sky-to-courtyard portion only (interpreted).

### Scroll feel
- REQ-124 [always] The system shall use native scroll smoothed by Lenis (lerp 0.08), with no pinned sections and no scroll-jacking.
- REQ-125 [always] The system shall keep touch scrolling native (interpreted: Lenis smooths wheel and trackpad only).
- REQ-126 [always] The system shall drive all parallax with translate3d in one rAF loop from scroll position.
- REQ-127 [always] The system shall give the palace about 3 phone screens and about 5 desktop screens of scrolling before the carpet reaches the viewport centre.

### Layers
- REQ-128 [always] The system shall scroll the strip at speed 1.0.
- REQ-129 [always] The system shall place "Kabir & Ira" (Cormorant Garamond Light Italic, gold-foil ampersand) and the date line on the sky at speed 0.7.
- REQ-130 [always] The system shall render back lanterns: 14 small, speed 0.85, 1.5px blur.
- REQ-131 [always] The system shall render mid lanterns: 12 medium, speed 1.15.
- REQ-132 [always] The system shall render front lanterns: 8 large (90–150px), speed 1.5, passing in front of the architecture.
- REQ-133 [state] While on a phone, the system shall render 60% of each lantern count (8 / 7 / 5).
- REQ-134 [always] The system shall draw each lantern as inline SVG: a tapered paper lantern with 5 ribs, gold cap and base, radial glow Marigold #F2A93B → Amber #E8892B → Rani Pink #C2406F, and a soft bloom.
- REQ-135 [always] The system shall sway each lantern ±6px with a slow independent upward float (12–20s loop) on top of the scroll parallax.
- REQ-136 [always] The system shall spread the lanterns down the whole sky-to-courtyard length.
- REQ-137 [always] The system shall show 3–4 lanterns visibly drifting on the first screen.
- REQ-138 [always] The system shall show one front-layer guest lantern carrying the ?guest= name in Pinyon Script gold, crossing the dome during the first screen of scrolling.
- REQ-139 [always] The system shall render the guest-lantern text at ≥32px on phone.
- REQ-140 [always] The system shall move the guest lantern slower than the other front lanterns.
- REQ-141 [unwanted] If there is no guest name, then the system shall write "With love" on the guest lantern.
- REQ-142 [unwanted] If the guest name is too long for one line, then the system shall wrap it onto two lines on the lantern body (interpreted).
- REQ-143 [always] The system shall drift 12 marigold petals down over the fountain and carpet area only.
- REQ-144 [state] While scroll goes from 0 to 25% of the strip height, the system shall raise a multiply gradient over the sky portion from opacity 0 to 0.35, shifting rose-dusk to deep indigo.
- REQ-145 [state] While the dome is on screen, the system shall bloom canvas fireworks around it (round peony bursts, gold and pink, never star-shaped).

### Carpet moment
- REQ-146 [event] When the carpet reaches the viewport centre, the system shall draw the gold arch-monogram outline with stroke-dashoffset tied to scroll.
- REQ-147 [event] When the arch outline completes, the system shall fade in "K & I" inside it.
- REQ-148 [event] When "K & I" is in, the system shall bring in "INVITE" and the names on the carpet in the same scroll.

### Gate
- REQ-149 [always] The system shall use the top of the strip as the opening screen (sky + names + "Dear Priya & family" pill + "Click to open" + "Skip intro"), with scroll locked until opened.
- REQ-150 [event] When "Skip intro" is activated, the system shall scrollTo(0,0), unlock, then smooth-scroll to the monogram.

### Reduced motion
- REQ-151 [state] While prefers-reduced-motion is set, the system shall disable parallax.
- REQ-152 [state] While prefers-reduced-motion is set, the system shall keep lanterns static and turn off fireworks and petals.

### Placeholder
- REQ-153 [state] While the real tiles are unapproved, the system shall use a procedurally made placeholder strip of the same size and tile layout (no old plates), swappable by changing one path.

## Quality requirements
```
Q-12 Tag: Performance.FirstScreen
     Scale: seconds until the first screen (sky, names, pill, button) is visible on a mid-range phone at 390x844
     Meter: Playwright/Chrome, CDP throttling ~9 Mbps / 170 ms RTT, CPU 4x, median of 3 cold loads
     Must: 2.5 s
     Plan: 1.8 s

Q-13 Tag: Visual.TileSeams  (breaks: trust)
     Scale: visible seams, gaps or brightness/colour jumps at the 4 tile boundaries
     Meter: 100% zoom review of the stitched strip + live screenshots at each boundary, both viewports; human sign-off
     Must: 0
     Plan: 0

Q-14 Tag: Visual.TealSeam  (breaks: trust)
     Scale: max RGB delta between the strip's flat-teal bottom and the page background
     Meter: pixel sampling across the boundary at both viewports
     Must: 0
     Plan: 0

Q-15 Tag: Visual.ArtIntegrity  (breaks: cosmetic, hard rules)
     Scale: tiles with melted windows, warped domes, stray objects, text, figures, statues, crescents, star shapes or sky lanterns
     Meter: human, 100% zoom on every tile
     Must: 0
     Plan: 0

Q-16 Tag: Visual.StyleConsistency
     Scale: tiles that switch rendering style (painted vs photoreal) or lighting
     Meter: human, side-by-side review of all 5 tiles
     Must: 0
     Plan: 0

Q-17 Tag: Motion.Smoothness
     Scale: median fps during a continuous scroll through the strip
     Meter: Chrome performance trace at 390x844 with CPU 4x, plus 1470x708
     Must: 45 fps
     Plan: 60 fps

Q-18 Tag: UX.ScrollFeel  (breaks: it broke on my device)
     Scale: complaints of hijacked, laggy or non-native scroll on wheel, trackpad or touch
     Meter: human, real phone + trackpad laptop
     Must: 0
     Plan: 0

Q-19 Tag: UX.GuestLanternReadable
     Scale: share of 3 testers who can read the guest name on the lantern while scrolling normally
     Meter: human
     Must: 2/3
     Plan: 3/3

Q-20 Tag: Pacing.PalaceLength
     Scale: screens scrolled from first screen until the carpet reaches viewport centre
     Meter: Playwright measurement at 390x844 and 1470x708
     Must: ≥2.5 phone / ≥4.5 desktop
     Plan: ~3 phone / ~5 desktop
```

## 1A Revision (user decision after the FLUX.2 tile-3 failure) — supersedes REQ-105..REQ-108 and the 1A prompt list above
- REQ-154 [always] The system shall generate ALL 5 tiles with the FLUX.1 [pro] family (prompt + mask fill for outpainting), regenerating tiles 1–2 so the strip has one style.
- REQ-155 [always] The system shall use the same model, settings and seed approach for every tile, and log the exact prompt, endpoint, seed and parameters per tile in /app/frontend/public/strip-review/prompts.json.
- REQ-156 [always] The system shall compose the strip as ONE continuous straight-on view: the camera never changes angle, it only tilts down the same scene, so lower tiles are what is closer to the viewer.
- REQ-157 [always] The system shall keep the central axis (dome → grand archway → fountain → carpet centre line) on x = 896 in every tile, checked after each tile.
- REQ-158 [always] The system shall fill the full 1792px width, with palace wings and pavilions continuing to both edges, slightly darker and quieter than the centre.
- REQ-159 [always] The system shall place every seam on a calm horizontal band (cornice, garland row, plinth, floor line), never through a dome, an arch top or the fountain.
- REQ-160 [always] The system shall match the kit plates' richness: scalloped arches, carved jharokha balconies, small domed chhatri pavilions, mirror-work inlay catching the light, dense marigold and rose garlands, glowing amber windows; crisp edges and clear light/shadow shapes, not noisy texture.
- REQ-161 [always] The system shall keep the top 60% of tile 1 open, smooth sky and the bottom 25% of tile 5 plain flat #0F5E5A, with no ornament in either.
- REQ-162 [always] The system shall keep the sky smooth and darker than the code lanterns.
- REQ-163 [always] The system shall warm the light progressively downward, making the forecourt and fountain the brightest, warmest part of the strip.
- REQ-164 [always] The system shall size the fountain at about 40% of the tile width.
- REQ-165 [always] The system shall run the carpet's gold borders toward the fountain as the vanishing point, with a faint woven pattern that fades to plain flat #0F5E5A by the bottom 25% of tile 5.
- REQ-166 [always] The system shall check each tile at phone crop (centre 50%, shown about 390px wide), where the dome, arch and fountain must read instantly.
- REQ-167 [event] When tiles 1–2 are generated, the system shall publish them at full resolution (1792x1344) on the review page and STOP for user approval before tiles 3–5.
- REQ-168 [unwanted] If a tile fails after 2 tries, then the system shall stop and show the attempts (never finish with plain empty outpaint).

Segment prompts v2 (user-authored; each + shared style line + richness line + hard rules):
- **Tile 1 (sky):** "Open dusk sky, deep indigo at top fading to rose and amber, soft painted clouds, upper 60% empty. At the bottom edge only the gilded tips of three palace domes and two chhatri cupolas rise into frame."
- **Tile 2 (crown):** "Continuing straight down: the palace crown, large central ivory dome with gold finial, flanking chhatri pavilions, jharokha balconies with pink-red canopies, garlands between towers, windows glowing amber."
- **Tile 3 (facade base):** "Continuing straight down the same palace front: tiers of scalloped arched galleries, hanging brass lamps in the arches, the grand central archway with crimson curtains tied back, ending at the palace's ground-level plinth and wide marble steps."
- **Tile 4 (forecourt):** "Continuing straight down, the marble forecourt in front of the steps, seen from the same eye level: a three-tier fountain centred directly below the archway, rose bushes in brass urns on both sides, lamp posts, and the start of a deep teal carpet (#0F5E5A) with a thin gold border running from the fountain toward the viewer."
- **Tile 5 (carpet):** "Continuing straight down, the teal carpet comes closer and widens until it fills the full width, then the bottom 25% is plain flat #0F5E5A with no texture."

## 1A Resolution workaround (orchestrator-approved)
- REQ-169 [always] The system shall generate the strip at a native working width of 1232px (tiles 1232x924, 308px context, fill canvas 1232x1232), then upscale the stitched 1232x4620 strip non-generatively (ESRGAN x2, then Lanczos) to 1792x6720.
- REQ-170 [always] The system shall generate tile 1 with FLUX1.1 [pro] text-to-image and tiles 2–5 with flux-pro/v1/fill, with fixed seeds logged in prompts.json.
- REQ-171 [always] The system shall correct tile 5's bottom 25% to exact #0F5E5A after the upscale and store that tile losslessly so it decodes exactly.

# STAGE A (v3) — The Main Journey, Made Lavish
Goal: replace the placeholder with the real painted strip and layer the journey so every screen has something moving, glinting or reacting, plus an optional sound layer. Stop after Stage A with screenshots at 0/15/30/45/60/75/90% (1470x708 + 390x844). Event worlds (cards becoming doors) are Stage B, NOT now.

## A1 Real art
- REQ-172 [always] The system shall wire the approved real strip into /strip/ and remove the vector placeholder completely from the page.
- REQ-173 [event] When the stitched strip is ready, the system shall publish it for user review before wiring it in (tiles 1–2 checkpoint first, then the full strip).

## A2 Detail layers (all code, subtle, parallax, anchored to art coordinates in config)
- REQ-174 [always] The system shall hang a marigold-and-mango-leaf toran garland across the very top of the first screen, swaying gently.
- REQ-175 [event] When scrolling starts, the system shall lift the toran up and out of frame like a curtain.
- REQ-176 [always] The system shall drape 4–6 catenary fairy-light strings of tiny warm bulbs between the palace towers, aligned with the towers in the art.
- REQ-177 [always] The system shall twinkle the fairy-light bulbs at random (canvas).
- REQ-178 [event] When the dome first comes on screen, the system shall fly a flock of 5–7 green SVG parakeets with wing-flap across in front of it, left to right, once per page load (interpreted).
- REQ-179 [always] The system shall flash 20–30 tiny soft 4-point cross-shaped glints (not star shapes) briefly on the facade as it scrolls past.
- REQ-180 [always] The system shall drift very small gold-dust particles at 25% opacity throughout the journey.
- REQ-181 [always] The system shall bloom round peony fireworks in gold and Rani Pink around the dome while it is on screen.
- REQ-182 [event] When the guest taps or clicks the sky, the system shall launch one peony firework at that point.
- REQ-183 [always] The system shall perch an SVG peacock on the palace railing at the forecourt.
- REQ-184 [state] While a pointer or gyro is available, the system shall turn the peacock's head to follow the cursor or device tilt.
- REQ-185 [unwanted] If gyro permission is denied or unavailable on a phone, then the system shall idle the peacock's head with a gentle look-around (interpreted).
- REQ-186 [event] When the guest taps the peacock, the system shall fan its tail with a shimmer.
- REQ-187 [always] The system shall animate the fountain with 3 arcs of falling droplets (canvas) aligned to the fountain in the art.
- REQ-188 [always] The system shall emit a ripple ring on the fountain pool every 1.5s.
- REQ-189 [always] The system shall float petals on the fountain pool.
- REQ-190 [event] When the carpet reaches the viewport centre, the system shall draw a rangoli border (marigold orange, Rani Pink, white) along both carpet edges, scroll-linked, before the gold monogram arch draws.
- REQ-191 [always] The system shall compose the rangoli from floral and geometric motifs only, with no sacred symbols (no swastik, om, kalash or deity motifs) (interpreted).
- REQ-192 [state] While the forecourt is on screen, the system shall start marigold and rose petal rain that settles onto the carpet.
- REQ-193 [always] The system shall keep the guest lantern ("Priya" / "With love") floating past the dome as already built.
- REQ-194 [state] While on a desktop pointer device, the system shall show a soft warm glow following the cursor.
- REQ-195 [event] When the desktop cursor moves fast, the system shall trail a few petals behind it.
- REQ-196 [state] While on a phone, the system shall keep at most 120 particles alive at once across all layers.

## A3 Sound
- REQ-197 [always] The system shall show a sound toggle at the bottom-right, at least 44px, off by default.
- REQ-198 [state] While sound is on and the sky is on screen, the system shall play a soft shehnai pad.
- REQ-199 [event] When the dome lands on screen with sound on, the system shall play a dhol roll once.
- REQ-200 [state] While sound is on and the forecourt is on screen, the system shall play fountain water.
- REQ-201 [unwanted] If no audio files exist at /audio/shehnai.mp3, /audio/dhol-roll.mp3 or /audio/fountain.mp3, then the system shall synthesise each sound with the Web Audio API.
- REQ-202 [always] The system shall crossfade between sound zones with no clicks or abrupt cuts (interpreted).
- REQ-203 [always] The system shall keep the approved shutter click on "Click to open" independent of the ambient toggle (interpreted).

## Stage A rules
- REQ-204 [always] The system shall make every Stage A interaction work by touch with tap targets of at least 44px.
- REQ-205 [always] The system shall keep important UI clear of the browser bars using svh units and safe-area insets.
- REQ-206 [state] While prefers-reduced-motion is set, the system shall stop the toran sway, parakeets, glints, gold dust, fireworks, fountain motion, petal rain and cursor trail, keeping still art and all content.
- REQ-207 [always] The system shall pause canvas and rAF work while the tab is hidden.

Q-21 Tag: Visual.Liveliness
     Scale: screenshots (every 10% of page height, both viewports) with no visible motion layer (moving, glinting or reacting element)
     Meter: Playwright screenshot pairs 500 ms apart at each point, diffed outside the strip art
     Must: 0
     Plan: 0
Q-22 Tag: Performance.PhoneParticles
     Scale: max live particles on phone; median fps while scrolling the full journey
     Meter: counter hook + Chrome trace at 390x844, CPU 4x
     Must: ≤120 particles, ≥45 fps
     Plan: ≤100 particles, 60 fps
Q-23 Tag: Visual.ArtAlignment  (breaks: cosmetic)
     Scale: px offset between code layers (fairy lights, fountain droplets, peacock on railing, rangoli on carpet edges) and their anchors in the art
     Meter: screenshots at both viewports, human check
     Must: ≤12 px
     Plan: ≤4 px

## 1A Tile-1 decision (user): build upward from the crown
- REQ-208 [always] The system shall generate the CROWN tile first with FLUX1.1 [pro] text-to-image (user's tile-2 words + style + richness + hard rules), with the top of the main dome's finial about 15% down from the tile's top edge, the dome centred on the strip axis (x=616 at 1232 working width = x=896 at 1792), and clean sky above it.
- REQ-209 [always] The system shall generate the SKY tile by flux-pro/v1/fill masking upward from the crown tile's top 308px, using the user's tile-1 sky prompt, so seam 1/2 falls on a calm sky band.
- REQ-210 [always] The system shall then fill tiles 3–5 downward as planned.

## Stage A fold-ins (user decision)
- REQ-211 [always] The system shall serve Open Graph + Twitter card meta in the static HTML: title "Kabir & Ira · 12-14 Feb 2027 · Udaipur", description "You're invited to three days of colour, music and celebration by the lake.", og:image = a 1200x630 image of the top of the real strip with the names, absolute URL. (Supersedes F-26 copy.)
- REQ-212 [always] The system shall show a WhatsApp share button on the invitation page.
- REQ-213 [event] When the guest taps the share button, the system shall open WhatsApp with the current URL keeping ?guest=.
- REQ-214 [always] The system shall show a countdown to 2027-02-12T11:00:00+05:30 on the invitation page under the dates: days / hours / minutes / seconds in Italiana numerals on small gold arches.
- REQ-215 [unwanted] If the countdown target has passed, then the system shall show "The celebrations have begun".
- REQ-216 [always] The system shall show a "Save the dates" button next to the countdown.
- REQ-217 [event] When the guest taps "Save the dates", the system shall download an .ics with five VEVENTs in Asia/Kolkata (Haldi 12 Feb 11:00–13:00; Mehendi 12 Feb 16:00–19:00; Sangeet 13 Feb 19:30–23:30; Baraat & Wedding Ceremony 14 Feb 17:30–20:30; Reception 14 Feb 21:00 – 15 Feb 01:00), each with location "Aravali Palace (fictional), Udaipur, Rajasthan".
- REQ-218 [unwanted] If the browser blocks the download, then the system shall still open the .ics file in a new tab (interpreted).
- REQ-219 [always] The system shall keep the shutter click on "Click to open" (default kept; user did not object).

## 1A v4 — Nano Banana Pro one-shot strip (user decision; supersedes REQ-105..110, REQ-154, REQ-169..171, REQ-208..210)
- REQ-220 [always] The system shall generate the strip with Nano Banana Pro on fal.ai (Emergent Universal Key), as ONE tall portrait image about 1:4 at 4K.
- REQ-221 [event] When the first call returns, the system shall report the real output pixel size before any further processing.
- REQ-222 [unwanted] If the tallest supported ratio is shorter than about 1:4, then the system shall report it and use the two-halves plan (REQ-227..230), never stretching or cropping to fake the ratio.
- REQ-223 [always] The system shall fill the height top to bottom in these approximate shares: sky 15% (top part empty for the names) / palace crown and domes 22% / facade with arched galleries and grand archway 23% / forecourt with the three-tier fountain 22% / teal carpet widening to flat #0F5E5A 18%.
- REQ-224 [always] The system shall make the palace BIG: crown and facade fill the full width, not a small palace floating in sky.
- REQ-225 [always] The system shall keep one straight-on view with the central axis (dome → archway → fountain → carpet) exactly centred, plus the same style line, richness notes and hard rules as before.
- REQ-226 [always] The system shall resize the result to 1792 wide, sample and correct the bottom to exact #0F5E5A, cut WebP tiles 1344 high (a shorter final tile is allowed), and show the full image plus the tiles before wiring anything in.
- REQ-227 [unwanted] If the one-shot result comes out with a small palace or ignores the shares after 2 tries, then the system shall fall back to Nano Banana Pro on the crown tile alone, extending down and up with its image editing (same plan as before).
- Two-halves plan (only if 1:4 is not available):
  - REQ-228 [always] The system shall paint the top half at 9:16 (sky, crown and facade down to the archway and the top of the steps, with the steps band in its bottom 10%).
  - REQ-229 [always] The system shall create the bottom half by EXTENDING DOWN from the top half with Nano Banana Pro edit, feeding the bottom ~25% of the top half as context (never as a separate image): steps → forecourt + fountain → teal carpet → flat #0F5E5A.
  - REQ-230 [always] The system shall join the halves exactly on the steps band, blending the overlap over ≥150px, with the axis at the exact centre in both.
  - REQ-231 [unwanted] If the seam is still visible after 2 tries, then the system shall stop and show the attempts.
- REQ-232 [always] The system shall log every call (endpoint, prompt, seed, parameters, returned size) in /strip-review/prompts.json.

## Stage A decisions (user)
- REQ-233 [always] The system shall keep the slow gold sheen on the countdown arches and celebration cards (approved).
- REQ-234 [always] The system shall keep the faint 25% gold dust drifting over the teal invitation page, with the teal seam still delta 0 when sampled outside specks (approved).
- REQ-235 [always] The system shall re-roll the Nano Banana Pro strip ONCE (forecourt ~22% with the fountain standing clear of the steps on open marble, fountain ~40% of width, warmer dusk with more glowing amber windows), keeping seed 3101 as backup.
- REQ-236 [event] When the re-roll is done, the system shall wire in whichever strip better meets the shares and the 100% QC, keeping both on /strip-review/ side by side for a one-word user swap (interpreted: the user skipped notes, so the default applies).
- REQ-237 [always] The system shall re-anchor all art-aligned layers (fairy-light towers, parakeet path, glints on the facade, peacock railing, fountain droplets and pool, rangoli on the carpet edges, petal settle zone) to the wired painting.
- REQ-238 [always] The system shall re-render the 1200x630 og:image from the wired painting's top with the names.
- REQ-239 [always] The system shall delete the placeholder strip once the real one is wired in.

# Opening v5 — gate removed, real sky, reference layers (user request; supersedes REQ-149, REQ-150, REQ-19..REQ-25 gate/lock/shutter, REQ-145/181/182 old fireworks, REQ-174/175 toran-on-first-screen pending confirmation)
Reference: user-supplied /tmp/sky/opening-sky-reference.html + fireworks.js (sha256 recorded below). Match the reference.
- REQ-386 [always] The system shall make the page scrollable immediately on load, with no "Click to open" button, no "Skip intro" and no scroll lock.
- REQ-387 [always] The system shall show at the bottom of the first screen the guest pill (greeting rules unchanged) and "SCROLL TO ENTER" with the dripping gold line, exactly as the reference (.cue).
- REQ-388 [event] When the page loads with a chapter hash (#haldi, #mehendi, #sangeet, #wedding, #reception), the system shall scroll straight to that chapter after layout settles.
- REQ-389 [unwanted] If there is no hash or an unknown one, then the system shall load at the top.
- REQ-390 [always] The system shall keep the sound toggle bottom-right and start sound only after the guest taps it.
- REQ-391 [always] The system shall show "Kabir & Ira" with the gold Pinyon ampersand and the date pill styled as in the reference, plus the reference's "Tap the sky" hint top-right.
- REQ-392 [always] The system shall stack the first-screen layers back to front: sky plate > far lantern canvas (60 desktop / 34 phone, small, slightly blurred) > fireworks canvas > near lantern canvas (14 desktop / 8 phone, big, glowing) > names, date pill, scroll cue; lantern code copied from the reference as is.
- REQ-393 [always] The system shall generate a painted dusk sky plate with fal.ai Nano Banana Pro in the palace-strip style: deep indigo at the top, layered soft clouds lit rose and amber, glowing orange-gold near the horizon; no lanterns, fireworks, moon or stars painted in. 1920x1200 desktop plus a 9:16 phone crop, WebP, logged and shown on /strip-review/.
- REQ-394 [state] While the sky plate is not ready, the system shall use the reference's SVG cloud layers.
- REQ-395 [always] The system shall drift the clouds slowly (translateX 2% over 40s, looping).
- REQ-396 [always] The system shall include fireworks.js byte-for-byte unchanged and mount it on the fireworks canvas with RoyalFireworks.mount(fwCanvas, { autoplay:true, openingSalvo:5, tapTarget: heroSection }).
- REQ-397 [event] When the guest taps the sky, the system shall launch a shell at that spot.
- REQ-398 [state] While the hero is out of view, the system shall pause the fireworks (fw.pause()), resuming with fw.play() when it returns (IntersectionObserver).
- REQ-399 [always] The system shall delete the old small fireworks.
- REQ-400 [state] While the guest scrolls, the system shall keep the journey behaviour (palace rising from below, names fading up) with fireworks and lanterns continuing behind until the palace takes over.
- REQ-401 [always] The system shall blend the new sky plate seamlessly into the strip's painted sky, with no visible seam or colour step where the palace rises (interpreted).
- REQ-402 [event] When the guest first taps anywhere (sky or sound toggle), the system shall request the iOS motion permission for gyro features (interpreted: there is no gate tap any more).
- REQ-403 [always] The system shall keep the link preview untouched.
- REQ-404 [always] The system shall keep the first screen visible in ≤2.5s on a throttled phone (production build).
Carry-over fixes:
- REQ-405 [always] The system shall show the Reception palace with no visible rectangular box or hard vertical edges against the cut-paper hills at 1470x800 (iteration-5 bug).
- REQ-406 [always] The system shall keep chapter "day · time · venue" lines from breaking inside a venue name on phone (e.g. "Garden Pavilion" stays together).

## Opening v5 — user decisions
- REQ-407 [always] The system shall remove the toran from the first screen.
- REQ-408 [always] The system shall use ONE lantern design across the whole page: the reference swarm sprite; no old SVG lanterns remain.
- REQ-409 [always] The system shall redraw the "Priya" guest lantern with the reference sprite, larger (~90px phone / ~120px desktop), carrying the guest name in gold Pinyon Script on its body, slowed so the name reads as it crosses the dome.
- REQ-410 [always] The system shall keep the lanterns further down the palace with the reference sprite, about half the previous count, in 3 depths using the reference blur and speed rules.
- REQ-411 [event] When the guest taps the sky for the FIRST time, the system shall play a 120ms white shutter flash (always) and the camera click (only if sound is on), then launch the firework at that spot; later taps only launch.
- REQ-412 [event] When the share card is generated, the system shall play the shutter flash and click (click only if sound is on) as if the photo was just taken, then show the card.
- REQ-413 [state] While prefers-reduced-motion is set, the system shall skip the flash and keep only the click (if sound is on).
- REQ-414 [always] The system shall never block scrolling for the shutter.
- REQ-415 [always] The system shall launch sky fireworks only on a real tap (pointerup within 350ms and under 10px of movement), never at the start of a scroll swipe.
- REQ-416 [always] The system shall use the user's updated fireworks.js (with the built-in tap fix and the onTap option) unchanged once it is supplied, mounted as RoyalFireworks.mount(fwCanvas, { autoplay:true, openingSalvo:5, tapTarget: heroSection, onTap: firstTapShutterOnce }).
- REQ-417 [unwanted] If the updated engine is not yet supplied, then the system shall mount the current engine with interactive:false and use a wrapper tap detector that calls fw.launch() with the same 350ms / 10px rule, keeping the engine file unchanged (interpreted).
- REQ-418 [state] While sound is on, the system shall give each burst a soft, quiet, distant thump with randomised pitch, plus a light crackle for chrysanthemums (Web Audio), staying silent when sound is off.
- REQ-419 [always] The system shall paint the sky plate and the names on the very first frame, before JS runs (no blank or black frame), through static HTML/CSS and a preloaded plate.
- REQ-420 [event] When the guest first scrolls, the system shall fade out the "SCROLL TO ENTER" cue.
- REQ-421 [state] While the measured frame rate stays below ~45fps for a sustained window (e.g. 2s), the system shall halve the far-lantern count automatically.
- REQ-422 [always] The system shall ship the user's updated fireworks.js byte-for-byte (sha256 51c82e83447174888fc2c707c43525f8b2ca9e96cbc14df485eb6f469d981de8), mounted with onTap: firstTapShutterOnce, and remove any interim wrapper tap detector (supersedes REQ-417).

# Opening v6 — scroll glitch fix (smears, seams, two skies) + scrollable from first paint (user request)
Do NOT change how anything looks at the top (approved).
- REQ-423 [always] The system shall delete the old fireworks canvas (class "fireworks", absolute, top 0, separate from .sky-fw) and all of its JS.
- REQ-424 [always] The system shall let only RoyalFireworks on .sky-fw draw fireworks in the opening and palace-journey region, removing any other firework or particle loop drawing there (interpreted: approved chapter and finale effects further down stay).
- REQ-425 [always] The system shall hold the whole sky stack (.sky-plate + far lantern canvas + .sky-fw + near lantern canvas) in ONE container with position: sticky; top: 0; height: 100svh, spanning the hero AND the sky part of the palace strip.
- REQ-426 [always] The system shall mask strip-01 with mask-image: linear-gradient(to bottom, transparent 0%, transparent 45%, #000 70%), so the strip's painted sky fades out and the domes rise in front of the single live sky.
- REQ-427 [always] The system shall show exactly one sky: no second sky, no sampled-colour sky extension, no seam.
- REQ-428 [state] While the palace crown fills the screen, the system shall fade the sky stack's opacity from 1 to 0 over about one screen of scroll, then set visibility: hidden and call fw.pause().
- REQ-429 [event] When the guest scrolls back up into that range, the system shall fade the sky stack back in and call fw.play().
- REQ-430 [always] The system shall size the sky canvases to the sticky container (ResizeObserver), never to the page.
- REQ-431 [always] The system shall give .sky-plate width 110%, left −5%, height 100%, object-fit: cover, with the 40s cloud drift at most translateX(±3%), so its edges never enter the screen at any window size.
- REQ-432 [always] The system shall show no streaks, smears, or horizontal or vertical seams while scrolling from the top to the Haldi chapter and back, at 1470x800 and 390x844, with fireworks staying sharp.
- REQ-433 [always] The system shall make the page scrollable from the very first paint, before React loads (static shell with the real scroll height).
- REQ-434 [event] When React takes over, the system shall keep the current scroll position and visuals with no jump, flash or re-layout.
