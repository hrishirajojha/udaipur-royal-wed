# Phase 2 — Pass 1: Colour Chapters + Wish-Lantern Finale (v2)
Version: phase-2 (v2). It REPLACES the Stage B "event worlds" plan: REQ-240..REQ-303 are retired and the half-built world code is removed.

## Goal
After the celebrations cards, the page continues as five brisk full-screen colour chapters (Haldi, Mehendi, Sangeet, Baraat & Wedding, Reception). In each, one lavish painted hero object rises up through the colour boundary as you scroll and settles centre-screen. Then comes a night-sky finale: the guest releases a wish lantern, 60 lanterns fill the sky, and a gold-framed share card appears to download or share. The closing line and footer end the page. Context and hard rules: `../overview.md`.

**Keep EXACTLY as approved (Stage A):** the palace journey, gate, invitation, countdown, buttons and cards (look and behaviour), plus the link preview (OG/Twitter image, title and description: do not touch).

## Functional requirements

### Clean-up
- REQ-304 [always] The system shall remove all half-built event-world code (card doors, hash routing, world components, world styles and effects) and restore the invitation, countdown, buttons and cards to the approved Stage A look and behaviour.
- REQ-305 [always] The system shall leave the OG/Twitter meta and /og/og-image.jpg unchanged.

### Card navigation
- REQ-306 [event] When a celebration card is clicked or tapped, the system shall smooth-scroll to that event's chapter.
- REQ-307 [always] The system shall make each card keyboard-operable (Enter/Space), with a focus ring shown only on keyboard focus and no other visual change (interpreted).

### Chapters (shared)
- REQ-308 [always] The system shall place five full-screen chapters after the celebrations cards, in order: Haldi, Mehendi, Sangeet, Baraat & Wedding, Reception.
- REQ-309 [always] The system shall pin each chapter for about 150vh of scroll, taking at most about 1.5 screens of scroll per chapter.
- REQ-310 [always] The system shall show in each chapter the event name large in Italiana, the day, time and venue in Tenor Sans, and a dress-code line.
- REQ-311 [state] While a chapter scrolls in, the system shall raise its painted hero object from below the section boundary, overlapping the previous section's colour, then settle it centre-screen (scrubbed).
- REQ-312 [state] While scrolling between chapters, the system shall crossfade the background colours.
- REQ-313 [always] The system shall drive all chapter motion with GSAP ScrollTrigger scrub on native scroll, kept in sync with the existing Lenis smoothing, with no scroll-jacking.
- REQ-314 [always] The system shall size pinned chapters with 100svh and call ScrollTrigger.refresh() after chapter images load.
- REQ-315 [always] The system shall keep chapter text at ≥4.5:1 contrast on its background (e.g. Midnight text on turmeric) (interpreted).
- REQ-316 [state] While prefers-reduced-motion is set, the system shall show each chapter with its hero already settled and no animated extras.

Chapter data (copy exactly):
| chapter | when · venue | background | hero object | extra | dress code |
|---|---|---|---|---|---|
| Haldi | Fri 12 Feb · 11:00 AM–1:00 PM · Sun Courtyard | Turmeric #E8B400 | a brass urn overflowing with marigolds and turmeric paste | turmeric splash shapes bloom in behind it as you scroll | Yellow and white. |
| Mehendi | Fri 12 Feb · 4:00–7:00 PM · Garden Pavilion | Henna green #4F6B2A | an elegant open palm, SVG line art, hand only | henna draws on the palm line by line with scroll (fingertips → paisleys → florals → vines up the wrist), deepening to maroon-brown at the end | Greens and pinks. |
| Sangeet | Sat 13 Feb · 7:30–11:30 PM · Mirror Hall | Midnight #0B1230 with a Rani Pink glow | a decorated dhol with a mirror-mosaic disco ball above it | 3 spotlights sweep and cross; confetti falls; tap the dhol for a beat | Sequins and dancing shoes. |
| Baraat & Wedding | Sun 14 Feb · 5:30–8:30 PM · Lake Lawn | Crimson #9E1B32 | an ivory-and-gold vintage open-top car, front view, decorated with marigold strings | the car drives UP the screen through the boundary as you scroll, growing slightly, with petals bursting behind it | Jewel tones. |
| Reception | Sun 14 Feb · 9:00 PM–1:00 AM · Lake Terrace | Deep indigo #141C4A | the palace at night across the lake | lanterns rise from the water as you scroll | Black tie, Indian or Western. |

- REQ-317 [state] While the Haldi chapter scrolls, the system shall bloom turmeric splash shapes behind the urn.
- REQ-318 [state] While the Mehendi chapter scrolls, the system shall draw the henna pattern onto the palm line by line (stroke-dashoffset) in the order fingertips, paisleys, florals, vines up the wrist.
- REQ-319 [event] When the henna pattern completes, the system shall deepen its colour to maroon-brown.
- REQ-320 [state] While the Sangeet chapter is on screen, the system shall sweep 3 crossing spotlights and fall confetti.
- REQ-321 [event] When the guest taps the dhol, the system shall play a dhol beat via Web Audio, even with the ambient sound toggle off.
- REQ-322 [state] While the Wedding chapter scrolls, the system shall drive the car up through the boundary, scaling slightly larger, with petals bursting behind it.
- REQ-323 [state] While the Reception chapter scrolls, the system shall raise lanterns from the water.

### Chapter art
- REQ-324 [always] The system shall generate every hero object (urn, dhol, disco ball, car, night palace across the lake) with fal.ai Nano Banana Pro edit, using a crop of the palace strip as the style reference, then cut out to transparency (proven peacock method).
- REQ-325 [always] The system shall match the palace strip's lavish painted style: fine detail, warm gold light, marigold and rose decoration.
- REQ-326 [always] The system shall keep the art free of people, faces (only the hand in Mehendi), text, deity figures or statues, religious symbols, crescent moons, star shapes and diyas.
- REQ-327 [always] The system shall store each hero as WebP with alpha, at most 1400px tall.
- REQ-328 [always] The system shall draw the Mehendi palm as elegant, anatomically plausible SVG line art, vectorised from clean AI line art if hand-authored paths look crude.
- REQ-329 [unwanted] If an object fails QC after 2 tries, then the system shall stop and report with the attempts.
- REQ-330 [always] The system shall log every generation call in /strip-review/prompts.json and show all hero art on /strip-review/ under "Chapter art".

### Finale: wish lantern + share card
- REQ-331 [always] The system shall place a night-sky finale section as the last section before the footer.
- REQ-332 [always] The system shall show a card "Send a wish to Kabir & Ira" with a text input (max 80 characters, live counter), a "Release your lantern" button and the line "Your wish stays on your phone."
- REQ-333 [unwanted] If the wish is empty or only spaces, then the system shall keep "Release your lantern" disabled (interpreted).
- REQ-334 [event] When the guest releases, the system shall lift the guest's lantern carrying their name from ?guest= ("With love" if none).
- REQ-335 [event] When the guest's lantern has lifted off, the system shall raise 60 more decorative lanterns (no names, no text) to fill the sky.
- REQ-336 [event] When the 60 lanterns rise, the system shall burst a few round gold fireworks (no star shapes).
- REQ-337 [event] When the release sequence ends, the system shall show the share card as the hero of the section.
- REQ-338 [always] The system shall save the guest's own wish and name only in localStorage, inside try/catch, and send nothing anywhere.
- REQ-339 [event] When a guest who released earlier returns, the system shall show their lantern already in the sky with their name, plus the share card.
- REQ-340 [unwanted] If localStorage is unavailable, then the system shall complete the release for the current visit with no error.
- REQ-341 [always] The system shall render the wish and the name as plain text only.
- REQ-342 [always] The system shall render a gold-framed portrait share card on canvas at 1080x1920: the night palace art, "Priya is invited" ("You are invited" with no guest), "Kabir & Ira · 12-14 Feb 2027 · Udaipur", "#KabirWedsIra", in the site fonts, loaded before drawing (interpreted: middots as in the approved OG title).
- REQ-343 [event] When the guest taps "Download", the system shall save the 1080x1920 card image.
- REQ-344 [event] When the guest taps "Share on WhatsApp", the system shall open WhatsApp with the current URL, keeping ?guest=.
- REQ-345 [event] When the guest taps "Share", the system shall open the Web Share sheet with the card image file.
- REQ-346 [unwanted] If file sharing is unsupported, then the system shall hide "Share" and keep Download and WhatsApp.
- REQ-347 [always] The system shall end the page with "Two people. One very long celebration." in Pinyon Script, then the footer "Made with Emergent. Build yours in minutes" linking to https://app.emergent.sh/?utm_source=viral_build&utm_medium=organic_viral_build.

### Pass 1 rules
- REQ-348 [always] The system shall lazy-load each chapter's art about one screen before it arrives.
- REQ-349 [always] The system shall keep total transfer for one full scroll-through at or below about 8 MB.
- REQ-350 [always] The system shall keep every tap target at least 44px.
- REQ-351 [state] While the phone keyboard is open, the system shall keep the wish input and the Release button visible and usable (visualViewport-aware).
- REQ-352 [state] While on a phone, the system shall keep at most 120 live particles at once.
- REQ-353 [always] The system shall pause chapter animation and audio while the tab is hidden.

## Quality requirements
```
Q-31 Tag: Pacing.ChapterBrevity
     Scale: screens of scroll per chapter, from its pin start to its pin end
     Meter: Playwright at 390x844 and 1470x800
     Must: ≤1.6
     Plan: ~1.5

Q-32 Tag: Device.iOSPinStability  (breaks: it broke on my device)
     Scale: visible jumps of pinned chapters when the iOS Safari address bar shows or hides
     Meter: human, real iPhone, one full pass down and up
     Must: 0
     Plan: 0

Q-33 Tag: Visual.HeroArt  (breaks: cosmetic)
     Scale: hero objects with halos or fringes, wrong style, crude shapes or hard-rule breaks
     Meter: human at 100% on /strip-review/, plus phone and desktop screenshots
     Must: 0
     Plan: 0, and "lavish" at a glance

Q-34 Tag: Performance.PageWeight
     Scale: MB transferred for one full scroll-through from a cold load
     Meter: Playwright HAR on the production build
     Must: ≤8 MB
     Plan: ≤6 MB

Q-35 Tag: Visual.ShareCard
     Scale: card defects (wrong size, fallback fonts, blurry art, text overflow with a 40-char name)
     Meter: decoded file check + human
     Must: 0
     Plan: 0

Q-36 Tag: UX.KeyboardOpen
     Scale: phone runs where the wish input or Release button ends up covered by the keyboard
     Meter: Playwright with an emulated reduced visualViewport, plus human check on iPhone
     Must: 0
     Plan: 0

Q-37 Tag: Motion.ChapterFps
     Scale: median fps scrolling through the chapters
     Meter: Chrome trace at 390x844 with CPU 4x
     Must: ≥45
     Plan: 60
```

# Pass 1b — Layered chapter backgrounds (user request after seeing the chapters)
KEEP EXACTLY: every hero object, title, text, colour and existing chapter motion (the user loves them). Add a rich, layered background world BEHIND each hero.

## Shared
- REQ-354 [always] The system shall give each chapter a layered paper-cut collage background behind the hero: 2–3 cut-paper layers in tones of the chapter colour, soft drop shadows between layers, subtle painted texture and the heroes' painted detail style.
- REQ-355 [always] The system shall keep backdrop elements within about 15–25% lightness of the chapter colour, so text (≥4.5:1) and the hero stay clear.
- REQ-356 [always] The system shall place a soft radial glow behind each hero and a gentle edge vignette in each chapter.
- REQ-357 [always] The system shall generate per chapter one wide backdrop (1920x1080, with a portrait-safe centre for phones) plus transparent side pieces for parallax, with fal.ai (Nano Banana Pro edit, style-referenced to the heroes and strip; birefnet cut-outs for side pieces), logged in prompts.json and shown on /strip-review/ "Chapter backgrounds".
- REQ-358 [always] The system shall keep background art free of people, faces, text, deity figures or statues, religious symbols, crescent moons, star shapes and diyas.
- REQ-359 [always] The system shall move 3 depth layers with scroll parallax: back 0.3x, middle 0.6x, front 1.2x.
- REQ-360 [state] While a pointer or gyro is available, the system shall add gentle tilt parallax of 6 / 12 / 20px for back / middle / front.
- REQ-361 [always] The system shall loop ambient life quietly and never place a moving element over the chapter text.
- REQ-362 [state] While on a phone, the system shall keep at most 40 moving particles per chapter.
- REQ-363 [always] The system shall serve all layers as WebP and lazy-load each chapter's layers one screen early.
- REQ-364 [state] While prefers-reduced-motion is set, the system shall show static layers with no ambient motion.
- REQ-365 [always] The system shall keep total transfer for one full scroll-through at or below about 8 MB (interpreted: the Pass 1 budget still applies).

## Per chapter
Haldi (turmeric):
- REQ-366 [always] Back: a cut-paper sunlit courtyard, with scalloped arches and jharokhas in deeper ochre and mustard at the sides and a soft sun glow top-right.
- REQ-367 [always] Middle: a tone-on-tone Sanganeri block-print marigold pattern at 8% opacity, plus marigold strings and a mango-leaf toran hanging from the top edge, swaying.
- REQ-368 [event] When the Haldi chapter enters, the system shall fly a small flock of green parakeets across once.
- REQ-369 [always] Front: slow sun-ray sweeps, drifting marigold petals, and tiny decorative brass bells at the toran ends that swing on scroll.
Mehendi (henna green):
- REQ-370 [always] Back: a cut-paper garden pavilion, with a jharokha frame and arches in deeper greens and banana and monstera leaves layered in the bottom corners.
- REQ-371 [always] Middle: a tone-on-tone paisley and peacock-feather pattern at 7%, plus strings of jasmine and pink roses hanging from the top.
- REQ-372 [always] Front: 4–5 pink-and-gold butterflies flutter around the hand and rest briefly (never covering the text), a few fireflies glow, and glass-bangle stacks in the bottom corners catch light on scroll.
Sangeet (midnight + Rani Pink):
- REQ-373 [always] Back: a shisha mirror-work embroidery wall in deep plum tones (flat cut-paper planes mixed from Midnight and Rani Pink, never a purple gradient wash), with hundreds of tiny mirror discs that glint as the spotlights sweep over them, and heavy deep-pink velvet curtains at the left and right edges.
- REQ-374 [always] Middle: criss-cross strings of warm fairy lights, and disco reflection dots moving slowly across the walls.
- REQ-375 [always] Front: keep the existing confetti, spotlights and dhol tap; add marigold petals to the confetti.
- REQ-376 [always] The system shall scale the Sangeet hero so it fits fully on screen (max-height about 58vh; it is currently cut off at the bottom on desktop).
Baraat & Wedding (crimson):
- REQ-377 [always] Back: a cut-paper lakeside lawn and palace silhouette in deep wine and maroon, with a floral canopy of hanging rose and marigold strings across the top third.
- REQ-378 [always] Middle: a tone-on-tone gold zari brocade pattern at 6%.
- REQ-379 [event] When the car arrives, the system shall lift a flock of pigeons up across the sky.
- REQ-380 [always] Front: golden sparkle trails from small round distant firework bursts; slightly more rose petals than now; cut-paper brass trumpet and drum silhouettes at the far left and right edges, bobbing to an unheard beat.
Reception (deep indigo):
- REQ-381 [always] Back: layered cut-paper Aravalli hills in indigo tones behind the palace, with a soft glow on the horizon.
- REQ-382 [always] Middle: tiny round twinkling dots (not star shapes) in the sky, and distant round gold fireworks blooming slowly.
- REQ-383 [always] Front: more lanterns rising from the water, in 3 depths; two small decorated boats hung with paper lanterns (not oil lamps) gliding slowly across the lake in front of the palace; fireflies along the shore.
- REQ-384 [always] The system shall blend the palace image's left and right edges into the night with a soft mask (no straight edges).
- REQ-385 [always] The system shall remove the pink band at the top of the Reception section so it starts in clean indigo.

Q-38 Tag: Visual.BackdropLegibility
     Scale: chapters where backdrop detail competes with the hero or text (text contrast < 4.5:1, or a human verdict of "busy")
     Meter: contrast sampling behind the text, plus human screenshot review at both sizes
     Must: 0
     Plan: 0
Q-39 Tag: Visual.CollageDepth  (breaks: cosmetic)
     Scale: human verdict on the paper-cut depth (layers, shadows, parallax read as rich and premium)
     Meter: user review of mid-scroll screenshots
     Must: "rich, not flat"
     Plan: "wow"

# Finale v2 — look and spacing (user request). Keep the copy and the wish logic (REQ-331..REQ-347) as built.
## Spacing
- REQ-435 [always] The system shall size the finale to its content plus breathing room: padding ≈12vh top and bottom on desktop, ≈8vh on phone, with no min-height: 100vh on empty areas.
- REQ-436 [always] The system shall order and space the finale as: wish card > 6vh > closing line > 3vh > Emergent link > 4vh bottom padding.
- REQ-437 [always] The system shall fit the whole finale in about 1.5 screens on desktop (share-card state excluded) (interpreted).
## Sky and life
- REQ-438 [always] The system shall paint the finale background as a night-to-dusk gradient: #141C4A at the top > plum #3A1F4F > Rani Pink glow #8A2F5E > warm amber #E8892B along the bottom edge.
- REQ-439 [always] The system shall add the opening's soft cloud layers at low opacity with warm-lit edges.
- REQ-440 [always] The system shall place the night lake palace silhouette (the Reception palace art) small and glowing at the bottom, with its reflection.
- REQ-441 [always] The system shall replace the regular dot grid with about 60 tiny round twinkling dots at random positions and sizes (no star shapes).
- REQ-442 [always] The system shall run the reference lantern swarm (same sprite): 30 far + 8 near on desktop (about 18 + 5 on phone, interpreted), always rising gently behind and around the card.
- REQ-443 [always] The system shall mount a second RoyalFireworks (unchanged engine) on a canvas in the finale with autoplay and interval [1800, 3200], openingSalvo 0, interactive false (interpreted).
- REQ-444 [state] While the finale is off screen, the system shall pause its fireworks and lanterns.
- REQ-445 [event] When the guest releases their lantern, the system shall call fw.salvo(5).
## Wish card
- REQ-446 [always] The system shall style the wish card ivory-to-champagne (#F7EBD3 > #EED9B4) with a thin antique-gold double border and a small marigold-and-rose garland draped across its top edge.
- REQ-447 [always] The system shall set the card text in deep plum #3A1F4F: title in Italiana, helper text in Cormorant italic.
- REQ-448 [always] The system shall render the input white with a gold focus ring.
- REQ-449 [always] The system shall render "Release your lantern" as a bright glowing gold gradient (#F2C35B > #E8892B) with deep plum text and a soft gold glow shadow, clearly tappable.
- REQ-450 [state] While the input is empty, the system shall show the button at 70% opacity, still gold, never dull brown.
- REQ-451 [event] When the guest releases, the system shall lift their named lantern off the card, fire the salvo, then show the share card with the shutter moment (as built).
## Closing + footer
- REQ-452 [always] The system shall render "Two people. One very long celebration." in Pinyon Script with the gold-foil gradient (background-clip: text) at clamp(36px, …, 64px).
- REQ-453 [always] The system shall show "Made with Emergent. Build yours in minutes" in gold, linking to https://app.emergent.sh/?utm_source=viral_build&utm_medium=organic_viral_build.

# Rename + Mobile performance (user request; do not change the design)
## Part 1: Rename Kabir & Ira → Vihaan & Tara (fictional)
- REQ-454 [always] The system shall replace "Kabir" with "Vihaan", "Ira" with "Tara" and "Kabir & Ira" with "Vihaan & Tara" everywhere: visible text, monogram, meta tags, code strings, alt text, .ics files, share card, WhatsApp text, guest lantern fallbacks and CONFIG.
- REQ-455 [always] The system shall change the monogram from "K & I" to "V & T".
- REQ-456 [always] The system shall change the hashtag #KabirWedsIra to #VihaanWedsTara.
- REQ-457 [always] The system shall set the page title and OG/Twitter title to "Vihaan & Tara · 12-14 Feb 2027 · Udaipur", and regenerate the 1200x630 OG image with the new names (supersedes REQ-305 / REQ-403 for the names only).
- REQ-458 [always] The system shall keep both bios' text with the names swapped ("Vihaan collects postcards…", "Tara keeps a notebook…", including "He met Tara over rooftop chai" and "yes to Vihaan").
- REQ-459 [always] The system shall change the wish card title to "Send a wish to Vihaan & Tara".
- REQ-460 [always] The system shall leave zero occurrences of "Kabir", "KABIR", "K & I", or "Ira" as the name, across the codebase and served assets, without touching words that only contain "ira" (e.g. "Aravali").
- (Pending user decision) Mehendi hidden-name game V-I-H-A-A-N: does not exist on the current site (it belonged to the removed event worlds).
## Part 2: Mobile performance
Targets (mid-range phone, 4G): LCP < 2.5s; smooth 60fps scrolling; ≤2 animation loops running at any moment.
### A. Only what's on screen animates
- REQ-461 [always] The system shall drive every canvas and particle system from ONE shared requestAnimationFrame scheduler (the fireworks engine's own internal loop counts as one loop).
- REQ-462 [state] While a section is outside its IntersectionObserver window (rootMargin 20%), the system shall stop its systems and clear their canvases (stopped, not just hidden).
- REQ-463 [state] While on a phone, the system shall keep at most 2 live canvases and at most 2 running animation loops.
- REQ-464 [state] While on a phone, the system shall draw the opening sky with 1 lantern canvas (far + near on the same canvas, no CSS blur) + 1 fireworks canvas.
- REQ-465 [state] While on a phone, the system shall replace the extra splash and decor canvases (.ch-splash etc.) with static images or CSS transforms.
- REQ-466 [always] The system shall expose window.__invite.loops() returning the number of active animation loops and live canvases.
### B. Phone lite mode
- REQ-467 [state] While width < 700px, navigator.deviceMemory ≤ 4, hardwareConcurrency ≤ 4 or Save-Data is on, the system shall run "lite mode".
- REQ-468 [always] The system shall replace fireworks.js site-wide with the user's v3 byte-for-byte (sha256 e9b9770abaf95fbce2ff618eb3598d73e41716c4e3986df11ddcf6eb5bd05821; stable copy at /app/memory/product/assets/fw-v3/).
- REQ-469 [state] While in lite mode, the system shall mount fireworks with { maxParticles: 500, trailScale: 0.4, maxDpr: 1, interval: [2400, 4000], openingSalvo: 2 } (plus the existing tapTarget / onTap).
- REQ-470 [state] While in lite mode, the system shall run 16 far + 4 near lanterns on a canvas at devicePixelRatio 1.
- REQ-471 [state] While in lite mode, the system shall turn chapter ambient life OFF (parakeets, butterflies, fireflies, mirror glints, pigeons, disco dots, sun rays), keeping the static painted backdrops and each chapter's ONE hero motion (urn rising, henna drawing, dhol + confetti ≤40 pieces, car driving up, lanterns from the lake ≤12).
- REQ-472 [always] The system shall remove the SVG feTurbulence grain (.strip-grain) everywhere.
- REQ-473 [state] While on desktop, the system shall use a tiny tiling noise PNG (<10KB) at low opacity instead of the SVG grain.
- REQ-474 [state] While on a phone, the system shall show no grain.
- REQ-475 [state] While on a phone, the system shall use no CSS filter blur, backdrop-filter or animated box-shadow (static glows only).
### C. Images
- REQ-476 [always] The system shall request each of strip-01 and strip-02 exactly once (preload and img with identical URLs).
- REQ-477 [state] While on a phone, the system shall serve strip tiles at 828px wide, chapter heroes at most 900px tall and backdrops at 1080px wide, all WebP at quality ≈70, via srcset/sizes, so phones never download the desktop files.
- REQ-478 [always] The system shall load only the sky plate and strip-01 eagerly (fetchpriority="high"), with everything else loading="lazy" + decoding="async" and each chapter's art loading one screen before it arrives.
### D. First screen paints instantly
- REQ-479 [always] The system shall render the first screen (sky image + names + date + scroll cue) from plain HTML + inlined critical CSS before the JS bundle runs.
- REQ-480 [always] The system shall preload the phone sky image and only the two first-screen fonts (Cormorant italic, Pinyon Script; font-display: swap), loading the other fonts later.
- REQ-481 [always] The system shall load GSAP and all chapter and finale code only after the first screen is shown (dynamic import / defer).
- REQ-482 [event] When the guest turns sound on, the system shall load the audio files (never before).
### E. Measurement
- REQ-483 [always] The system shall be measured on a minified production build (in-pod) with Lighthouse mobile: Performance score, LCP, total KB on first load, plus a scripted phone-viewport recording or screenshot series top to bottom and a log of active loops while scrolling. A re-run on the user's deployed URL follows once they deploy.
Q-40 Tag: Performance.LCPMobile — Scale: Lighthouse mobile LCP (s) on the production build — Meter: Lighthouse mobile preset, median of 3 — Must: <2.5s — Plan: <1.8s
Q-41 Tag: Performance.LoopsPhone — Scale: max concurrent animation loops / live canvases on phone while scrolling top to bottom — Meter: window.__invite.loops() logged every 250ms — Must: ≤2 — Plan: ≤2
Q-42 Tag: Performance.LighthouseScore — Scale: Lighthouse mobile Performance score — Meter: production build, median of 3 — Must: ≥80 (interpreted) — Plan: ≥90

## Rename + perf — user decisions (round 2)
- Mehendi hidden-name game: SKIPPED (not rebuilt).
- REQ-484 [always] The system shall measure twice (production build in the pod now, then the user's deployed URL), each time reporting: Lighthouse mobile (simulated slow 4G + 4x CPU) Performance score, LCP, TBT, CLS, total KB transferred on first load, JS KB gzipped; active loops/canvases at the top, the palace, each chapter and the finale; any image downloaded twice.
- REQ-485 [always] The system shall meet: Performance ≥80, LCP <2.5s, TBT <300ms, CLS <0.1, first load <1.5MB, with ≤2 loops/canvases on phone everywhere.
- REQ-486 [unwanted] If a target is missed, then the system shall fix its biggest cause and re-measure before reporting.
- REQ-487 [always] The system shall replace fireworks.js with the user's v4 ("realistic", which adds its own smoke canvas directly behind the fireworks canvas) byte-for-byte, once supplied (v3 until then), with nothing placed between the smoke canvas and the fireworks canvas.
- REQ-488 [state] While on desktop, the system shall mount the opening as RoyalFireworks.mount(fwCanvas, { tapTarget: heroSection, onTap: firstTapShutterOnce }).
- REQ-489 [state] While in phone lite mode, the system shall mount the opening as RoyalFireworks.mount(fwCanvas, { maxParticles: 450, trailScale: 0.6, maxDpr: 1, smoke: false, glow: false, interval: [1800, 3200], openingSalvo: 2, tapTarget: heroSection, onTap: firstTapShutterOnce }) (supersedes REQ-469's option values).
- REQ-490 [always] The system shall mount the finale fireworks with the same options per mode, plus interval [1800, 3200] on desktop too, tapTarget = the finale section with taps on the wish card ignored (interpreted), and call fw.salvo(5) on release.
- REQ-491 [state] While a fireworks instance's section is off screen, the system shall pause it (fw.pause()), resuming with fw.play().
- REQ-492 [always] The system shall count the v4 smoke canvas toward the live-canvas budget (on phone smoke is off, so it stays at ≤2).
Q-43 Tag: Performance.TBT — Lighthouse mobile TBT — Must <300ms
Q-44 Tag: Performance.CLS — Lighthouse mobile CLS — Must <0.1
Q-45 Tag: Performance.FirstLoadKB — total transferred on first load (Lighthouse) — Must <1.5MB
- REQ-493 [always] The system shall ship fireworks.js v4 byte-for-byte: sha256 f705a2eb53bc400b44795432c08038f83d1999e0a68dfeb62f02c33dc84404cc, 12980 bytes, stable copy at /app/memory/product/assets/fw-v4/fireworks.js (supersedes v3, REQ-468).

# Fireworks v5 + scroll smear (user request, round 3; supersedes v4 values)
- REQ-494 [always] The system shall ship fireworks.js v5 byte-for-byte: sha256 06757828bb24891bf269e1e40882759a0aae7ec2934808cadc043896b8245fec, 15218 bytes, stable copy at /app/memory/product/assets/fw-v5/fireworks.js (supersedes REQ-493).
- REQ-495 [always] The system shall contain no firework code other than RoyalFireworks v5, so that nothing on the site draws ring or oval bursts.
- REQ-496 [state] While in phone lite mode, the system shall mount the opening as RoyalFireworks.mount(fwCanvas, { maxParticles: 600, trailScale: 0.7, maxDpr: 1, smoke: false, glow: false, interval: [1300, 2600], openingSalvo: 2, tapTarget: heroSection, onTap: firstTapShutterOnce }) (supersedes REQ-489).
- REQ-497 [always] The system shall mount the finale fireworks with the same per-device options plus interval [1600, 3000] on both devices, and call fw.salvo(5) on wish release (supersedes REQ-490's interval; the finale tap never fires the opening shutter, interpreted).
- REQ-498 [always] The system shall have no canvas that is not fully cleared or faded every frame.
- REQ-499 [always] The system shall size every canvas to its own container with ResizeObserver (never to page height or 100vh).
- REQ-500 [state] While the guest scrolls slowly from the top to Haldi, the system shall show no horizontal band, no vertically stretched lanterns and no seam in the first screen's lower third.

# Now Playing music player (user request; replaces the sound toggle)
Track: "Kabira (Encore)" (Pritam · Arijit Singh · Harshdeep Kaur; lyrics Amitabh Bhattacharya; Yeh Jawaani Hai Deewani, 2013). User holds the licence. Files (stable copies): /app/memory/product/assets/audio/ → served at /audio/kabira-encore.m4a (AAC, ~2.0MB), /audio/kabira-encore.mp3 (128kbps, ~2.0MB), /audio/vinyl-artwork-512.png (512x512). Spotify: https://open.spotify.com/track/3jJ5HgLRNydtLRghjWVaCG
## Audio
- REQ-501 [always] The system shall play the song from ONE <audio preload="none" loop> element for the whole page, with <source>s m4a first then mp3, at audio.volume = 0.85 with no extra boost.
- REQ-502 [always] The system shall serve /audio/kabira-encore.m4a as audio/mp4, /audio/kabira-encore.mp3 as audio/mpeg and /audio/vinyl-artwork-512.png as image/png (never HTML).
- REQ-503 [always] The system shall display no lyrics anywhere.
- REQ-504 [always] The system shall never autoplay; the song starts only when the guest presses play.
- REQ-505 [event] When the guest presses play, the system shall fade the song in over 1.5s.
- REQ-506 [event] When the guest presses pause, the system shall fade the song out over 0.6s.
- REQ-507 [always] The system shall download the audio file only after the first press of play.
- REQ-508 [always] The system shall remove the old synthesised shehnai/dhol ambient bed and the old sound toggle (button and code).
- REQ-509 [state] While the song is playing, the system shall play the effect sounds (fireworks thumps, shutter click, dhol tap) at 40% volume.
- REQ-510 [state] While the song is paused, the system shall keep the song and all effect sounds silent (default state).
- REQ-511 [always] The system shall remember play/pause in localStorage (try/catch), so a guest who paused stays silent; a guest who was playing still taps play once (never autoplay).
- REQ-512 [always] The system shall keep the play state through scrolling and minimising.
- REQ-513 [always] The system shall set Media Session metadata: title "Kabira (Encore)", artist "Pritam · Arijit Singh · Harshdeep Kaur", album "Yeh Jawaani Hai Deewani", artwork /audio/vinyl-artwork-512.png (512x512), with play and pause action handlers.
- REQ-514 [unwanted] If the audio fails to load, then the system shall hide the player quietly with no error shown.
## Look (full pill)
- REQ-515 [always] The system shall render the pill in deep plum #2A1433, fully rounded, 1px antique-gold border, solid offset shadow #C2406F 6px right 6px down with no blur, about 120px tall on desktop / 96px on phone, max-width 460px.
- REQ-516 [always] The system shall show on the left a black vinyl record with fine grooves and a soft sheen, a marigold #F2A93B centre label with a rani pink ring and a tiny "V & T".
- REQ-517 [state] While playing, the system shall spin the vinyl one turn per 2s (CSS rotate), easing to a stop on pause.
- REQ-518 [always] The system shall show "NOW PLAYING" in Tenor Sans, ivory, 13px, letter-spacing .24em, with 4 gold #E8B95A equalizer bars beside it (bouncing while playing, low and still while paused).
- REQ-519 [always] The system shall show the title "Kabira (Encore)" in Cormorant Garamond bold italic, ivory, 26px desktop / 21px phone, the subtitle "Yeh Jawaani Hai Deewani · 2013" in Tenor Sans gold 14px, and an "Open in Spotify" text link (ivory 70%, new tab) to the Spotify URL.
- REQ-520 [always] The system shall show a 56px rani pink #C2406F round play/pause button on the right with a deep plum icon, whose pressed state sinks 2px into the shadow.
- REQ-521 [always] The system shall show a 32px ivory round close button with a plum X at the pill's top-right; close = minimise, never stop the music.
## Position
- REQ-522 [state] While on the first screen (viewport height ≥700px), the system shall float the full pill bottom-centre, 24px above the "SCROLL TO ENTER" cue, with 16px side margins on phone, never covering the cue or the names.
- REQ-523 [event] When the guest first scrolls or taps the X, the system shall slide the pill down and shrink it into a 56px round spinning-vinyl button at bottom-right (16px from the edges, above env(safe-area-inset-bottom)).
- REQ-524 [state] While the viewport height is under 700px, the system shall start minimised as the vinyl button with a gentle one-time pulse.
- REQ-525 [event] When the guest taps the mini vinyl, the system shall open the full pill anchored bottom-right.
- REQ-526 [event] When the guest taps outside the open pill or its X, the system shall minimise it again.
- REQ-527 [state] While playing, the system shall spin the mini vinyl; while paused it shall stay still.
- REQ-528 [event] When the guest releases their finale lantern while the song is paused, the system shall show a small "Play the song?" chip next to the mini vinyl for 4s (never autoplaying).
## Performance + accessibility
- REQ-529 [always] The system shall build the player in plain HTML/CSS (no canvas, no animation loop); spin and equalizer are CSS animations with animation-play-state paused while the music is paused.
- REQ-530 [always] The system shall label the controls "Play Kabira", "Pause Kabira", "Minimise player" and "Open player", with visible focus rings and Space/Enter operation.
- REQ-531 [state] While prefers-reduced-motion is on, the system shall show no vinyl spin and no equalizer bounce.
- REQ-532 [always] The system shall exempt the track name "Kabira" and the files kabira-encore.* from the zero-"Kabir" rename check (REQ-460) (interpreted).
Q-46 Tag: Audio.iOS — Scale: plays / pauses correctly with the iPhone silent switch on and off, and lock-screen controls work after lock/unlock — Meter: human (real iPhone Safari) — Must: works in all 4 cases — Plan: same
Q-47 Tag: Performance.PlayerCost — Scale: extra rAF loops / canvases added by the player; audio bytes before first press — Meter: window.__invite.loops() + HAR — Must: 0 loops, 0 audio bytes — Plan: same

# Teal stripe fix (user, round 3)
- REQ-533 [always] The system shall set html and body background to #0B1230, with the invitation and every other section painting its own explicit background (nothing relies on the body colour).
- REQ-534 [always] The system shall oversize the sticky sky stack to top: -16px; height: calc(100svh + 32px).
- REQ-535 [state] While on a touch device, the system shall use native scroll (Lenis smoothing off).
- REQ-536 [state] While on desktop, the system shall keep Lenis only if 20+ mid-scroll frames show no stripe; otherwise remove Lenis entirely.

# Finale v3 — port the user's reference (supersedes the Finale v2 look, REQ-435..REQ-453, and REQ-497's finale fireworks options)
Reference (stable copy): /app/memory/product/assets/finale-ref/index.html (+ fireworks.js = v5, same sha 06757828…).
- REQ-537 [always] The system shall replace everything from "Send a wish" down to the footer with an exact port of the reference: arch card, garland, glints, gold-foil names, gold-sheen button, sky, twinkles, horizon glow, lantern swarm, fireworks settings, closing line and footer spacing.
- REQ-538 [always] The system shall shape the card as a true semicircle of the card's own width (border-radius w/2 w/2 22px 22px, width min(560px, 92vw)), with content padded below the curve (padding-top ≈ 0.30w) so no text ever crosses the curve at any width from 320px to 1920px.
- REQ-539 [always] The system shall show the reference copy: kicker "Send a wish to", gold-foil Pinyon "Vihaan & Tara", "Write a few words and set your lantern free over the lake.", label "Your wish", placeholder "Write a wish for the couple", counter "0/80", button "Release your lantern", note "Your wish stays on your phone."
- REQ-540 [always] The system shall paint the finale sky as linear-gradient(180deg, #141C4A 0%, #2A1E55 22%, #4A2156 45%, #8A2F5E 70%, #D46A47 88%, #F0A04B 100%) with the warm horizon glow, ~70 random round twinkles, and padding 12vh 16px 4vh (8vh top on phone).
- REQ-541 [always] The system shall remove the old finale dot grid and dark navy background completely.
- REQ-542 [always] The system shall run the finale lantern swarm at 34 on desktop and at most 18 on phone, using the opening's lantern sprite, driven by the shared scheduler (no extra rAF loop).
- REQ-543 [always] The system shall mount the finale fireworks exactly as the reference: phone { maxParticles: 600, trailScale: 0.7, maxDpr: 1, smoke: false, glow: false, interval: [1600, 3000], openingSalvo: 1, minY: 0.06, maxY: 0.3, titleBottom: 0, interactive: false }; desktop { interval: [1600, 3000], openingSalvo: 2, minY: 0.06, maxY: 0.3, titleBottom: 0, interactive: false }; paused off screen; fw.salvo(5) on release.
- REQ-544 [always] The system shall keep the real wish logic: guest name from ?guest= on the released lantern ("With love" with no guest), 80-char cap, plain-text only, localStorage persistence (try/catch), the share card after release, and the "Play the song?" chip.
- REQ-545 [unwanted] If the guest presses Release with an empty wish, then the system shall shake the card and focus the input, with the button in its reference "idle" look (interpreted: replaces the old disabled state).
- REQ-546 [always] The system shall keep the closing line "Two people. One very long celebration." (gold Pinyon, clamp(34px, 6vw, 62px), 6vh below the card) and the footer link "Made with Emergent. Build yours in minutes" to https://app.emergent.sh/?utm_source=viral_build&utm_medium=organic_viral_build, 3vh below it.
- REQ-547 [state] While prefers-reduced-motion is on, the system shall stop the foil, sheen, glint and twinkle animations.

# Baraat & Wedding chapter — complete and realistic
- REQ-548 [always] The system shall size the car so the whole car including tyres and the bottom garland is always visible: max-height 58vh desktop / 46vh phone, centred, with ≥4vh of space under the wheels when it settles.
- REQ-549 [always] The system shall draw a soft contact shadow under the tyres.
- REQ-550 [always] The system shall replace the flat dhol silhouette with a fal.ai painted realistic wedding dhol (polished wooden barrel, crimson-and-gold brocade, tight cream skins, criss-cross ropes, gold tassels, small marigold garland; three-quarter view, warm light from the left), transparent WebP, same painted style as the car.
- REQ-551 [always] The system shall replace the flat trumpet silhouette with a fal.ai painted realistic brass band trumpet (polished brass, real reflections and valves, tiny marigold tassel; angled upward as if played), transparent WebP.
- REQ-552 [always] The system shall place the dhol bottom-right and the trumpet bottom-left, partly cut off by the screen edges, slightly blurred for depth, with gentle parallax.
- REQ-553 [state] While on a phone, the system shall show the dhol and trumpet smaller and fully outside the car's area, with the blur baked into the image (no CSS blur on phone) (interpreted).
- REQ-554 [always] The system shall replace the flat white birds with realistic small painted white pigeons animated from a 3-frame wing sprite on desktop.
- REQ-555 [state] While on a phone, the system shall show no pigeons.
- REQ-556 [always] The system shall keep the palace silhouettes, floral canopy and petals unchanged.

# Phone stability fix (user, round 4) — highest priority
- REQ-557 [always] The system shall render every section wrapper (opening, palace strip, invitation, cards, each chapter, finale) at its final height from the first paint, lazy-loading only the images/effects inside.
- REQ-558 [always] The system shall give every <img> width/height or aspect-ratio.
- REQ-559 [always] The system shall keep document.documentElement.scrollHeight identical from load to after a full top-to-bottom scroll.
- REQ-560 [always] The system shall position the sky layers with CSS from the first paint (no JS inserting them into the flow later).
- REQ-561 [always] The system shall set ScrollTrigger.config({ ignoreMobileResize: true }), use 100svh-based heights, and call ScrollTrigger.refresh() once after the above-the-fold images decode (never repeatedly while scrolling).
- REQ-562 [state] While on a touch device, the system shall use native scroll only (Lenis off) (same as REQ-535).
- REQ-563 [always] The system shall initialise each chapter's animations when it is one screen away, splitting heavy setup across frames, so that no main-thread task exceeds 50ms while scrolling.
- REQ-564 [state] While on a phone, the system shall show the player as a compact single row ≤64px tall pinned to the bottom above the safe area (never over the middle of the sky), auto-minimising to the vinyl on first scroll (supersedes REQ-515's phone height and REQ-522's phone position).
- REQ-565 [always] The system shall never leave the preview on a failed compile; the build compiles with zero errors and zero console warnings.
Q-48 Tag: Stability.ScrollCLS — Scale: cumulative layout shift over load + full slow scroll top→footer→top at 390x844, 4x CPU — Meter: PerformanceObserver layout-shift (scripted scroll) + Lighthouse mobile — Must: <0.1 — Plan: <0.02

# Car asset + chapter bottom strip (user, round 5)
- REQ-566 [always] The system shall use a fal.ai-outpainted car (same car, style, colours, garlands, angle) with both tyres complete down to the ground and ~8% transparent padding on all sides (current /chapters/car.webp alpha touches all four edges).
- REQ-567 [always] The system shall paint a soft dark blurred contact shadow under the tyres, slightly wider than the car, on a transparent background (WebP alpha + 828px phone version).
- REQ-568 [always] The system shall verify the new car's bottom 5% rows and left/right 5% columns are fully transparent except the shadow, shown on a checkerboard.
- REQ-569 [always] The system shall size every pinned/full-screen section with 100lvh (100vh fallback), never 100svh, keeping text inside a 100svh-safe inner box (supersedes the svh heights of REQ-561 for section boxes).
- REQ-570 [always] The system shall extend each chapter's background colour and backdrop art 15vh past the section's bottom edge (bottom: -15vh).
- REQ-571 [always] The system shall show no body/wrapper colour anywhere between or below chapters; html/body stay #0B1230 and each chapter's colour starts exactly where the previous one ends.
- REQ-572 [always] The system shall anchor the trumpet and dhol to the 100lvh section bottom, partly off-screen at the corners, never cut by a strip.

# No lanterns over the palace (user, round 5)
- REQ-573 [always] The system shall remove every lantern layer that floats over the palace strip (crown, facade, stairs, fountain/forecourt, carpet) on all devices, deleting its canvas/DOM and loop.
- REQ-574 [always] The system shall keep lanterns only in the opening sky (behind the rising palace) and the finale.
- REQ-575 [always] The system shall keep the "Priya" guest lantern crossing the dome as a single element animated with CSS transform only.
- REQ-576 [state] While on a phone, the system shall show the fairy lights static.
- REQ-577 [state] While the palace section is on screen on a phone, the system shall run at most 1 animation loop.

# Baraat car v4 (user, round 6) — supersedes REQ-566..568 asset
- REQ-578 [always] The system shall revert to the OLD car.webp (complete windscreen frame: two side posts + full top bar with the garland).
- REQ-579 [always] The system shall seat the car centred on a crimson-and-gold aisle runner in perspective (narrow at the horizon, widening to the screen bottom) with a thin antique-gold border and scattered rose and marigold petals.
- REQ-580 [always] The system shall place a painted foreground petal-heap layer (transparent WebP, car's style) in front of the car so the bottom ~6% of each tyre sits in petals and no cut line is visible.
- REQ-581 [always] The system shall add a dark tight contact shadow under each tyre plus a soft wide shadow under the body.
- REQ-582 [always] The system shall keep max-height 58vh desktop / 46vh phone, fully visible when settled, with the aisle visible below, and the rise-from-below animation settling it on the aisle.
- REQ-583 [optional] Where a new fal.ai car passes every check (bottom 15% and left/right 10% transparent; curved tyre bottoms with no straight run >20px; windscreen top bar connecting both posts with the garland hanging from it; no extra wheels, melted chrome, text or people), the system shall swap it in, keeping the aisle, petals and shadows; otherwise, after 2 failed attempts, keep the old car.

# Share-card buttons (user, round 7)
- REQ-584 [always] The system shall label the share-card buttons "Download", "WhatsApp", "Share", each on one line (white-space: nowrap).
- REQ-585 [always] The system shall give all three buttons 52px height, padding 0 20px, a 20px icon + 10px gap + label, centred content, and the same font size and letter-spacing.
- REQ-586 [always] The system shall lay the buttons out as an equal-width grid with a 12px gap (3 columns, or 2 when Share is hidden) (interpreted).
- REQ-587 [state] While the viewport is under 420px wide, the system shall stack the buttons full-width in one column, Download first.
- REQ-588 [always] The system shall show WhatsApp as a white button with the official WhatsApp glyph (inline SVG, #25D366) and a deep plum label, keeping the wa.me link with ?guest=.
- REQ-589 [always] The system shall keep Download as the gold primary button with its shine sweep behind the icon and text (lower z-index, opacity ≈0.35).
- REQ-590 [always] The system shall show Share as a white button with a share icon.
- REQ-591 [unwanted] If the Web Share API (with file sharing) is unavailable, then the system shall hide the Share button.
- REQ-592 [always] The system shall give every button a visible focus ring, a pressed state that sinks 2px, and a ≥44px tap target.

# Phone "smooth like butter" (user, round 8) — applies to phones (<700px) and low-end devices (deviceMemory ≤4, hardwareConcurrency ≤4, Save-Data); desktop unchanged
- REQ-593 [always] The system shall delete the guest lantern over the dome on all devices (supersedes REQ-575).
- REQ-594 [state] While in phone/low-end mode, the system shall mount zero canvases and zero requestAnimationFrame loops (no fireworks, lantern swarms, petals, confetti, fountain particles, glints, birds, parallax) and hide "Tap the sky".
- REQ-595 [state] While in phone/low-end mode, the system shall show a still painted opening sky plate (fireworks + ~20 lanterns painted in, WebP <150KB) and a still finale sky plate (lanterns + 2–3 bursts, WebP <150KB).
- REQ-596 [state] While in phone/low-end mode, the system shall allow only a one-time 500ms ease-out opacity+transform fade/slide per chapter hero on entry and the vinyl spin (paused when music is paused); wish release shows the confirmation + share card with no animation.
- REQ-597 [state] While in phone/low-end mode, the system shall use native scroll with no smooth-scroll library, scroll-jacking, scroll-snap, GSAP pinning or scrubbing; chapters are stacked sections revealed by one shared IntersectionObserver (unobserve after).
- REQ-598 [always] The system shall do no work in scroll/resize listeners (passive + rAF-throttled if unavoidable) and read no layout during scroll.
- REQ-599 [always] The system shall never use background-attachment: fixed, nor position: fixed layers on phone except the music button.
- REQ-600 [state] While in phone/low-end mode, the system shall use no CSS filter, backdrop-filter, mix-blend-mode, large/animated box-shadows, CSS masks on large images or SVG filters.
- REQ-601 [always] The system shall animate only transform/opacity, with will-change only on the element currently animating (removed afterwards).
- REQ-602 [always] The system shall apply content-visibility: auto with contain-intrinsic-size equal to the real height to every section below the first screen.
- REQ-603 [state] While in phone/low-end mode, the system shall not render desktop-only layers (conditional render, not display:none).
- REQ-604 [state] While on a phone, the system shall show the palace strip at 130vw centred (left −15vw) from 1280px-wide WebP q≈70 tiles, with dome, both pavilions and the full finial visible.
- REQ-605 [always] The system shall serve phone-sized images via srcset/sizes with width/height or aspect-ratio and decoding="async"; only first-screen images are eager with fetchpriority="high"; others lazy.
- REQ-606 [state] While on a phone, the system shall keep total image download for a full scroll <2.5MB with no image >300KB, and pre-decode the next section's main image one screen ahead.
- REQ-607 [state] While in phone/low-end mode, the system shall never download fireworks.js, lantern code or GSAP.
- REQ-608 [always] The system shall run no main-thread task >50ms after the first screen, deferring analytics and non-essentials to requestIdleCallback.
- REQ-609 [always] The system shall preload only the 2 first-screen fonts (swap, size-adjusted fallbacks, Latin subset).
- REQ-610 [always] The system shall keep REQ-557..572 (fixed page height, CLS <0.1, 100lvh + bleed, #0B1230).
Q-49 Tag: Performance.PhoneFrames — Scale: % frames >16.7ms; frames >50ms; longest frame — Meter: Chrome trace, 390x844, 4x CPU, steady top→bottom scroll — Must: <5%, 0, ≤50ms — Plan: <2%, 0
Q-50 Tag: Performance.LighthousePhone — Lighthouse mobile prod: LCP <2.5s, TBT <200ms, CLS <0.1, first-load KB reported
Q-51 Tag: Performance.RealAndroid — screen recording on a real Android phone top→bottom→top — Meter: human

# Keepsake card, henna memory, quick links (user, round 9)
- REQ-611 [always] The system shall show on the 1080x1920 share card the guest greeting ("Dear Priya & family" via the ?guest= rules; "Dear Guest" with no guest) as the hero line, plus the guest's own wish in quotes, keeping "Vihaan & Tara · 12-14 Feb 2027 · Udaipur" and "#VihaanWedsTara" (supersedes the "Priya is invited" line).
- REQ-612 [always] The system shall fit an 80-character wish and a 40-character name on the card without overflow (wrap, max 3 lines, auto-shrink), rendering them as plain text.
- REQ-613 [state] While a desktop guest scrolls through Mehendi for the first time, the system shall keep the henna drawing tied to scroll.
- REQ-614 [event] When the desktop henna drawing completes, the system shall remember it in localStorage (try/catch) and show the henna finished on every later visit.
- REQ-615 [unwanted] If localStorage is unavailable, then the system shall fall back to the scroll-tied drawing with no error.
- REQ-616 [always] The system shall show small gold quick links "Haldi · Mehendi · Sangeet · Wedding · Reception" in a row in the footer, each jumping to its chapter.
- REQ-617 [always] The system shall show a small "Jump to" menu on the invitation listing the five chapters, each jumping to its chapter (interpreted: the user picked both options).

# Header + footer polish (user, round 10)
- REQ-618 [always] The system shall remove the dark blurry halo/scrim behind "Vihaan & Tara", using only text-shadow: 0 1px 2px rgba(11,18,48,0.55).
- REQ-619 [always] The system shall place the names centred at ~9svh from the top on phone (12svh desktop), font-size clamp(56px, 15vw, 120px), line-height 1, letter-spacing 0, with the Pinyon gold "&" sized to match and vertically centred.
- REQ-620 [always] The system shall place the date pill 20px below the names, max-width 92vw, 13px, letter-spacing .2em on phone, never touching the screen edges.
- REQ-621 [always] The system shall regenerate the phone and desktop sky plates so the band behind the names and date (top ~30% height, centre 80% width) is calm darker indigo with no fireworks; painted fireworks sit left/right below that band and in the upper corners; lanterns lower down.
- REQ-622 [always] The system shall keep the names on one line with nothing overlapping or touching the edges at 360, 390 and 430px.
- REQ-623 [always] The system shall remove the dark radial scrim behind the closing line and the Emergent link; the closing line keeps the gold-foil gradient plus text-shadow: 0 1px 2px rgba(58,31,79,0.5) only.
- REQ-624 [always] The system shall render the footer link as two lines in one link to https://app.emergent.sh/?utm_source=viral_build&utm_medium=organic_viral_build (new tab): "Made with Emergent" (Tenor Sans 13px, .2em) and "Build yours with a simple prompt" (Cormorant Garamond italic 17px, no letter-spacing), centred, without the divider line (supersedes the earlier single-line copy).

# Round 10 decisions (user)
- REQ-625 [state] While on desktop, the system shall mount the opening fireworks as { tapTarget: heroSection, onTap: firstTapShutterOnce, minY: 0.42, maxY: 0.62, titleBottom: 0.42 } (supersedes REQ-488), lowering minY (e.g. 0.5) if a 60s recording still shows automatic-burst sparks crossing the names or date pill; guest taps may launch anywhere.
- REQ-626 [always] The system shall remove the plum band behind the quick links and render each link as an ivory pill (#F7EBD3 at 92%, 1px #C9A24B border, #3A1F4F Tenor Sans 13px .12em, 40px tall, padding 0 16px, 8px gap), centred, wrapping without touching the edges, with no shadow or blur.
- REQ-627 [always] The system shall fill the closing line with a #3A1F4F → #6B1F3A gradient (background-clip: text, Pinyon Script) with no shadow, at ≥4.5:1 against the sky behind it at every point.
- REQ-628 [always] The system shall render the two-line Emergent link in solid #3A1F4F with a 1px plum underline on line 2 only, at ≥4.5:1.
- REQ-629 [unwanted] If any footer text measures below 4.5:1, then the system shall darken that text towards #2A1433 (never adding shadows or bands).

# One typeface (user, round 11) — Cormorant Garamond everywhere; header unchanged as the reference
- REQ-630 [always] The system shall use only Cormorant Garamond, plus a Pinyon Script subset containing only the "&" glyph, removing Italiana, Tenor Sans and every other font.
- REQ-631 [always] The system shall set display text (couple names everywhere, chapter titles, finale names, closing line, V & T monogram) in Cormorant Garamond 300 italic with the header's proportions.
- REQ-632 [always] The system shall use the gold Pinyon "&" only in the header names and the finale names, and Cormorant's own italic "&" everywhere else.
- REQ-633 [always] The system shall set labels (INVITE, THE CELEBRATIONS, DRESS CODE, YOUR WISH, NOW PLAYING, countdown labels, date pill, button text) in Cormorant 500 uppercase, letter-spacing .18em, ≥14px on phones (≥15px for quick-read items).
- REQ-634 [always] The system shall set event details in Cormorant 500, 17–18px, letter-spacing .04em.
- REQ-635 [always] The system shall set body text in Cormorant 400/500, ≥17px on phones, line-height 1.55, italic only where already italic.
- REQ-636 [always] The system shall set countdown numbers in Cormorant 300 with lining-nums tabular-nums.
- REQ-637 [always] The system shall set the player title in Cormorant 600 italic, with the subtitle and "NOW PLAYING" in the label style.
- REQ-638 [always] The system shall set inputs in Cormorant 18px with italic placeholders.
- REQ-639 [always] The system shall self-host only the weights used (300, 300i, 400, 500, 600i; Latin WOFF2), preloading 300i and 500, with font-display: swap and a size-adjusted serif fallback (no CLS).
- REQ-640 [always] The system shall never use weight 300 below 20px (500 instead).
- REQ-641 [always] The system shall render the keepsake share card in the same font mapping.

# Cloud + fireworks intro (user, round 12) — supplied files installed verbatim
Stable copy: /app/memory/product/assets/intro/intro/ (intro.js sha256 5081d1ea…, intro.css aa21224e…, 4 cloud WebPs, snippet.html).
- REQ-642 [always] The system shall serve /intro/intro.css, /intro/intro.js and the four cloud WebPs byte-for-byte as supplied (image/webp, JavaScript types).
- REQ-643 [always] The system shall place the snippet's <link>s in <head> and the #vt-intro markup + intro.js script as the first thing in <body>, before #boot-sky and #root.
- REQ-644 [event] When vt-intro-done fires (or __vtIntroDone is already true), the system shall start the desktop opening fireworks with fw.play() then fw.salvo(3) after 150ms, and not autoplay before (phone has no site fireworks).
- REQ-645 [state] While html has vt-lock, the system shall keep the page at scrollY 0 with Lenis stopped; on vt-intro-unlock it shall start Lenis and refresh ScrollTrigger.
- REQ-646 [event] When vt-intro-tap fires, the system shall call the Now Playing player's audio.play() synchronously and show the playing state, failing silently to paused if play() rejects (supersedes the "only the play button starts music" rule for this tap).
- REQ-647 [event] When the intro unlocks and the URL has a chapter hash, the system shall land on that chapter (interpreted).
- REQ-648 [always] The system shall add no skip button, loader, overlay, lazy-loading, analytics or third-party script to the intro, and change nothing below it.
- REQ-649 [always] The system shall allow the intro's temporary canvases and rAF on phone only until it removes itself (~2.6s after the tap) (interpreted exception to REQ-594).
- REQ-650 [always] The system shall keep CLS ≤0.01.
- REQ-651 [always] The system shall keep "Dear Guest" on the intro (no personalisation).
- REQ-652 [event] When vt-intro-tap fires, the system shall store "vt-intro-seen" in localStorage (try/catch).
- REQ-653 [state] While "vt-intro-seen" is set and the URL has no ?intro, an inline script directly after #vt-intro and before intro.js shall remove #vt-intro before first paint, set window.__vtIntroDone = true and ensure html has no vt-lock (site fireworks and Lenis start normally).
- REQ-654 [unwanted] If localStorage is unavailable, then the system shall show the intro.
- REQ-655 [state] While the URL has ?intro, the system shall always show the intro.
- REQ-656 [always] The system shall add a "Replay the intro" footer link styled like the quick-link pills, which clears the flag and loads /?intro.
- REQ-657 [state] While prefers-reduced-motion is on, the system shall let the intro skip its rockets as supplied (no override).
