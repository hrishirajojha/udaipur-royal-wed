# Phase 1 Journeys — The Painted Strip Journey (v2)

superseded: [JRN-9, JRN-10, JRN-11, JRN-12, JRN-13, JRN-14, JRN-16, JRN-22, JRN-23, JRN-24, JRN-25, JRN-26, JRN-27, JRN-28, JRN-29, JRN-30, JRN-31, JRN-32, JRN-33, JRN-34, JRN-35, JRN-36, JRN-37, JRN-44, JRN-47, JRN-48, JRN-49, JRN-50, JRN-51, JRN-52, JRN-53, JRN-54, JRN-55]

## Still valid from v1 (unchanged behaviour)
- **JRN-1 … JRN-8** Greeting rules: "Dear Priya & family", "Dear Guest", "Dear Sharma Family", "Dear The Mehtas And Family", "Dear Priya & Rahul & family", empty → "Dear Guest", 40-char cap, injection renders as literal text.
- **JRN-15** Names centred near the top over a dark scrim; pill + "Click to open" in the bottom third; readable ≥4.5:1 (now over the strip's sky).
- **JRN-17 … JRN-21** Scroll locked before open; flash + click on open; audio-blocked still unlocks; "Skip intro" reachable by Tab; reload returns to the closed gate.
- **JRN-38 … JRN-43** Invitation block, cards, desktop layout, fonts, hard rules, config edits.
- **JRN-45, JRN-46** Alt text and focus rings; no horizontal scroll at 390, 768, 1440/1470 and 1920.
- **JRN-56, JRN-57** Scrolling hard while locked, then opening, starts at the top; the "&" contrast is ≥4.5:1.

## 1A — Strip generation
- **JRN-58** · steps: open `/strip-review/index.html` · expected: 5 tiles (1792x1344 each) plus the full 1792x6720 strip are shown, sky → crown → facade → courtyard → carpet, in one consistent style and lighting.
- **JRN-59** · steps: zoom to 100% at each of the 4 tile boundaries · expected: the architecture continues exactly, with no seam, gap, or jump in sky colour or brightness.
- **JRN-60** · steps: inspect every tile at 100% · expected: no people, figures, statues, deities, religious symbols, crescents, star shapes, diyas, sky lanterns or text; no melted windows, warped domes or stray floating objects; key architecture sits in the centre 50%.
- **JRN-61** · steps: sample the bottom 25% of tile 05 · expected: every pixel is exactly #0F5E5A.
- **JRN-62** · steps: check file sizes · expected: tile 01 < 300 KB; tiles 02–05 < 450 KB each.

## 1B — Scroll system
- **JRN-63** · steps: load at 390x844 and 1470x708 with ?guest=Priya · expected: the first screen is the top of the strip: sky, "Kabir & Ira" with a gold-foil "&", date line, "Dear Priya & family" pill, "Click to open", "Skip intro", 3–4 lanterns visibly drifting, and dome tips just peeking up from the bottom.
- **JRN-64** · steps: inspect the strip at 390x844 and at 1470x708 · expected: phone strip is 200vw wide and centred, with no horizontal scroll; desktop strip is 100vw wide; tiles stacked with zero gap.
- **JRN-65** · steps: open the gate and scroll the whole page with wheel, trackpad and touch · expected: there are no cuts, wipes, crossfades or pinned sections, only native scroll smoothed by Lenis; touch feels native; no scroll-jacking.
- **JRN-66** · steps: screenshot at 0, 15, 30, 45, 60, 75 and 90% of page height at 1470x708 and 390x844 · expected: no frame is a single flat colour (except the intended invitation page, which carries damask and content); no visible seam between tiles or between the strip and the teal page.
- **JRN-67** · steps: scroll through the palace section · expected: lanterns in 3 depth layers move at different speeds (back blurred and slow, front large and fast) and front lanterns visibly pass in front of the palace architecture; lanterns appear all the way down to the courtyard.
- **JRN-68** · steps: on phone, scroll the first screen with ?guest=Priya · expected: a front lantern reading "Priya" in gold Pinyon Script (≥32px) crosses the dome, moving slower than the other front lanterns; readable in passing.
- **JRN-69** · steps: repeat with no guest parameter, and with ?guest=Sharma%20Family · expected: the guest lantern reads "With love"; "Sharma Family" fits on the lantern body (wraps to two lines if needed).
- **JRN-70** · steps: scroll 0 → 25% of the strip height · expected: the sky deepens from rose-dusk toward indigo (overlay up to 0.35); round gold and pink peony fireworks bloom around the dome while it is on screen; no star shapes.
- **JRN-71** · steps: scroll to the courtyard · expected: about 12 marigold petals drift down over the fountain and carpet area only, not over the sky.
- **JRN-72** · steps: scroll until the carpet reaches the viewport centre and keep going · expected: a gold arch outline draws in step with scroll (reverses on scroll up), then "K & I" fades in inside it, then "INVITE" and the names, all on the carpet in the same scroll; then the celebrations cards follow unchanged.
- **JRN-73** · steps: sample colours across the strip-bottom / page boundary at both viewports · expected: both sides exactly #0F5E5A (delta 0); no line, and no grain, filter or vignette over the teal.
- **JRN-74** · steps: measure the scroll distance from the first screen until the carpet reaches viewport centre · expected: about 3 phone screens (≥2.5) and about 5 desktop screens (≥4.5).
- **JRN-75** · steps: press "Skip intro" · expected: the page smooth-scrolls to the monogram; scrolling then works both ways.
- **JRN-76** · steps: emulate prefers-reduced-motion · expected: no parallax, static lanterns, no fireworks or petals; all content readable.
- **JRN-77** · steps: cold load at 390x844 with ~9 Mbps / 170 ms RTT and CPU 4x, 3 runs · expected: first screen visible in ≤ 2.5 s (median); only tiles 1–2 load eagerly.
- **JRN-78** · steps: until the user approves the real tiles · expected: the page uses the procedural placeholder strip, not the old plates, and switching to the real tiles is a one-path change.

## 1A Revision journeys
- **JRN-79** · steps: open the review page after the tiles 1–2 regeneration · expected: tiles 1–2 are downloadable at full 1792x1344 resolution in the FLUX.1 style; tile 1's top 60% is open smooth sky, with only dome and chhatri tips at its bottom edge; tile 2 shows the rich crown (central ivory dome, chhatris, jharokhas, garlands) centred on x=896; seam 1/2 sits on a calm band; prompts.json logs both tiles.
- **JRN-80** · steps: view the full stitched strip at 100% and at phone crop (centre 50% at ~390px wide) · expected: one straight central axis (dome → archway → fountain → carpet), one style, light warming downward, fountain ≈40% of tile width, carpet borders converging to the fountain, bottom 25% of tile 5 flat #0F5E5A; no seam through a dome, arch or fountain.

## Stage A (v3) journeys
- **JRN-81** · steps: load the page at 390x844 and 1470x708 · expected: the real painted strip is shown (no vector placeholder anywhere; no request to /strip-placeholder/).
- **JRN-82** · steps: on the first screen, watch for 5s, then start scrolling · expected: a marigold-and-mango-leaf toran hangs across the top and sways; on scroll it lifts up and out of frame like a curtain.
- **JRN-83** · steps: scroll to the palace towers · expected: 4–6 strings of tiny warm bulbs hang in catenary curves between the towers, lined up with the art, twinkling at random.
- **JRN-84** · steps: scroll until the dome comes on screen · expected: 5–7 green parakeets with flapping wings fly left to right in front of the dome, once.
- **JRN-85** · steps: scroll past the facade · expected: 20–30 tiny soft 4-point cross glints flash briefly on the facade (no star shapes); gold dust drifts throughout at low opacity.
- **JRN-86** · steps: with the dome on screen, tap or click an empty patch of sky · expected: a round gold or pink peony firework bursts at that point; ambient peonies also bloom around the dome; no star shapes.
- **JRN-87** · steps: at the forecourt on desktop, move the cursor left and right; on phone, tilt the device (gyro allowed) · expected: the peacock on the railing turns its head to follow; with gyro denied it idles with a look-around and nothing errors.
- **JRN-88** · steps: tap the peacock · expected: it fans its tail with a shimmer, then settles; tap target ≥44px.
- **JRN-89** · steps: watch the fountain for 6s · expected: 3 arcs of droplets fall, aligned to the fountain in the art; a ripple ring spreads on the pool about every 1.5s; petals float on the pool.
- **JRN-90** · steps: scroll the carpet to the viewport centre and on, then back up · expected: a marigold/pink/white rangoli border draws along both carpet edges in step with scroll (floral/geometric only, no sacred symbols), then the gold arch monogram draws, then "K & I", INVITE and the names; it reverses on scroll up.
- **JRN-91** · steps: scroll through the forecourt to the carpet · expected: marigold and rose petals start falling at the forecourt and come to rest on the carpet.
- **JRN-92** · steps: on desktop, move the cursor slowly, then fast · expected: a soft warm glow follows the cursor; fast moves leave a short trail of petals.
- **JRN-93** · steps: load the page · expected: a sound toggle sits at the bottom-right, ≥44px, OFF; no ambient sound plays (the shutter click on "Click to open" still plays).
- **JRN-94** · steps: turn sound on, scroll from the sky to the forecourt · expected: a soft shehnai pad on the sky, one dhol roll as the dome lands, fountain water near the forecourt; smooth crossfades; synthesised if no /audio files; toggle off silences everything.
- **JRN-95** · steps: on 390x844, scroll the whole journey while counting particles · expected: never more than 120 live particles; smooth scrolling.
- **JRN-96** · steps: take screenshots at 0, 15, 30, 45, 60, 75 and 90% of page height at 1470x708 and 390x844, with a second shot 500 ms later at each point · expected: every point shows something moving, glinting or reacting; there are no flat single-colour frames, no tile seams and no strip/teal seam.
- **JRN-97** · steps: emulate prefers-reduced-motion · expected: still art; no toran sway, parakeets, glints, dust, fireworks, droplets, petal rain or cursor trail; all content readable.
- **JRN-98** · steps: on 390x844 check the toggle, gate buttons and the "Skip intro" link · expected: all are ≥44px tap targets and none sits under the browser bars.

## Stage A fold-in journeys
- **JRN-99** · steps: fetch the page HTML without JavaScript · expected: og:title "Kabir & Ira · 12-14 Feb 2027 · Udaipur", og:description "You're invited to three days of colour, music and celebration by the lake.", an absolute og:image pointing to a 1200x630 image (strip top + names), and twitter:card summary_large_image.
- **JRN-100** · steps: open with ?guest=Priya, reach the invitation, tap Share · expected: a WhatsApp link opens with the current URL including ?guest=Priya.
- **JRN-101** · steps: read the countdown · expected: days, hours, minutes and seconds to 12 Feb 2027 11:00 IST, correct for the device's own timezone (check by faking 2 timezones); Italiana numerals on small gold arches; it ticks every second.
- **JRN-102** · steps: fake a clock after the target · expected: "The celebrations have begun".
- **JRN-103** · steps: tap "Save the dates" · expected: an .ics downloads with 5 VEVENTs at the exact times in Asia/Kolkata (Reception ending 15 Feb 01:00), each with the venue location; it imports cleanly into Google and Apple Calendar (human check).

## Opening v5 journeys
superseded: [JRN-17, JRN-18, JRN-19, JRN-20, JRN-21, JRN-56, JRN-75, JRN-86]
- **JRN-175** · steps: load /?guest=Priya at 390x844 and 1470x800 and wait 2s · expected: no gate; a painted dusk sky (or the reference SVG clouds as fallback) with far and near lantern swarms and big fireworks already bursting (opening salvo); "Kabir & Ira" with a gold Pinyon "&"; the date pill; at the bottom "Dear Priya & family", "SCROLL TO ENTER" and a dripping gold line; "Tap the sky" top-right; sound toggle bottom-right and OFF.
- **JRN-176** · steps: scroll immediately with wheel and touch · expected: the page scrolls at once; the palace rises from below as before, names fade up, fireworks and lanterns continue behind until the palace takes over; no seam between the new sky and the strip's sky.
- **JRN-177** · steps: tap the sky at two points · expected: a shell launches toward each tapped spot.
- **JRN-178** · steps: scroll the hero fully out of view, then back · expected: the fireworks pause (no rAF work) while it is out of view and resume when it returns.
- **JRN-179** · steps: load /#mehendi and /?guest=Priya#reception · expected: the page lands straight on that chapter; the greeting still applies.
- **JRN-180** · steps: check the fireworks file · expected: fireworks.js is byte-identical to the user's file (sha256 match); the old fireworks code is gone.
- **JRN-181** · steps: check the Reception chapter at 1470x800 · expected: no rectangular box or hard vertical edges around the palace.
- **JRN-182** · steps: check the Mehendi chapter on phone · expected: "Garden Pavilion" does not split across lines.

## Opening v6 journeys
- **JRN-183** · steps: at 1470x800 and 390x844, scroll slowly from the top to the Haldi chapter and back up, screenshotting at 10%, 25%, 40% and 55% of that stretch · expected: one sky only; no streaks or smears; no horizontal or vertical seam; fireworks stay sharp; the domes rise in front of the live sky; the sky stack fades out as the crown fills the screen and back in on the way up.
- **JRN-184** · steps: inspect the DOM and running loops · expected: no canvas with class "fireworks" and no other firework loop in the opening or journey region; only RoyalFireworks on .sky-fw; the sky stack is one sticky 100svh container; the canvases match its size.
- **JRN-185** · steps: resize the window across sizes (e.g. 1920, 1470, 1024, 768, 390) and wait 40s at each · expected: the cloud plate's edges never come into view.
- **JRN-186** · steps: on a throttled phone (9 Mbps / 170 ms / CPU 4x, production build), try to scroll at 0.8s · expected: the page scrolls before React has loaded; when React takes over there is no jump, flash or re-layout.
- **JRN-187** · steps: scroll the hero out of view and back · expected: fw.pause() is called once the sky is hidden, and fw.play() when it returns.
