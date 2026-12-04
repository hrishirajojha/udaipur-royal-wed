# Phase 2 Journeys — Pass 1: Colour Chapters + Wish-Lantern Finale (v2)

superseded: [JRN-104, JRN-105, JRN-106, JRN-107, JRN-108, JRN-109, JRN-110, JRN-111, JRN-112, JRN-113, JRN-114, JRN-115, JRN-116, JRN-117, JRN-118, JRN-119, JRN-120, JRN-121, JRN-122, JRN-123, JRN-124, JRN-125, JRN-126, JRN-127, JRN-128, JRN-129, JRN-130, JRN-131, JRN-132, JRN-133, JRN-134, JRN-135, JRN-136]
(The event-worlds plan was replaced before sign-off.) All Stage A journeys in ../phase1/journeys.md stay valid.

## Clean-up & cards
- **JRN-137** · steps: load /?guest=Priya and go through the gate, strip, invitation, countdown, buttons and cards at both sizes · expected: identical to the approved Stage A; no event-world code remains (no #haldi routing, no zoom, no world pages); OG meta and og-image unchanged.
- **JRN-138** · steps: tap each celebration card in turn · expected: the page smooth-scrolls to that event's chapter, with no zoom and no hash change.
- **JRN-139** · steps: Tab to a card and press Enter · expected: a focus ring shows only for keyboard focus, and Enter scrolls to the chapter.

## Chapters
- **JRN-140** · steps: scroll past the cards into Haldi at 390x844 and 1470x800 · expected: a full-screen turmeric (#E8B400) chapter; "Haldi" large in Italiana; "Fri 12 Feb · 11:00 AM–1:00 PM · Sun Courtyard" in Tenor Sans; "Yellow and white."; a painted brass urn overflowing with marigolds and turmeric paste rises from below the boundary over the previous colour and settles centre-screen; turmeric splash shapes bloom behind it; text contrast ≥4.5:1.
- **JRN-141** · steps: scroll into Mehendi · expected: henna-green background; "Fri 12 Feb · 4:00–7:00 PM · Garden Pavilion"; "Greens and pinks."; an elegant line-art open palm on which the henna draws line by line with scroll (fingertips → paisleys → florals → wrist vines); at the end the colour deepens to maroon-brown; it reverses on scroll up.
- **JRN-142** · steps: scroll into Sangeet, then tap the dhol with the sound toggle OFF · expected: Midnight background with a Rani Pink glow; "Sat 13 Feb · 7:30–11:30 PM · Mirror Hall"; "Sequins and dancing shoes."; a painted dhol with a mirror-mosaic disco ball above; 3 spotlights sweep and cross; confetti falls; the tap plays a dhol beat; dhol tap target ≥44px.
- **JRN-143** · steps: scroll into Baraat & Wedding · expected: crimson background; "Sun 14 Feb · 5:30–8:30 PM · Lake Lawn"; "Jewel tones."; an ivory-and-gold vintage open-top car (front view, marigold strings) drives up through the boundary as you scroll, growing slightly, with petals bursting behind it.
- **JRN-144** · steps: scroll into Reception · expected: deep-indigo background; "Sun 14 Feb · 9:00 PM–1:00 AM · Lake Terrace"; "Black tie, Indian or Western."; the painted night palace across the lake; lanterns rise from the water as you scroll.
- **JRN-145** · steps: scroll slowly between every pair of chapters · expected: background colours crossfade; each hero overlaps the previous colour as it rises; no flash, gap or jump.
- **JRN-146** · steps: measure the scroll per chapter at both sizes · expected: each chapter takes ≤1.6 screens (about 1.5).
- **JRN-147** · steps: scroll the chapters fast with wheel and touch, then reverse · expected: native-feeling scroll, no hijack; every animation stays in sync with scroll in both directions.
- **JRN-148** · steps: emulate prefers-reduced-motion · expected: chapters show with heroes settled, no spotlights, confetti, splashes, petals or rising lanterns; henna shown complete; all text readable.
- **JRN-149** · steps: inspect the chapter art at 100% on /strip-review/ and on the page · expected: lavish painted style matching the palace strip; clean transparent edges (no halo or box); WebP with alpha, ≤1400px tall; no people, faces (hand only), text, deities, religious symbols, crescents, stars or diyas.

## Finale
- **JRN-150** · steps: reach the finale with ?guest=Priya · expected: a night sky and a card "Send a wish to Kabir & Ira" with an input (counter, max 80), a "Release your lantern" button (disabled while empty) and "Your wish stays on your phone."
- **JRN-151** · steps: type a wish longer than 80 characters · expected: input stops at 80; the counter shows 80/80.
- **JRN-152** · steps: type a wish and tap Release · expected: a lantern carrying "Priya" lifts off, then 60 unlabelled lanterns rise and fill the sky with a few round gold fireworks; then the gold-framed share card appears as the section's hero.
- **JRN-153** · steps: inspect the share card and tap Download · expected: a 1080x1920 image: gold frame, night palace art, "Priya is invited", "Kabir & Ira · 12-14 Feb 2027 · Udaipur", "#KabirWedsIra" in the site fonts; no overflow with a 40-character name; "You are invited" without a guest.
- **JRN-154** · steps: tap "Share on WhatsApp" · expected: WhatsApp opens with the current URL, including ?guest=Priya.
- **JRN-155** · steps: tap "Share" on a browser that can share files, then on one that can't · expected: the share sheet opens with the card image file; where file sharing is unsupported, "Share" is hidden and Download plus WhatsApp remain.
- **JRN-156** · steps: release a wish, reload and scroll back to the finale · expected: the guest's lantern with "Priya" is already in the sky and the share card shows; nothing was sent over the network (no requests carrying the wish).
- **JRN-157** · steps: repeat with localStorage blocked · expected: the release works for this visit with no error.
- **JRN-158** · steps: enter `<img src=x onerror=alert(1)>` as the wish and release · expected: no script runs; the text shows literally wherever it is shown.
- **JRN-159** · steps: on a phone with the keyboard open (or a shrunken visualViewport), focus the wish input · expected: the input and Release button stay visible and tappable.
- **JRN-160** · steps: scroll to the end · expected: "Two people. One very long celebration." in Pinyon Script, then the footer "Made with Emergent. Build yours in minutes" linking to https://app.emergent.sh/?utm_source=viral_build&utm_medium=organic_viral_build.

## Performance & rules
- **JRN-161** · steps: cold-load the production build and scroll the whole page once while recording a HAR · expected: ≤8 MB transferred; each chapter's art requested about one screen before it arrives.
- **JRN-162** · steps: on 390x844 with CPU 4x, scroll the chapters and the finale release · expected: ≤120 particles; median ≥45 fps.
- **JRN-163** · steps: check all new controls on a phone · expected: every tap target ≥44px and clear of the browser bars.
- **JRN-164** · steps: scroll the pinned chapters on a real iPhone in Safari · expected: no jump when the address bar shows or hides (human check).

## Pass 1b — Layered chapter backgrounds
- **JRN-165** · steps: scroll through each chapter at 390x844 and 1470x800 · expected: heroes, titles, text and colours are unchanged; each has a layered paper-cut background (2–3 layers with soft shadows, painted texture) in its colour family, a soft glow behind the hero and an edge vignette; text ≥4.5:1; the hero still pops.
- **JRN-166** · steps: scroll slowly, then move the mouse (desktop) or tilt (phone) · expected: back, middle and front layers move at different rates (≈0.3x / 0.6x / 1.2x) and shift 6 / 12 / 20px with tilt; nothing moving crosses the text.
- **JRN-167** · steps: Haldi · expected: ochre/mustard cut-paper arches and jharokhas at the sides; sun glow top-right; faint marigold block-print; a swaying marigold toran with tiny swinging brass bells; parakeets fly across once on entry; sun rays and drifting petals.
- **JRN-168** · steps: Mehendi · expected: deeper-green pavilion frame and arches, banana and monstera leaves in the bottom corners; faint paisley and peacock-feather pattern; jasmine and rose strings; 4–5 pink-gold butterflies flutter around the hand and rest; fireflies; bangle stacks glint on scroll.
- **JRN-169** · steps: Sangeet at 1470x800 and 390x844 · expected: a deep-plum shisha mirror wall whose tiny discs glint as the spotlights pass, with pink velvet curtains at the edges; criss-cross fairy lights; drifting disco dots; confetti now with marigold petals; the dhol fits fully on screen (≤58vh) and still plays on tap.
- **JRN-170** · steps: Wedding · expected: wine/maroon cut-paper lawn and palace silhouette; a hanging floral canopy across the top third; faint gold brocade; pigeons lift off as the car arrives; small round distant fireworks with gold sparkle trails; slightly more petals; trumpet and drum silhouettes bob at the edges.
- **JRN-171** · steps: Reception · expected: indigo cut-paper Aravalli hills with a horizon glow; round twinkling dots and slow distant gold fireworks; more lanterns rising in 3 depths; two lantern boats glide across the lake; fireflies on the shore; the palace edges melt softly into the night; the section starts in clean indigo with no pink band.
- **JRN-172** · steps: on 390x844, count moving particles in each chapter · expected: ≤40 per chapter.
- **JRN-173** · steps: emulate prefers-reduced-motion · expected: static layered backgrounds, no ambient motion, all text readable.
- **JRN-174** · steps: cold-load the production build and scroll the whole page with a HAR · expected: ≤8 MB total; each chapter's layers requested about one screen early; everything is WebP.

## Finale v2 journeys
- **JRN-188** · steps: scroll to the finale at 1470x800 and 390x844 · expected: a night-to-dusk sky (indigo > plum > pink glow > amber at the bottom), soft warm-lit clouds, ~60 round twinkling dots at random (no grid), lanterns rising behind and around the card, calm fireworks every ~2–3s, a small glowing palace with its reflection at the bottom.
- **JRN-189** · steps: measure the spacing · expected: no big empty gaps; ≈12vh/8vh padding; card > 6vh > closing line > 3vh > link > 4vh; the whole finale (before release) fits in ≈1.5 screens on desktop.
- **JRN-190** · steps: inspect the wish card · expected: an ivory-champagne card with a thin gold double border and a small garland across the top; plum Italiana title and Cormorant italic helper text; white input with a gold focus ring; a glowing gold "Release your lantern" button (70% opacity, still gold, while empty).
- **JRN-191** · steps: type a wish and release · expected: the named lantern lifts off from the card, a big 5-shell salvo fires, then the shutter moment and the share card; the copy and the localStorage logic are unchanged.
- **JRN-192** · steps: read the end of the page · expected: the closing line in gold-foil Pinyon (36–64px), then the gold "Made with Emergent. Build yours in minutes" link to the exact utm URL.
- **JRN-193** · steps: scroll the finale off screen · expected: its fireworks and lanterns pause; the served fireworks.js sha256 is still 51c82e83….

## Fireworks v5 + scroll smear (round 3)
- **JRN-194** · steps: check the served fireworks file and grep the bundle · expected: /vendor/fireworks.js sha256 06757828bb24891bf269e1e40882759a0aae7ec2934808cadc043896b8245fec; no other firework/burst drawer exists; no ring or oval bursts ever appear (supersedes JRN-193's sha).
- **JRN-195** · steps: at 1470x800 and 390x844 scroll SLOWLY (wheel steps / touch drag) from the top to Haldi; capture at 10/25/40/55%, at rest and mid-motion, plus a 2x crop of the lower third · expected: no horizontal band, no vertically stretched lanterns, no seam; one sky; fireworks sharp.
- **JRN-196** · steps: list every canvas at top and at 10/25/40/55% before and after the React takeover · expected: each canvas's CSS size matches its container and its backing aspect; each is cleared/faded every frame; exactly one far + one near lantern canvas on desktop, one lantern canvas on phone lite.
- superseded: [JRN-193]

## Now Playing player
- **JRN-197** · steps: load the page at 1470x800 and 390x844 (height ≥700) · expected: a plum pill bottom-centre, 24px above "SCROLL TO ENTER", with vinyl ("V & T" label), "NOW PLAYING" + 4 still gold bars, "Kabira (Encore)", "Yeh Jawaani Hai Deewani · 2013", "Open in Spotify", pink play button, ivory X, solid pink offset shadow; it covers neither the cue nor the names; no audio bytes requested; no sound.
- **JRN-198** · steps: press play · expected: the song fades in over ~1.5s at volume 0.85; vinyl spins (1 turn / 2s) and bars bounce; button shows pause with label "Pause Kabira"; the audio is requested now (m4a first).
- **JRN-199** · steps: scroll once · expected: the pill slides down into a 56px spinning vinyl at bottom-right (16px from edges, above the safe area); music keeps playing.
- **JRN-200** · steps: tap the mini vinyl, then tap outside; open again and tap X · expected: the full pill opens anchored bottom-right; outside tap and X both minimise; music never stops.
- **JRN-201** · steps: press pause · expected: the song fades out over ~0.6s; vinyl eases to a stop; bars go low and still; effect sounds silent.
- **JRN-202** · steps: with the song playing, tap the sky, create the share card and tap the dhol; then pause and repeat · expected: thumps, shutter click and dhol play at 40% while playing; all silent while paused; no shehnai/dhol ambient bed anywhere; the old sound toggle is gone.
- **JRN-203** · steps: pause, reload; then play, reload · expected: after both reloads nothing autoplays; the guest must tap play.
- **JRN-204** · steps: load at 390x667 (height <700) · expected: the player starts minimised as the vinyl button with one gentle pulse.
- **JRN-205** · steps: release a finale lantern with the song paused; then again with it playing · expected: paused → a "Play the song?" chip next to the mini vinyl for ~4s, no autoplay; playing → no chip.
- **JRN-206** · steps: block /audio/* and press play · expected: the player hides quietly; no error text.
- **JRN-207** · steps: request the three /audio URLs · expected: content-types audio/mp4, audio/mpeg, image/png.
- **JRN-208** · steps: inspect navigator.mediaSession while playing · expected: title "Kabira (Encore)", artist "Pritam · Arijit Singh · Harshdeep Kaur", album "Yeh Jawaani Hai Deewani", 512x512 artwork; play/pause handlers set.
- **JRN-209** · steps: Tab to the controls; press Space/Enter; emulate reduced motion · expected: visible focus rings; labels "Play Kabira"/"Pause Kabira"/"Minimise player"/"Open player"; keyboard works; no spin, no bar bounce under reduced motion.
- **JRN-210** · steps: count loops/canvases with the player visible and playing · expected: the player adds 0 canvases and 0 rAF loops; no lyrics shown anywhere.
- **JRN-211** · steps: on a real iPhone (Safari) play with the silent switch on and off, lock and unlock · expected: plays as expected in both switch states; lock-screen controls show the artwork and play/pause works (human check).
- **JRN-212** · steps: scroll into Sangeet, then tap the dhol with the song paused, then with it playing · expected: Midnight background with a Rani Pink glow; "Sat 13 Feb · 7:30–11:30 PM · Mirror Hall"; "Sequins and dancing shoes."; dhol + mirror disco ball; spotlights and confetti as before; the dhol tap animates in both cases, but its beat sounds only while the song is playing (at 40%); tap target ≥44px.
- **JRN-213** · steps: load /?guest=Priya at 390x844 and 1470x800 and wait 2s · expected: as JRN-175, but with "Vihaan & Tara" and the Now Playing player (JRN-197) in place of the sound toggle; no sound.
- superseded: [JRN-142, JRN-175]
- **JRN-214** · steps: on desktop, scroll with wheel steps and fast flicks from the top to Haldi, capturing 20+ mid-motion frames · expected: zero teal (#0F5E5A) rows at the top or bottom edge of every frame; at most an indigo #0B1230 edge (ideally none).
- **JRN-215** · steps: on a touch device, scroll the page · expected: native scroll (no Lenis smoothing); no stripe.

## Finale v3 (reference port)
- superseded: [JRN-150, JRN-188, JRN-189, JRN-190, JRN-193]
- **JRN-216** · steps: scroll to the finale with ?guest=Priya at 1470x800, 390x844 and 320x640 · expected: matches the reference side by side: dusk-to-amber sky (no navy block, no dot grid), round twinkles, lantern swarm, calm fireworks in the top third, an ivory arch card with a true semicircular top, marigold/rose garland along the curve, sparkling gold glints, "Send a wish to" + gold-foil "Vihaan & Tara"; no text crosses the curve at any of the three widths.
- **JRN-217** · steps: press Release with an empty wish · expected: the card shakes and the input gets focus; nothing is released or stored.
- **JRN-218** · steps: type a wish and release · expected: a lantern carrying "Priya" lifts off from the card, a 5-shell salvo fires, then the share card appears (as before); reload keeps the released state; no network request carries the wish.
- **JRN-219** · steps: measure below the card · expected: closing line in gold Pinyon about 6vh under the card, the Emergent link 3vh under that, ~4vh bottom padding; no big empty gaps.
- **JRN-220** · steps: on phone count loops/canvases in the finale · expected: ≤2 (lanterns + fireworks); ≤18 lanterns; fireworks paused when the finale is off screen.

## Baraat & Wedding v2
- **JRN-221** · steps: scroll into the Wedding chapter until the car settles at 1470x800, 390x844 and 390x667 · expected: the whole car including tyres and bottom garland is visible, ≤58vh (desktop) / ≤46vh (phone), centred, ≥4vh below the wheels, a soft contact shadow under the tyres.
- **JRN-222** · steps: look at the bottom corners · expected: a realistic painted dhol bottom-right and brass trumpet bottom-left (no flat silhouettes), partly cut off by the edges, softly blurred, gently moving with scroll; on phone smaller and not overlapping the car.
- **JRN-223** · steps: watch the birds on desktop; check phone · expected: desktop shows small realistic white pigeons flapping (3-frame sprite); phone shows no pigeons.
- **JRN-224** · steps: compare the rest of the chapter · expected: palace silhouettes, floral canopy, petals, title and text unchanged; text contrast ≥4.5:1.

## Phone stability (round 4)
- **JRN-225** · steps: at 390x844 with 4x CPU, load /?guest=Priya, log scrollHeight, scroll slowly to the footer and back up, log scrollHeight again · expected: identical heights; layout-shift sum <0.1; the view never jumps back to an earlier section by itself; no long task >50ms while scrolling.
- **JRN-226** · steps: load on a phone · expected: the player is a compact single row ≤64px at the bottom above the safe area, not over the middle of the sky; it folds into the vinyl on first scroll.
- **JRN-227** · steps: open the preview and the console · expected: no "Compiled with problems" overlay; zero errors and zero warnings.
- superseded: [JRN-197 (phone layout only)]

## Car asset + chapter bottom strip (round 5)
- **JRN-228** · steps: open the new car image on a checkerboard · expected: both tyres complete and round to the ground, a soft shadow under them, transparent padding all round; the bottom 5% and side 5% are transparent except the shadow.
- **JRN-229** · steps: scroll the Wedding chapter until the car settles at 1470x800 and 390x844 · expected: visible ground space and the shadow under the tyres; the car is ≤58vh/≤46vh.
- **JRN-230** · steps: on a phone (Android Chrome / iPhone Safari or emulation toggling the address bar) scroll slowly through all five chapters with the bar shown and hidden · expected: no teal or other colour strip at the bottom at any point; the trumpet and dhol sit on the chapter ground at the corners, never cut.
- **JRN-231** · steps: at 390x844, 4x CPU, scroll from the opening through the palace to the carpet · expected: no lanterns float in front of the crown, facade, stairs, fountain or carpet (only the "Priya" lantern crosses the dome); smooth, no stutter; window.__invite.loops() ≤1 loop in the palace section; fountain water, petals, peacock and static fairy lights remain.
- superseded: [JRN-228]
- **JRN-232** · steps: scroll the Wedding chapter until the car settles at 1470x800 and 390x900 (bar hidden) · expected: the car has a complete windscreen frame with the garland hanging from its top bar; it sits on a perspective crimson-and-gold aisle runner with petals; the tyre bottoms are buried in painted petal heaps (no straight cut line visible); there are contact and body shadows; the aisle is visible below the car.
- **JRN-233** · steps: if a new car was swapped in, open the checker page · expected: old vs new on a checkerboard plus zoom crops of the windscreen top and both tyres; all automated checks pass.
- **JRN-234** · steps: release a wish and inspect the share-card buttons at 390x844 and 1470x800 · expected: "Download" (gold, label fully readable over the sheen), "WhatsApp" (white, green official glyph, plum label), "Share" (white, share icon; hidden where Web Share with files is unsupported); all 52px tall, single-line labels, equal widths with a 12px gap on desktop; stacked full-width at 390 with Download first; focus ring and a 2px press visible.

## Phone smooth (round 8)
- superseded: [JRN-231 (guest lantern), JRN-162, JRN-220 (phone canvases)]
- **JRN-235** · steps: on 390x844, document.querySelectorAll('canvas').length and the rAF loop counter with music paused · expected: 0 and 0; no fireworks.js/GSAP/lantern chunk requested; no "Tap the sky"; still painted sky plates in the opening and the finale.
- **JRN-236** · steps: Chrome trace at 390x844, 4x CPU, steady scroll top→bottom · expected: <5% frames over 16.7ms, zero over 50ms.
- **JRN-237** · steps: scroll the chapters on phone · expected: stacked sections, each hero fades/slides in once (500ms); no pinning; the dhol tap still works; desktop unchanged.
- **JRN-238** · steps: palace on phone · expected: 130vw strip centred, dome finial and both pavilions visible, never cut at the top.
- **JRN-239** · steps: full phone scroll HAR · expected: images <2.5MB total, none >300KB, no desktop files; Lighthouse LCP <2.5s, TBT <200ms, CLS <0.1.

## Round 9
- **JRN-240** · steps: ?guest=Priya, write "May your days be full of laughter", release, download · expected: the card shows "Dear Priya & family", the wish in quotes, "Vihaan & Tara · 12-14 Feb 2027 · Udaipur" and "#VihaanWedsTara"; with an 80-char wish and a 40-char name nothing overflows; without ?guest= it says "Dear Guest"; an HTML string shows literally.
- **JRN-241** · steps: desktop, clear storage, scroll through Mehendi slowly; reload and scroll there again · expected: first visit the henna draws with scroll (and reverses on scroll up); after it completes, later visits show it finished; with storage blocked it still draws with scroll.
- **JRN-242** · steps: tap each footer quick link and each "Jump to" item on phone and desktop · expected: lands on that chapter's top; links are gold, small, single row (wrapping neatly on 320px), keyboard accessible, ≥44px tap targets.
- **JRN-243** · steps: first screen at 360, 390, 430 and 1470 · expected: crisp names on one line on clean calm sky (no fireworks through the letters, no blur halo), date pill 20px below, nothing touching the edges.
- **JRN-244** · steps: scroll to the footer at 360 and 390 · expected: no dark scrim; gold closing line readable; link shows "Made with Emergent" / "Build yours with a simple prompt" on two lines, no divider, opens the utm URL in a new tab.
- **JRN-245** · steps: record 60s of the desktop first screen at 1470x800 and 1920x1080 · expected: no automatic-burst sparks cross "Vihaan & Tara" or the date pill.
- **JRN-246** · steps: footer at 360, 390 and 1470 · expected: no dark band or shadow anywhere; ivory quick-link pills with plum text (≥4.5:1); wine-plum closing line and plum link, each ≥4.5:1 against the actual sunset pixels; at 360 the arch card, closing line and link fit without awkward wrapping or touching the edges.
- **JRN-247** · steps: computed font-family of every visible text element at 390 and 1470 · expected: only Cormorant Garamond (plus Pinyon for the two gold "&"); no Italiana or Tenor Sans requested; header unchanged; all text ≥14px on phone, none at weight 300 below 20px; cold-load CLS <0.1.

## Intro (round 12)
- **JRN-248** · steps: cold load at 390x844 and 1440x900 · expected: the first visible frame is the clouds with "Dear Guest" and "Tap to light up the sky"; no flash of the site or white frame; the page can't scroll.
- **JRN-249** · steps: tap the clouds · expected: a rocket rises, the first shell pops and the clouds drift; ~0.3s later the left and right shells pop and the clouds fly off; "Vihaan & Tara", the date pill and the sky show underneath; music starts (Pause Kabira); ~2.6s later #vt-intro is gone and vt-lock removed and scrolling works; ~3.7s the desktop site fireworks start and tap-the-sky still works; phone returns to 0 canvases / 0 rAF.
- **JRN-250** · steps: desktop mouse-wheel on the clouds · expected: the show starts and the page doesn't jump.
- **JRN-251** · steps: open /#sangeet · expected: the intro shows; after it unlocks the page lands on Sangeet.
- **JRN-252** · steps: console + CLS · expected: 0 errors; CLS ≤0.01; phone scroll after the intro as smooth as before.
- **JRN-253** · steps: first load → tap; reload; open /?intro; tap "Replay the intro"; open a private window · expected: the intro shows on the first load; the reload opens straight on the names with no cloud flash (no #vt-intro, no vt-lock, site fireworks on desktop); /?intro shows it again; the footer link replays it; the private window shows it.
