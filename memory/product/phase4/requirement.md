# phase-4: Real firework footage in the cloud intro

Goal: replace the intro's drawn shells with real gold firework footage blended over the clouds, keeping the same sequence and timing. Context: /app/memory/product/overview.md; intro behaviour from phase 3.

## Functional requirements
- REQ-720 [always] The system shall use one 3–4s clip: a centre gold/champagne chrysanthemum, then ~0.3s later a matching pair left and right, lower, on a pure black sky.
- REQ-721 [always] The system shall source the clip from Pexels/Pixabay free-licence stock first, recording URL and licence in /public/intro/fireworks-credits.txt.
- REQ-722 [unwanted] If no stock clip fits, then the system shall use a fal.ai-generated clip (Universal Key) with the user's prompt.
- REQ-723 [always] The system shall ship fireworks-m.mp4/.webm (720×1280, ≤900KB mp4) and fireworks.mp4/.webm (1920×1080, ≤2.5MB mp4), no audio, true-black background.
- REQ-724 [always] The system shall place one muted, playsinline, controls-free, poster-free video layer with mix-blend-mode:screen above the clouds and below the words.
- REQ-725 [state] While the viewport is under 700px, the system shall use fireworks-m; otherwise fireworks.
- REQ-726 [event] When all four cloud images have loaded, the system shall start loading the video.
- REQ-727 [state] While the intro is skipped (return visit), the system shall request zero video files.
- REQ-728 [event] When the guest taps and video readyState >= 3, the system shall play the clip from 0 instead of drawing canvas shells.
- REQ-729 [unwanted] If the video is not ready at tap, then the system shall run the current canvas fireworks unchanged.
- REQ-730 [event] When the clip reaches BURST1, the system shall run nudge() and the flash.
- REQ-731 [event] When the clip reaches BURST2, the system shall run part().
- REQ-732 [event] When the clip ends, the system shall fade the video out over 0.4s.
- REQ-733 [always] The system shall fire vt-intro-tap (music) first, keep vt-intro-unlock/vt-intro-done timing relative to part(), and leave clouds, words, return-visit logic and everything outside the intro unchanged.

## Quality requirements
Q-720  Tag: Intro.Realism
       Scale: judgement of stills (sharp sparks, no smear, not orange/multicolour)
       Meter: orchestrator review of stills + human
       Must: looks like real footage   Plan: indistinguishable from real footage
Q-721  Tag: Intro.Blend
       Scale: mean RGB of clip background
       Meter: ffmpeg frame sampling
       Must: <=2/255   Plan: 0
Q-722  Tag: Load.Clouds
       Scale: ms to 90% clouds visible, phone Slow 4G
       Meter: Playwright ×3
       Must: no worse than phase 3 (~1.95s)   Plan: same
Q-723  Tag: Device.RealPhone
       Scale: inline play on iPhone, no dark box
       Meter: human
       Must: pass   Plan: pass
