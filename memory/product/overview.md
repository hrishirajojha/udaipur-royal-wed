# Requirements: Kabir & Ira — Royal Wedding Invitation

## Core Value
One cinematic, scroll-driven page that feels like walking into a fictional Rajasthani palace wedding: open the gate, glide past the lake, through the gateway, dive into the courtyard pool and surface on a deep-teal invitation that tells the guest everything (events, venue, countdown, calendar) and makes them want to share it. It must look spectacular on BOTH phone (390x844) and desktop (1440/1920), with no visible seams or cuts.

## Personas & Roles
- **Guest** (only role, no login): opens a personalised link (`?guest=Name`) on a phone (WhatsApp) or desktop, scrolls the journey, reads events, saves dates, gets directions, shares.
- **Creator** (Himanshu Khatter, @itsallaboutaclick): edits all copy in one config object at the top of the code; later drops a licensed audio track at `/audio/bed.mp3`.

## Features
| id | feature | persona | phase |
|---|---|---|---|
| F-1 | One config object at the top of the code holding all editable copy (names, dates, venue, hashtag, event list with start/end times, bios, couple tagline, captions) | Creator | 1 |
| F-2 | Personalised greeting from `?guest=` (title-cased, 40-char cap, plain text, "family" de-dup, default "Dear Guest") | Guest | 1 |
| F-3 | Responsive plate sets: mobile m1–m3 / desktop d1–d3 (≥900px AND aspect ≥1.2), swap on resize keeping scroll position, WebP, preload active plate 1 only, lazy-load rest, gold lantern loader | Guest | 1 |
| F-4 | Opening gate: names over top scrim, greeting pill + "Click to open" over bottom scrim, shutter flash + synthesised shutter sound, scroll locked until opened, "Skip intro" link, reload returns to gate | Guest | 1 |
| F-5 | ~600vh sticky GSAP ScrollTrigger journey (svh/dvh, scrub ~0.8): plate-1 push-in + dates, plate-2 descent/pan + captions, plate-3 hand-off | Guest | 1 |
| F-6 | Two live CSS/SVG pink lantern wipes that fully hide the plate 1→2 and 2→3 swaps | Guest | 1 |
| F-7 | Water ripple + faint shimmer (SVG feTurbulence + feDisplacementMap, ~2px, 8s loop) on m1 bottom 30%, d1 bottom 23%, m3 bottom 32% | Guest | 1 |
| F-8 | Hand-off: mobile "dive into the water" (m3, origin 50% 85%, 1.0→1.8, ripple 2→24px); desktop "walk down the carpet" (d3, origin 50% 92%, 1.0→1.9, no ripple); Deep Teal #0F5E5A wash rises, opaque at 85%, no seam | Guest | 1 |
| F-9 | Photographic finish on plates: contrast 1.03, saturate 0.95, 4% film grain, 12% vignette | Guest | 1 |
| F-10 | Invitation block on #0F5E5A with 6% damask: "K & I" Pinyon monogram in thin gold arch, "INVITE", names, hashtag, five arched cream text-only event cards (desktop: row, 3+2 on narrower, hover lift + gold glow; centred 680px column) | Guest | 1 |
| F-11 | Gold-foil names (background-clip: text) with light sweep on enter, and on hover on desktop | Guest | 1 |
| F-12 | prefers-reduced-motion: still plates, no auto animation | Guest | 1 |
| F-13 | Accessibility: alt text on every plate, visible focus states, ≥4.5:1 text contrast via scrims, keyboard-operable controls, no horizontal scroll | Guest | 1 (kept in 2, 3) |
| F-14 | Live lanterns: 12–15 visible across 3 depth layers, parallax from scroll speed + gyro (phone) / mouse (desktop, ~12/24/40px); iOS gyro permission requested on "Click to open", silent fallback | Guest | 2 |
| F-15 | Wish lantern: tap/click/keyboard on a lantern releases a lantern carrying the guest's name ("With love" if no name) | Guest | 2 |
| F-16 | Canvas fireworks: round soft peony bursts (gold, pink; never star-shaped), ~1 every 2s during first 25% of scroll, in empty sky gaps, bigger on tap/click | Guest | 2 |
| F-17 | Falling marigold petals (3 depth layers); twinkling warm-white round dots over the gateway section | Guest | 2 |
| F-18 | Audio bed: Web Audio synthesised soft ambient pad (no samples, no external URLs) fading in after "Click to open"; uses `/audio/bed.mp3` if present; sound toggle | Guest/Creator | 2 |
| F-19 | Performance guards: particle caps per device (fewer on phones), pause when tab hidden / offscreen, DPR capped at 2, will-change on moving layers | Guest | 2 |
| F-20 | Meet the couple: two ornate carved cream frames each with a gold initial ("K", "I") on a damask panel, bios from config, Pinyon line "Two people. One very long celebration." (desktop two columns) | Guest | 3 |
| F-21 | Venue: Leaflet + OpenStreetMap map centred 24.5764, 73.6835 with marker "Aravali Palace (fictional)"; Directions button opens Google Maps to those coordinates (desktop: map left, details right) | Guest | 3 |
| F-22 | Gallery: crops of the attached plates + damask/gradient placeholders, lightbox (desktop: 3-column masonry) | Guest | 3 |
| F-23 | Countdown to 2027-02-12T11:00:00+05:30 (large Cormorant numerals); after target shows "The celebrations have begun" | Guest | 3 |
| F-24 | "Save the dates" .ics download with five VEVENTs in Asia/Kolkata, venue on each | Guest | 3 |
| F-25 | Share button opening WhatsApp with the current URL (keeping ?guest=) | Guest | 3 |
| F-26 | Open Graph + Twitter card meta (og:image = plate 1, title "Kabir & Ira - 12-14 Feb 2027, Udaipur", description "You're invited") | Guest | 3 |
| F-27 | Footer: "Made with Emergent. Build yours in minutes" → https://app.emergent.sh/?utm_source=viral_build&utm_medium=organic_viral_build | Guest | 3 |
| F-28 | Final QA at 390x844, 768x1024, 1440x900, 1920x1080; no horizontal scroll; load budget; list of anything unverifiable | Creator | 3 |

## Phases
- **Phase 1 (v2 REBUILD, user direction): The Painted Strip Journey.** One continuous AI-painted 1792x6720 strip (sky → dome → facade → courtyard → teal carpet; fal.ai FLUX.2 [pro] text-to-image + outpaint, Emergent Universal Key, user reviews tiles before wiring), native Lenis scroll with rAF parallax, 3-layer SVG lanterns + guest-name lantern, dome fireworks, courtyard petals, sky deepening overlay, gold arch monogram drawn on the carpet, seamless teal invitation. Replaces F-3, F-5..F-9 (plates, pinned journey, wipes, ripple, plate finish are retired; old plates m1–d3 not used in the scroll). Pulls forward from phase 2: the journey lanterns (F-14 depth layers), a guest-name lantern, fireworks around the dome (F-16) and courtyard petals (F-17). Keeps F-1, F-2, F-4, F-10..F-13. Docs: [phase1/requirement.md](phase1/requirement.md), [phase1/journeys.md](phase1/journeys.md)
- **USER RE-PLAN (big creative pass), 3 stages with a stop after each:**
  - **Stage A (phase 1 v3): The main journey, made lavish.** Real FLUX strip wired in; detail layers: toran, fairy lights, parakeets, mirror glints, gold dust, tap fireworks, peacock, fountain, rangoli, petal rain, cursor glow; sound toggle (off by default). Spec: phase1/requirement.md "STAGE A (v3)".
  - **Stage B (phase 2): Event worlds.** Cards become doors (shared-element zoom, URL hash), a common world spine, Haldi "Golden Hour" and Mehendi "The Hidden Name". Docs: [phase2/requirement.md](phase2/requirement.md), [phase2/journeys.md](phase2/journeys.md). Stage A APPROVED by the user (real-phone check passed).
  - **Stage C (phase 3): Sangeet, The Wedding, Reception worlds.** Reception photo-booth card, end-of-film footer.
  - Folded into Stage A: OG/Twitter link previews (new copy), WhatsApp share button, countdown on gold arches, all-events 'Save the dates' .ics.
  - **Stage D (phase 4, after C):** Meet the couple (two arch frames with K / I, bios, closing line; placed after the invitation intro, before the cards), Venue + warm-styled Leaflet map with gold pin, 'Get directions', 'Nearest airport: Udaipur (UDR)' (after the cards), Wish lantern on the journey sky (ivory card, 80 chars, local only).
  - DROPPED: gallery (F-22).
- **USER RE-PLAN #2 (after Stage A sign-off): scroll chapters instead of event worlds.** Stage B (event worlds / card doors) was cancelled before sign-off and is being removed; Stage C and Stage D are replaced:
  - **Pass 1 (phase 2 v2):** card click smooth-scrolls to its chapter; five pinned colour chapters with painted transparent hero objects (urn, line-art palm with henna, dhol + disco ball, vintage car, night palace); wish-lantern finale (local only) + 1080x1920 share card; closing line + footer. Docs: [phase2/requirement.md](phase2/requirement.md), [phase2/journeys.md](phase2/journeys.md)
  - **Pass 2 (phase 3):** "How it started" (bios intro with K/I arches, then 4 sideways painted vignettes) between the invitation and the cards; a painted Udaipur map whose gold route draws from UDR to the palace pin, with "Get directions", "Nearest airport: Udaipur (UDR)" and "Save the dates", after the Reception chapter.
  - DROPPED: event worlds, Meet-the-couple frames, live Leaflet map, gallery.
- **Current round (phase 2 doc, REQ-454..REQ-532):** Opening v6/v7 (one sticky sky, no smear), fireworks v5, rename to **Vihaan & Tara** (#VihaanWedsTara, "V & T"), mobile performance overhaul + Lighthouse measurement (pod production build, then the deployed URL), "Now Playing" music player, Finale v2. Pass 2 is ON HOLD.
- **(Original, superseded by the re-plan) Phase 2: Live Magic & Sound.** Gyro/mouse tilt parallax on the lanterns, tap-to-wish lantern (F-15), bigger-on-tap fireworks, twinkles, audio bed + toggle (F-18), performance guards (F-19).
- **Phase 3: The Rest of the Invite + Final QA.** Couple, map, gallery, countdown, .ics, share, OG meta, footer, 4-viewport QA. Delivers F-20 to F-28.
- **Dec 2026 rounds (new doc numbering):** phase3/ = intro v3 package + sharp desktop sky (fireworks v6, done, tested it.20–21); phase4/ = real firework clip in cloud intro (done, it.22–23, later superseded); phase5/ = ivory envelope + gold V & T wax-seal intro replacing clouds (done, tested it.24); phase6/ = mobile optimisation from audit (sideways phones static, clean share link, lighter images, safe areas, contrast, focus, compact player <900px, /api/calendar.ics for iPhone; done, tested it.24–26). Master prompt PDF at /downloads/.

## UI/UX Rules
- Palette (only these): Midnight #0B1230, Indigo Dusk #1C2760, Deep Teal #0F5E5A, Emerald #0E6B55, Rani Pink #C2406F, Marigold #F2A93B, Amber #E8892B, Ivory #F7EBD3, Antique Gold #C9A24B. Page background below the journey = #0F5E5A exactly.
- Fonts (Google Fonts, no defaults): Cormorant Garamond Light Italic (names), Pinyon Script (flourishes, monogram), Italiana (headings), Tenor Sans (wide-tracked labels), Cormorant Garamond Medium ≥17px (body).
- Hard rules: no religious or sacred symbols, no deity or statue imagery, no crescent moons or star shapes (fireworks round peonies, twinkles round dots), no real people, no emoji icons, no purple AI gradients, no stock photos, no images beyond the attached plates, no Emergent link other than the footer link. Event cards are text-only.
- Mobile-first single column; desktop ≥900px rules per feature rows (centred 680px invitation column, card row 3+2, two-column couple, map left/details right, 3-col masonry gallery).
- Motion: GSAP ScrollTrigger, scrub ~0.8, transforms + opacity only, svh/dvh units for the sticky section (no iOS address-bar jumps).
- Text kept off the busy top 22% of m3/d3. Names over plate 1 always on the top scrim; greeting + button on the bottom scrim.
- Accessibility: alt text on plates, visible focus, ≥4.5:1 contrast, keyboard operable, "Skip intro".

## Integrations
| need | choice | key needed |
|---|---|---|
| Scroll animation | Lenis smooth scroll (lerp 0.08) + rAF translate3d parallax (v2; GSAP optional for helpers) | none |
| Strip art (asset pipeline) | fal.ai FLUX.2 [pro] text-to-image + FLUX.2 [pro] outpaint (or same-family fill), Emergent Universal Key | Universal Key (no user key) |
| Fonts | Google Fonts | none |
| Map (phase 3) | Leaflet + OpenStreetMap tiles | none |
| Directions (phase 3) | Google Maps link to 24.5764,73.6835 | none |
| Share (phase 3) | WhatsApp share link (wa.me / api.whatsapp.com) | none |
| Audio | Licensed track "Kabira (Encore)" (user holds the licence): /audio/kabira-encore.m4a + .mp3, Media Session artwork /audio/vinyl-artwork-512.png; "Now Playing" player replaces the sound toggle and the synthesised ambient bed (Web Audio synth kept only for effect sounds: thumps, shutter, dhol) | none |
| Fireworks | User-supplied RoyalFireworks v5 (vendor/fireworks.js, unedited) | none |
| Calendar (phase 3) | Client-generated .ics | none |
Frontend-only experience; backend stays the template default (no DB data needed). `/api/openapi.json` must stay reachable.

## Edge Cases
- Guest name: decode + trim; ends with "family" / "& family" / "and family" (case-insensitive) → "Dear {Name}", else "Dear {Name} & family"; title-case; cap 40 chars; plain text only (never inserted as HTML); empty/missing → "Dear Guest". Examples: `?guest=Priya` → "Dear Priya & family"; `?guest=Sharma%20Family` → "Dear Sharma Family".
- Reload mid-page → back to the closed gate at the top.
- Resize/rotate across the breakpoint → swap plate sets, keep scroll position.
- iOS gyro needs permission → request on "Click to open"; denied/unavailable → scroll-only parallax, no error.
- Audio blocked / unsupported → page still works silently; toggle reflects state.
- Countdown after target → "The celebrations have begun".
- Reception ends next day (Mon 15 Feb 2027 01:00 IST) in the .ics.
- og:image needs an absolute URL → correct on the deployed domain; on preview it points at the preview domain.
- Plate failure → solid Midnight background, text still readable.
- Reduced motion → still plates, fades instead of wipes, no particles, content fully readable.

## Seed Data
No database seed. All content lives in the config object:
- Couple: Kabir & Ira · Venue: Aravali Palace (fictional), Udaipur, Rajasthan · Dates: Fri 12 – Sun 14 Feb 2027 · Hashtag: #KabirWedsIra · Countdown target: 2027-02-12T11:00:00+05:30.
- Events (Asia/Kolkata): Haldi Fri 12 Feb 11:00–13:00 · Mehendi Fri 12 Feb 16:00–19:00 · Sangeet Sat 13 Feb 19:30–23:30 · Baraat & Wedding Ceremony ("The Wedding") Sun 14 Feb 17:30–20:30 · Reception Sun 14 Feb 21:00 – Mon 15 Feb 01:00.
- Kabir bio: "Kabir collects postcards from places he hasn't been yet and believes every plan improves with a long drive. He met Ira over rooftop chai and has been late to everything since."
- Ira bio: "Ira keeps a notebook of recipes she never follows and a playlist for every mood. She says yes to adventures, no to alarms, and yes to Kabir."
- Couple line (Pinyon Script): "Two people. One very long celebration."
- Plates (from the creator's kit, extracted at /tmp/kit/kit/): m1-palace-lake-fireworks, m2-gateway, m3-courtyard-pool-retouched, d1-palace-lake-wide-INTERIM, d2-gateway-wide-INTERIM, d3-courtyard-carpet-wide-retouched (PNG + WebP). m1b backup is NOT used.
