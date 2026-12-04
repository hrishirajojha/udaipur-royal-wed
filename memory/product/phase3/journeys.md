# phase-3 journeys

- JRN-260 steps: on a 390px phone, open the site fresh. expected: intro shows "Dear Guest" clouds; only far-left-m, far-right-m, near-left-m, near-right-m .webp are requested from /intro/.
- JRN-261 steps: tap the intro, then reload. expected: no intro, zero /intro/*.webp requests, page not locked, no auto scroll.
- JRN-262 steps: open /?intro (and /?intro&guest=Priya). expected: intro shows again and clouds load.
- JRN-263 steps: open with storage blocked. expected: intro shows, no console errors.
- JRN-264 steps: tap the intro. expected: music player shows "Pause"; page scroll unlocks; site fireworks start only after vt-intro-done.
- JRN-265 steps: on a 2x desktop at 1470×835 and 1920×1080, after the intro, watch fireworks for 30s, pause between bursts. expected: no grey haze or streak lines; canvas has (near) zero leftover pixels.
- JRN-266 steps: watch bursts on 2x desktop. expected: no burst cut off by a straight horizontal edge; .sky-fw canvas width = CSS width ×2; lantern canvas computed filter none.
- JRN-267 steps: inspect the opening sky image on 2x desktop and on phone. expected: desktop currentSrc is sky-desktop-v5@2x.webp; phone never requests it.
- JRN-268 steps: on phone after the intro, scroll the page. expected: zero canvases, zero rAF loops, no console errors.
