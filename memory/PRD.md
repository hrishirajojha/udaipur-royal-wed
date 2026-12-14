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
- Phone "butter" pass (Dec 2026):
  - Phones and low-end devices get a still page (PhoneInvite) with native scroll, zero canvases and zero rAF loops
  - fal.ai painted sky plates replace the live sky; phones never download GSAP, fireworks or the lantern code
  - Guest dome lantern removed on all devices; desktop unchanged (diff in /qa/butter/desktop-diff)
  - Proof in /qa/butter/
- QA pages: /qa/wedding-v3, /qa/chapters-lvh, /qa/palace-nolanterns, /strip-review#wedding-car-v3

## Backlog
- Phone share card: draw off-screen and show an image, so no canvas is ever mounted
- Phone finale: closing-line contrast on the plate; seam where the plate ends above the footer
- Mini player covers the dhol on phone; reception star grid looks regular
- Real Android and iPhone Safari recordings (user)
- Pass 2 (on hold)

## Round 9 (Dec 2026) — REQ-611..617, JRN-240..242
- Keepsake card: guest greeting hero (page rules), the guest's own wish in Cormorant italic quotes (≤3 lines, auto-shrink), plain-text drawing, detached canvas → <img> on phone, rebuilt from localStorage on reload.
- Desktop henna memory: scroll-tied draw on first visit; `vt-henna-done` flag (try/catch) → finished static henna on later visits; blocked storage falls back silently.
- Chapter quick links: "Jump to" row above event cards + gold footer row (Tenor Sans, dot separators, 3+2 split ≤480px), 44px targets, exact hash landing. Evidence: /qa/round9/.

## Round 10 (Dec 2026) — REQ-618..624, JRN-243/244
- Header: no halo (text-shadow 0 1px 2px only), names clamp(56px,15vw,120px) at 9svh phone / 12svh desktop, Pinyon "&" matched, date pill 20px below (max 92vw). One shared rule block in opening.css for the boot shell and the app.
- New painted sky plates v5 (fal nano-banana-pro/edit): calm indigo title band; bursts in corners/edges; lanterns low. /sky/sky-still-v5.webp (79KB), /sky/sky-desktop-v5.webp; on /strip-review/.
- Footer: dark scrim removed; the phone finale plate is scaled/shifted so the closing line sits on clean sky; two-line "Made with Emergent / Build yours with a simple prompt" link, no divider.
- Open: desktop live fireworks (user's mount options, default titleBottom 0.34) still cross the names in about half of samples.
- Round 10b: desktop opening fireworks: auto engine on a canvas starting 16px below the date pill (minY 0.36, maxY 0.5 of that canvas, top fade) + a full-height tap-only engine (fireworks.js untouched); footer quick links as ivory pills; closing line plum-wine gradient (#3A1F4F→#5A1C38) and plum link, ≥4.5:1 at every glyph pixel; new phone finale plate v5 with a golden lower glow; desktop finale gradient warmed and live lanterns masked out of the footer band.
- Round 10d: phone LCP fix — opening sky plate served as 828w (q70, 38KB) / 1080w (q62, 52KB) srcset with matching preload; local Lighthouse mobile LCP 2252→1952ms.
- Round 10e: audio is mp3 only (single <source type=audio/mpeg>); m4a removed.
- Round 11 (REQ-630..641): one typeface — Cormorant Garamond (300, 300i, 500, 500i, 600i static Latin WOFF2) + a 2.8KB Pinyon '&' subset; Italiana/Tenor/full Pinyon removed; size-adjusted Times fallback; labels 500 uppercase .18em ≥14px; countdown units shortened to mins/secs.
- Round 12 (REQ-642..657): user-supplied cloud + fireworks intro installed byte-for-byte in public/intro/ (first in <body>); first-visit-only via localStorage vt-intro-seen (inline gate before intro.js), ?intro forces it, footer 'Replay the intro' pill; desktop auto fireworks wait for vt-intro-done; Lenis stop/start + hash landing after vt-intro-unlock; tap starts the song.
- Round 12b: intro v2 package installed; head decision script (window.__vtShowIntro) creates the 8 media-scoped cloud preloads only when the intro will show, else html.vt-skip + strip-01 high preloads; cloud <img>/<source> use data-src/data-srcset, copied by the single intro.js top edit (also window.vtReplayIntro); below-fold images (strip 2+, splashes, peacock, pigeons, desktop chapter mount) wait for vt-intro-tap; strip tile 1 low priority while the intro is up.


## Dec 2026 — Intro v3 + Sharp sky
- Intro v3 installed verbatim (first-visit gating, -m clouds on phone, ?intro replay; package replay drops ?guest). Cloud pre-position CSS in index.html removes a 0.26 desktop CLS on hash loads.
- Sharp sky: fireworks engine v6 (sha 50351adf…), full-cover canvases, maxDpr 2, unblurred lanterns at DPR 2, fal ESRGAN 2x desktop sky (srcset 1920w/3840w). Phone unchanged (0 canvas/rAF, no @2x).
- Backlog P0: real firework footage in the intro (stock/fal video, mp4/webm encodes, video layer in #vt-intro, BURST1/BURST2 sync, WebKit tests).

## Dec 2026 — Phase 4: real firework footage in the intro
- No Pexels/Pixabay clip fit the brief. The clips are fal.ai Kling v3 Pro (Universal Key), 9:16 and 16:9, edited so the side pair bursts 0.29–0.33 s after the centre shell. Blacks crushed (background mean ≤0.52/255).
- /intro/fireworks{,-m}.{mp4,webm}: 1.69 MB / 572 KB mp4. The clip loads after all four clouds and never on return visits. If not ready at tap, the canvas fireworks run unchanged.
- The clip is synced with requestVideoFrameCallback, plus timeupdate and a rAF poll as fallbacks. A stall guard parts the clouds at BURST2+0.9 s. The video is lifted to <body> at tap so the screen blend reaches the page.
- QA gallery: /qa/intro-real/. Real-iPhone inline check is still human-only.

## Dec 2026 — Phase 5: envelope + wax seal intro (replaces clouds/fireworks)
- Ivory embossed envelope art (fal Nano Banana Pro, 9:16 and 16:9 4K) cut into 4 flaps with clip-path; gold wax seal (Nano Banana Pro + Bria cutout); "V & T" set in Cormorant/Pinyon.
- Tap: vt-intro-tap, then golden glow and light along the seams, flaps lift (650 ms), envelope fades and grows away (1350 ms). Unlock +1300 ms and done +3700 ms after the envelope starts leaving.
- intro.css/js and the art load only on intro visits (head script). Return visits: 0 intro requests. Inline 280-byte preview envelope for first paint.
- Fallback: CSS ivory envelope and CSS seal. Reduced motion: 0.45 s crossfade.
- Open: early desktop tap (<~2 s after load) can miss the music (player not mounted yet). Full-resolution art takes 2.26 s on phone Slow 4G (preview at 1.71 s).

## Phase 6 mobile fixes (Dec 2026) - commit 7b27d65
- Static phone mode also for touch landscape phones: `(max-width: 699px), (pointer: coarse) and (max-height: 499px)` used in the boot script, the JS (device.js PHONE_MQ), the CSS and the image sources; 768+ tablets unchanged
- Canonical share URL (origin + pathname) on all WhatsApp shares
- Phone art recompressed: images on a full phone scroll 1.92MB, largest 141KB
- Safe-area left/right in landscape; wish label/counter contrast 6.0/5.6:1 plus an '80 characters max' message; venue line 15px; gold focus rings; player before the footer in tab order; compact player below 900px
- GET/HEAD /api/calendar.ics (iOS navigates there; other browsers download a blob); PostHog surveys disabled (loader already deferred to load+idle)
- Envelope 'You are invited' line removed. Evidence: /qa/mobile-fixes/
- Backlog: bottom padding so the corner disc doesn't cover the Share button at 320; 'HOURS' tight in its arch at 320; desktop player tab stop comes late
- Follow-up 76f983c: phone dates pill is now 15px (letter-spacing 0.15em). HOURS gets 5px side room at <=360px. On phones the corner disc fades aside while any button or link passes beneath it (IntersectionObserver).
- Follow-up 2: the disc dodge now checks a grid of points via elementsFromPoint on scroll/resize, so it also catches content mounted later. The phone footer clears the disc at the page end (gap 26/33/15px at 320/390/844x390). Countdown labels on phones are 13px/0.08em, leaving >=4.5px per side of the arch's inner legs at 320-430.
