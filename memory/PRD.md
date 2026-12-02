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
- Strip art: the Nano Banana Pro one-shot (2048x8256 → 1792x7224, 6 tiles) is published at /strip-review/. It is AWAITING USER APPROVAL and not wired in.

## Measured
- Production build, first screen at 390x844, 4G throttling, CPU 4x: 1.48 s median.
- Scroll fps: phone 59.9 median.
- Phone particle peak: 95.
- Teal seam delta: 0.
- Liveliness: 0 static points.

## Backlog
- P0: apply the user's notes on the strip, wire it into /strip/ and delete the placeholder. Then re-anchor CONFIG.strip.art and the pacing, re-render og-image, redo QA screenshots.
- P1: Stage B event worlds (not started), Stage C.
- P2: Stage D (meet the couple, venue map, wish lantern). The gallery is dropped.
