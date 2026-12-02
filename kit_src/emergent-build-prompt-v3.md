# Royal wedding invite (Himanshu Khatter, @itsallaboutaclick) - Emergent build prompt v3 (phone + desktop)

Status: mobile set (9:16) is final apart from small retouch smudges; desktop set (16:9) is INTERIM: d1 has a rebuilt lake, d2 is a mirror-extended gateway, d3 has the balcony figures painted out. Regenerate d1-d3 in true 16:9 with image-prompts-16x9.md when time allows; the build prompt stays the same.

Hard rules: no religious symbols or deity imagery, no crescent moons or star shapes, no real people, no emoji icons, no default fonts, no purple AI gradients (UI). Event cards are text-only. Do not name films in image/video prompts; describe the look instead.

## Paste into Emergent (attach all 6 plates in this order: m1, m2, m3, d1, d2, d3)

```
Build a single-page royal wedding invitation website for a FICTIONAL couple. It must look spectacular on BOTH phone and desktop. English only.

CONFIG
Couple: Kabir & Ira
Venue: Aravali Palace (fictional), Udaipur, Rajasthan
Dates: Fri 12 - Sun 14 Feb 2027
Events: Haldi Fri 11:00 AM · Mehendi Fri 4:00 PM · Sangeet Sat 7:30 PM · Baraat & Wedding Ceremony Sun 5:30 PM · Reception Sun 9:00 PM
Hashtag: #KabirWedsIra
Countdown target: 12 Feb 2027 11:00 IST
Guest greeting: read ?guest=Name from the URL ("Dear Priya & family"), default "Dear Guest".

ASSETS (6 attached images, in this order):
MOBILE set, portrait: m1 (palace over a lake, fireworks and lanterns in the sky), m2 (gateway with stairs), m3 (courtyard with a fountain and a reflecting pool).
DESKTOP set, landscape 16:9: d1 (wide palace over a lake with fireworks and lanterns), d2 (wide gateway with stairs), d3 (wide courtyard with a teal carpet).
Responsive rule: use the DESKTOP set when the viewport is at least 900px wide AND landscape (aspect ratio 1.2 or wider). Otherwise use the MOBILE set (this includes tablets in portrait). Swap sets on resize/orientation change without losing the scroll position. Convert to WebP, preload only the active set's first image, lazy-load the rest. object-fit: cover, centred.

SCROLL JOURNEY (sticky ~600vh section, scroll drives everything; same timeline on both, only origins and scales differ):
0: Opening state on plate 1 (m1 or d1). "Kabir & Ira" centred near the top over a soft dark gradient scrim (top 30%, fading to transparent) because fireworks sit behind it; on desktop the names are large (clamp(64px, 9vw, 140px)). The guest greeting pill and a "Click to open" button sit over a dark scrim lower on the screen (the lake reflection is bright). Clicking plays a shutter flash + sound (a nod to the creator's handle) and unlocks scroll.
0-25%: plate 1 slow push-in. Mobile m1: transform-origin 53% 62%, scale 1.0 to 1.25. Desktop d1: transform-origin 56% 60%, scale 1.0 to 1.3. Dates fade in.
25-32%: LIVE lantern wipe: one huge, blurred, glowing pink lantern sweeps across the screen; plate 2 replaces plate 1 behind it.
32-60%: plate 2 slow descent. Mobile m2: from the dome down to the stairs (scale 1.15 to 1.5, translateY top to bottom). Desktop d2: pan from the dome (origin 50% 18%) to the stairs (origin 50% 88%) at scale 1.35. Small caption lines fade in and out ("You are invited", the venue).
60-67%: second lantern wipe; plate 3 replaces plate 2.
67-85%: HAND-OFF INTO THE PAGE. Mobile m3: DIVE INTO THE WATER: push-in toward the pool, transform-origin 50% 85%, scale 1.0 to 1.8, with the pool ripple growing from 2px to 24px displacement. Desktop d3: walk down the carpet: transform-origin 50% 92%, scale 1.0 to 1.9, no ripple. On both, a Deep Teal (#0F5E5A) wash rises from the bottom of the screen and is fully opaque by 85%. Do NOT sample the plate colours; the wash is exactly the page background colour, so there is no seam.
85%+: the invitation on Deep Teal #0F5E5A with a subtle damask pattern at 6% opacity: a plain "K & I" monogram in Pinyon Script inside a thin gold arch (NO emblem or deity), "INVITE", the names, then five arched cream event cards (text only: Haldi, Mehendi, Sangeet, The Wedding, Reception). Then normal sections: meet the couple (carved cream frame, placeholder portraits), venue map with a Directions button, photo gallery with lightbox, countdown with an .ics "Save the dates" button, footer.

DESKTOP LAYOUT (>= 900px): invitation content in a centred column (max-width 680px) over the damask; event cards in a row (3 + 2 on narrower desktops) with a hover lift and soft gold glow; meet the couple in two columns; venue with the map on the left and details on the right; gallery as a 3-column masonry with lightbox; countdown with large Cormorant numerals, centred. Mobile stays a single column.

LIVE LAYERS (on top, crisp). The plates already contain distant fireworks and lanterns, so keep these live layers lighter and nearer:
- Lanterns: 12-15 visible at once across 3 depth layers with parallax tied to scroll speed and gyro (phone) or mouse (desktop, layers shift by about 12 / 24 / 40px with the cursor). CSS transforms, will-change, pause offscreen, device pixel ratio capped at 2. Tapping or clicking a lantern releases a "wish lantern" carrying the guest's name.
- Fireworks: canvas bursts, round soft peony shapes (gold and pink, never star-shaped), one every ~2s through the first 25% of the scroll, spawned in empty sky gaps, bigger on tap or click.
- Water: animate the lake reflection on plate 1 (bottom 30% on m1, bottom 23% on d1) and the pool on m3 (bottom 32%) with a slow displacement ripple (SVG feTurbulence + feDisplacementMap, ~2px, 8s loop) and a faint light shimmer, so the reflections never look like static mirrors.
- Falling marigold petals in 3 depth layers; twinkling warm-white dots over the gateway section.
- Gold-foil names (background-clip: text) with a light sweep as they enter, and on hover on desktop.
- Soft dhol and shehnai audio bed that fades in after "Click to open", with a sound toggle.
- Finish: apply to the plates a gentle grade (contrast 1.03, saturate 0.95), a 4% film grain overlay and a 12% vignette so the images feel photographic, not glossy.
- Keep text off the busy top 22% of m3 and d3 (garlands and chandeliers).

DESIGN
Palette: Midnight #0B1230, Indigo Dusk #1C2760, Deep Teal #0F5E5A, Emerald #0E6B55, Rani Pink #C2406F, Marigold #F2A93B, Amber #E8892B, Ivory #F7EBD3, Antique Gold #C9A24B.
Fonts (Google Fonts, no defaults): Cormorant Garamond Light Italic for names, Pinyon Script for flourishes and the monogram, Italiana for headings, Tenor Sans for wide-tracked labels, Cormorant Garamond Medium 17px+ for body.
Hard rules: no religious or sacred symbols, no deity or statue imagery, no crescent moons or star shapes, no real people, no emoji icons, no purple AI gradients.

MOTION & PERFORMANCE
GSAP ScrollTrigger. prefers-reduced-motion: show still plates, no auto animation. Load under 3s on 4G (mobile) and 2s on broadband (desktop).

FOOTER: "Made with Emergent. Build yours in minutes" linking to https://app.emergent.sh/?utm_source=viral_build&utm_medium=organic_viral_build

ACCEPTANCE CHECKS: test at 390x844, 768x1024, 1440x900 and 1920x1080; the plate set swaps correctly on resize; ?guest= works; countdown correct; .ics downloads; map button; gallery lightbox; sound toggle; both lantern wipes hide the plate swaps; the hand-off into the teal page has no visible seam on phone and desktop; names readable over the plate-1 fireworks.
```
