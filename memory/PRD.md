# PRD: Kabir & Ira royal wedding invitation

## Problem statement
A cinematic single-page wedding invitation (frontend-only React, FARM template), built in phases. Specs: /app/memory/product/overview.md, phase1/requirement.md, phase1/journeys.md.

## Architecture
- React SPA at /app/frontend. The backend is the untouched template; /api/openapi.json stays reachable.
- Journey: one painted strip of tiles, native scroll smoothed by Lenis, one rAF loop (useJourney) driving parallax, canvases, rangoli/monogram and sound zones.
- CONFIG at the top of src/pages/Invite.jsx. CONFIG.strip holds base path (one-path switch), tile count/size/per-tile heights, positions in tile units, offsets and art-pixel anchors.
- Offline asset scripts are in /app/strip_gen (fal via Emergent Universal Key). QA scripts are in /app/qa_tools.

## Implemented
- v1 (done earlier, then retired): 3-plate pinned journey.
- 2026-12, Phase 1 v2 (1B):
  - Painted-strip scroll system on a procedural placeholder (/strip-placeholder/).
  - Lantern layers 14/12/8, phone 60%.
  - Guest lantern.
  - Names at 0.7.
  - Sky multiply.
  - Grain.
  - Peony fireworks.
  - Carpet monogram.
  - Skip intro.
  - Reduced motion.
  - Test hooks.
- 2026-12, Stage A (placeholder anchors):
  - Toran, fairy lights, parakeets, glints, gold dust.
  - Tap-sky fireworks.
  - Peacock (head follow, gyro, tail fan).
  - Fountain droplets, ripples and pool petals.
  - Rangoli.
  - Petal rain.
  - Cursor glow and trail.
  - Particle cap.
  - Synthesised ambient sound zones with toggle.
  - Pause when hidden.
  - Fold-ins: countdown, .ics, WhatsApp share, OG/Twitter meta, self-hosted fonts.
- 2026-12, strip art: the Nano Banana Pro seed 3101 is LIVE at /strip/ (6 tiles, last one 504 high, lossless teal). Seed 3102 is the ALTERNATE on /strip-review/. The placeholder is deleted. Art anchors are re-measured on the real painting, and og-image is re-rendered.

## Measured
- Production build, first screen at 390x844, 4G throttling, CPU 4x: 1.48 s median.
- Scroll fps: phone 59.9 median.
- Phone particle peak: 100 (cap 100).
- Teal seam delta: 0.
- Liveliness: 0 static points.

## Backlog
- P0: independent Stage A test on the real art.
- P1: Stage B event worlds (not started), Stage C.
- P2: Stage D (meet the couple, venue map, wish lantern). The gallery is dropped.

## Opening v5 (Dec 2026)
- Gate, toran and scroll lock removed; the page scrolls straight away. Painted dusk sky plate (desktop 1920x1200, phone 1080x1920 WebP) with far and near lantern swarms, the user's fireworks engine and the names, date, greeting and scroll cue. A static boot frame in index.html means the first frame is never blank.
- fireworks.js shipped byte-for-byte (sha256 51c82e83...981de8) and mounted with autoplay, openingSalvo 5, tapTarget hero and onTap firstTapShutterOnce. The first tap gives a flash, a click (sound on) and the gyro permission request. The share card also gets the shutter. Burst sounds play only with sound on.
- One reference lantern sprite everywhere (guest lantern, strip lanterns, chapters, finale, share card). Auto-quality is exposed at window.__invite.quality().
- Carry-overs: Reception palace now has a soft oval mask, its lake edge and backdrop panel seams are blended, and each part of the chapter when-line stays unbroken.
- QA gallery: /qa/opening/index.html
- Backlog: Pass 2 (on hold), noscript text styling, throttle the burst-sound detector in reduced quality.
- Opening v5 fixes:
  - /boot-sky.js plus the static sky canvases in index.html start the lanterns and fireworks before the React bundle; React adopts them via window.__bootSky.
  - Production timings (390x844, 9 Mbps / 170 ms / CPU 4x, median of 3): first lantern frame 0.64 s, first rocket 1.21 s.
  - Guest name has a maroon outline; Reception palace has a narrower oval; burst-sound detector runs only with sound on; motion permission is requested from the first-tap handler only; noscript text is ivory.

## Dec 2026 — Teal stripe, Now Playing, Finale v3, Wedding v2, perf pass
- Teal stripe fix: html/body #0B1230, every section has its own background, .sky-stack is oversized by 16px, Lenis is off on touch and kept on desktop. Real compositor frames show no top-edge stripe (/qa/opening-v7/).
- Now Playing player: Kabira (Encore) on one preload="none" <audio>, timer fades (skipped on iOS), Media Session, corner vinyl, "Play the song?" chip. The old SoundToggle and ambient synth are removed; effects play at 40% only while the song plays (/qa/player/).
- Finale v3: an exact scoped port of assets/finale-ref (arch card, garland, glints, foil names, sheen button, sky). The closing sits inside the finale. Lanterns run on the shared scheduler; fireworks use the reference options with interactive:false. Our wish logic, share card and chip are kept (/qa/finale-v3/).
- Baraat & Wedding v2: the car always fits (56vh desktop / 46vh cap phone) with a contact shadow. A painted dhol and trumpet (fal, birefnet cut; phone files with the blur baked in) and a desktop pigeon sprite (CSS steps) were added, and the canopy now fades at its bottom edge (/qa/wedding-v2/).
- Perf (production build, Lighthouse mobile median of 3): score 89, LCP 1.95s, TBT 375ms (target <300 missed, caused by the platform's PostHog scripts; 3ms with them blocked), CLS 0, first load 910KB, phone max 2 loops / 2 canvases (/qa/perf/).
- Backlog: decide whether the platform analytics stays in production (it's the only TBT blocker); real-iPhone checks for audio (silent switch, lock screen); Pass 2 is still on hold.
