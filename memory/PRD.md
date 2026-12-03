# Vihaan & Tara: Royal Wedding Invitation (PRD)

## Original problem
A cinematic royal wedding invitation (12–14 Feb 2027, Udaipur). It opens on a sky with fireworks (v5 engine, byte-identical) and a palace-strip journey, then moves through chapter scenes (Haldi, Mehendi, Sangeet, Baraat & Wedding, Reception) to Finale v3 (wish lantern), with a Now Playing music player and OG/social previews. Pass 2 is on hold.

## Architecture
- React (CRA) frontend with a static boot shell in public/index.html (boot-sky.js), which React adopts. Scrolling uses GSAP ScrollTrigger. A shared canvas scheduler is exposed as window.__invite.loops().
- FastAPI backend retained (/api). PostHog analytics run deferred, with session recording disabled.

## Implemented
- Opening sky, v5 fireworks, teal-seam fix (indigo body, explicit section backgrounds)
- Rename, Now Playing player, Finale v3, Wedding v2 (dhol, trumpet, pigeons)
- Phone scroll stability: fixed-height tracks; scroll CLS about 0.01
- Dec 2026:
  - Load-time handoff: cold 6x CPU / slow 4G, 5 production runs at CLS 0.0012 and 5 preview runs at CLS 0.0009
  - Wedding car v3 asset: full tyres, 8% padding, baked contact shadow, CSS shadow removed
  - Chapters at 100lvh (100vh fallback) with a 15vh background bleed; no teal gaps
  - Palace journey lanterns removed. Kept: far sky lanterns, finale lanterns and the CSS/DOM guest lantern. Phone fairy lights static; phone palace runs 1 loop
  - Production Lighthouse median: score 99, LCP 1952ms, TBT 74ms, CLS 0. PostHog $pageview confirmed; no recorder in production
- Polish pass (Dec 2026), screenshots in /qa/polish/:
  - Reception-to-finale join blended
  - Countdown labels clear their arches by at least 4px
  - Phone Mehendi has no dead space at the end
  - Reception meta line breaks cleanly; rising lanterns stay out of the text band
  - Unused lantern CSS removed
- Wedding v4 (Dec 2026):
  - New fal.ai car (complete windscreen frame, round tyres; passed all checks)
  - Painted crimson-and-gold aisle runner with 15vh bleed
  - Petal heaps and contact shadows that ride with the car
  - QA at /qa/wedding-v4/
- QA pages: /qa/wedding-v3, /qa/chapters-lvh, /qa/palace-nolanterns, /strip-review#wedding-car-v3

## Backlog
- Pass 2 (on hold)
