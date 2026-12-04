# phase-4 journeys

- JRN-280 steps: fresh phone visit, wait for clouds, tap. expected: real gold bursts appear over the clouds; no dark box or grey haze around them.
- JRN-281 steps: tap and record. expected: clouds start drifting on the first real burst (BURST1) and fly apart on the pair (BURST2), within one frame-callback tolerance.
- JRN-282 steps: fresh phone visit, watch network. expected: fireworks-m video requested only after the four -m.webp clouds finished; desktop requests fireworks (webm preferred where supported).
- JRN-283 steps: return visit. expected: zero cloud and zero video requests.
- JRN-284 steps: Slow 4G, tap as soon as the clouds show. expected: clouds appear first; if the clip is not ready, the canvas fireworks run and the intro still completes.
- JRN-285 steps: tap. expected: music starts; scroll unlocks and site fireworks start after vt-intro-done as before; video fades out and #vt-intro is removed.
- JRN-286 steps: on iPhone Safari, tap. expected: video plays inline, not fullscreen (human-required on real device).
- JRN-287 steps: run the intro on phone. expected: no console errors; frame trace smooth (target 60fps).
