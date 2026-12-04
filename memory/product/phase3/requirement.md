# phase-3: Intro v3 package + sharp, clean desktop opening screen

Goal: install the user's intro v3 package as supplied (lighter phone clouds + package first-visit logic), and make the desktop opening sky sharp and haze-free on Retina. See /app/memory/product/overview.md for product context.

## Functional requirements
- REQ-700 [always] The system shall serve the intro files (/public/intro/*) byte-identical to the user's vihaan-tara-intro (2).zip package.
- REQ-701 [event] When a phone visitor (<700px) opens the site for the first time, the system shall request only the four -m.webp cloud images.
- REQ-702 [event] When a visitor who already tapped the intro reloads, the system shall request zero /intro/*.webp files.
- REQ-703 [unwanted] If storage is blocked, then the system shall show the intro.
- REQ-704 [event] When the guest taps the intro, the system shall start the Kabira music.
- REQ-705 [state] While the intro has not emitted vt-intro-done, the system shall not start the site fireworks.
- REQ-706 [always] The system shall load /vendor/fireworks.js byte-identical to user-supplied v6 (sha256 50351adf…cbec).
- REQ-707 [always] The system shall size every desktop opening-sky canvas to the full opening sky.
- REQ-708 [always] The system shall render the desktop auto/tap fireworks canvases at min(devicePixelRatio,2).
- REQ-709 [always] The system shall render the lantern canvas with no CSS filter at min(devicePixelRatio,2).
- REQ-710 [state] While on a 2x desktop, the system shall show sky-desktop-v5@2x.webp.
- REQ-711 [state] While on a phone, the system shall not request sky-desktop-v5@2x.webp.
- REQ-712 [always] The system shall keep phone static mode with zero canvases after the intro.

## Quality requirements
Q-700  Tag: Sky.Cleanliness
       Scale: fraction of sky-fw canvas pixels with alpha>0 when paused between bursts after 30s
       Meter: Playwright pixel read, 2 viewports
       Must: <1%   Plan: 0%
Q-701  Tag: Load.LCP
       Scale: ms, Lighthouse mobile first visit
       Meter: Lighthouse ×3
       Must: <2.5s (currently 2.55–2.70s, known miss)   Plan: <2.2s
Q-702  Tag: Device.RealPhone
       Scale: pass/fail
       Meter: human (real iPhone Safari, Android)
       Must: pass   Plan: pass
