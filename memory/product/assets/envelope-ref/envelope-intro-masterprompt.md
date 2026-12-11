# Vihaan & Tara: Envelope & Wax-Seal Intro (Master Prompt)

Paste everything below the line into Emergent. Attach the inspiration reel (pinterest-reel.mp4) if you have it.

---

## Goal

Replace the current cloud intro, and its real-fireworks clip, with an ivory embossed paper envelope sealed with a gold "V & T" wax seal. Use the attached Pinterest reel as inspiration (seconds 0–8 only). The guest taps the seal, golden light glows from behind it, the flaps lift open, and the whole envelope fades and scales away to reveal the palace opening sky. Nothing else on the site changes.

## 1. The look

- **Paper:** warm ivory, real premium paper (not flat CSS), with a fine gold embossed/debossed lace or mandala ornament, soft shadows and depth like the reel.
- **Seal:** a gold wax seal in the exact centre, with an irregular wax edge and a soft sheen. "V & T" on the seal is set in the site's fonts (Cormorant Garamond, with the Pinyon Script "&"), never AI-drawn text.
- **Words:** "Dear Guest" and a small "Tap the seal to open" in Cormorant Garamond, ivory-on-ivory gold tone, readable (contrast at least 4.5:1).
- **Leave out:** people or faces, the couple, the mosque arch, Arabic calligraphy or any religious symbol, the reel's caption, the scratch-to-reveal date.

## 2. The art

- Generate the paper texture, the envelope flap pieces (top, left, right, bottom, with matching seams) and the wax seal (transparent background, blank centre) with an image model through the Emergent Universal Key (fal.ai or Gemini Nano Banana).
- Phone (<700px): WebP, each file 150KB or less, 250KB or less for the whole intro.
- Desktop: 1x/2x via srcset, so the envelope is crisp at 1470×835 @2x and 1920×1080.
- Preload only the intro's images, and only when the intro shows.
- **Fallback:** if images fail, show a plain ivory CSS envelope with a CSS gold seal that still opens and completes the intro.

## 3. The motion (on tap)

1. The tap fires `vt-intro-tap` first, synchronously, so the music starts exactly as now.
2. Golden light blooms from behind the seal, and warm rays spread across the paper.
3. The seal lifts slightly, and the flaps open: a 3D rotateX on the top flap, the side and bottom flaps fold out.
4. The whole envelope fades and scales away, revealing the existing palace opening sky.
5. Then `vt-intro-unlock`, then `vt-intro-done` plus `window.__vtIntroDone`, keeping their current timing relative to the reveal. The site fireworks start only after `vt-intro-done`.

- **Rendering:** CSS transforms and opacity only. No canvas, no video, no new libraries, no long tasks.
- **Reduced motion:** a short crossfade instead of the flap animation.

## 4. Keep exactly as now

- Pre-React static intro (plain HTML/CSS/JS in /public/intro/), with the early decision script in `<head>`.
- **When it shows:** first visit only (`vt-intro-seen` in localStorage, inside try/catch), or when `?intro` is in the link. Blocked storage shows the intro.
- **Return visits:** no intro, zero intro image requests, no scroll lock, no scroll jump.
- **Replay pill:** the footer pill replays via `window.vtReplayIntro()`, as now.
- **Site:** "Dear Guest" always. The site hooks stay: Lenis/ScrollTrigger refresh on unlock, and `#chapter` links landing after unlock.
- **Phones:** after the intro the phone site stays static (zero canvases, zero rAF loops).
- **Desktop fireworks:** `/public/vendor/fireworks.js` (v6) stays byte-identical.
- **Below the opening screen:** don't change anything.
- **Emergent links:** every link stays https://app.emergent.sh/?utm_source=viral_build&utm_medium=organic_viral_build

## 5. Remove

The cloud images (far/near-left/right, and -m versions), the fireworks clips (fireworks(-m).mp4/.webm), fireworks-credits.txt, and any CSS that only served the clouds.

## 6. Check (iPhone 390×844 Safari, Android Chrome, 2x desktop)

- **Look:** closed envelope looks like real embossed paper. The seal and the "V & T" are crisp. A side-by-side with the reel frame is in a /qa/envelope/ gallery.
- **Tap:** the music starts, the glow and the flaps play smoothly, the envelope scales away, and the palace sky is revealed.
- **Phone smoothness:** under 5% of frames over 16.7ms during the open at 4× CPU slowdown.
- **Speed:** on Slow 4G the envelope is visible in 2.0s or less on a phone.
- **Lighthouse mobile, first visit:** LCP under 2.5s, TBT under 200ms, CLS under 0.1 (no worse than now).
- **Other paths:** return visit loads zero intro files. `?intro`, blocked storage, the replay pill, reduced motion and the images-blocked fallback all work.
- **Errors:** no console errors.

Reply with the preview link, the /qa/envelope/ gallery and a phone screen recording of the tap.
