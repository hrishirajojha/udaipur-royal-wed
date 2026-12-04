# phase-5 journeys

superseded: [JRN-260, JRN-280, JRN-281, JRN-282, JRN-284] (cloud images and fireworks clip removed; their load/sync assertions no longer apply)

- JRN-300 steps: open the site fresh on a 390px phone. expected: ivory embossed envelope with gold "V & T" wax seal, "Dear Guest" and a tap prompt; no clouds; no /intro/*.webp cloud or fireworks video requests.
- JRN-301 steps: tap the seal. expected: music player shows Pause; golden light glows from behind the seal; flaps open; the envelope fades and scales away to the palace sky.
- JRN-302 steps: after the envelope is gone. expected: scroll unlocks; window.__vtIntroDone true; desktop site fireworks start only after vt-intro-done; #vt-intro removed from the DOM.
- JRN-303 steps: reload after tapping. expected: no envelope, zero intro asset requests, no scroll lock or jump.
- JRN-304 steps: open /?intro, and with storage blocked. expected: envelope shows both times, no console errors.
- JRN-305 steps: tap the footer replay pill. expected: envelope shows again.
- JRN-306 steps: with reduced motion, tap. expected: short crossfade instead of the flap animation; intro completes.
- JRN-307 steps: on desktop 1470×835 @2x and 1920×1080. expected: envelope fills the screen, paper and seal crisp (no visible upscaling blur), monogram centred.
- JRN-308 steps: phone after the intro, scroll. expected: zero canvases, zero rAF loops, 0 console errors.
- JRN-309 steps: block intro images, open fresh. expected: plain ivory envelope with seal still tappable; intro completes.
