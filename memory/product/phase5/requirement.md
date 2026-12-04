# phase-5: Envelope & wax-seal intro (replaces the cloud intro)

Goal: replace the cloud + fireworks-video intro with an ivory embossed envelope sealed with a gold "V & T" wax seal, inspired by the Pinterest reel at /app/memory/product/assets/envelope-ref/pinterest-reel.mp4 (seconds 0–8 only). Everything else about the intro contract stays. Context: /app/memory/product/overview.md.

User choices: ivory paper with gold emboss (like the reel); gold wax seal with "V & T"; NO fireworks clip, only a golden light glow; flaps open, then the whole envelope fades and scales away; everything else unchanged.
Excluded from the reel: people/couple, mosque/arch, Arabic calligraphy, the reel's on-phone caption, scratch-to-reveal date.

## Functional requirements
- REQ-800 [always] The system shall remove the cloud intro images, the cloud animation and the intro fireworks clips from the intro.
- REQ-801 [event] When a first-time visitor opens the site, the system shall show a full-screen ivory paper envelope with gold embossed ornament and a gold "V & T" wax seal in the centre.
- REQ-802 [always] The system shall show "Dear Guest" and a tap prompt on the envelope.
- REQ-803 [event] When the guest taps, the system shall fire vt-intro-tap before anything else (music starts).
- REQ-804 [event] When the guest taps, the system shall glow golden light from behind the seal.
- REQ-805 [event] When the glow peaks, the system shall lift the envelope flaps open.
- REQ-806 [event] When the flaps are open, the system shall fade and scale the whole envelope away to reveal the palace opening sky.
- REQ-807 [event] When the envelope is gone, the system shall emit vt-intro-unlock, then vt-intro-done, and set window.__vtIntroDone.
- REQ-808 [state] While the intro has not finished, the system shall not start the site fireworks.
- REQ-809 [state] While vt-intro-seen is stored, the system shall skip the intro with zero intro asset requests, no scroll lock and no scroll jump.
- REQ-810 [optional] Where ?intro is in the URL, the system shall show the intro.
- REQ-811 [unwanted] If localStorage is blocked, then the system shall show the intro without errors.
- REQ-812 [event] When the footer replay pill is tapped, the system shall replay the intro via window.vtReplayIntro() (current behaviour, goes to /?intro).
- REQ-813 [state] While prefers-reduced-motion is set, the system shall replace the open animation with a short crossfade.
- REQ-814 [always] The system shall keep the phone site after the intro static (zero canvases, zero rAF loops).
- REQ-815 [unwanted] If an intro image fails to load, then the system shall still show a tappable envelope (CSS ivory fallback) that completes the intro.

## Quality requirements
Q-800  Tag: Intro.Look
       Scale: judgement vs reel frames (embossed ivory paper, crisp gold seal, readable monogram)
       Meter: orchestrator review of screenshots + human
       Must: looks like premium paper, not flat CSS   Plan: matches the reel's richness
Q-801  Tag: Intro.FirstPaint
       Scale: ms to envelope visible, phone Slow 4G
       Meter: Playwright ×3
       Must: <=2.0s   Plan: <=1.5s
Q-802  Tag: Load.LCP
       Scale: Lighthouse mobile first visit ms
       Meter: Lighthouse ×3
       Must: no worse than current 2.55–2.70s   Plan: <2.5s
Q-803  Tag: Intro.Smooth
       Scale: % frames >16.7ms during the open animation, phone 4x CPU
       Meter: Playwright frame trace
       Must: <10%   Plan: <5%
Q-804  Tag: Device.RealPhone
       Scale: pass/fail on real iPhone Safari and Android
       Meter: human
       Must: pass   Plan: pass
