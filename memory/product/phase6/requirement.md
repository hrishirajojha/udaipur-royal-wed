# phase-6: Mobile optimisation (from the mobile audit)

Goal: fix the mobile audit findings that matter for guests on phones, without changing the look. Audit evidence: /qa/mobile-audit/. Context: /app/memory/product/overview.md. Also verifies the phase-5 envelope intro (see phase5 docs).

Decisions (orchestrator best judgement, user asked to proceed):
- Fix: sideways phones, WhatsApp share link, lighter phone images, notch-safe sideways layout, wish-counter/label contrast, dates line size, keyboard focus ring + player tab order, compact player on tablets, iPhone calendar opening, analytics load timing (only if it's the app's own loader).
- Not doing: Directions/map button (venue is fictional; new feature), dropping font weights (changes the approved typography).
- Envelope: remove the unrequested "YOU ARE INVITED" line (not in the master prompt).

## Functional requirements
- REQ-900 [state] While the device is a touch phone (coarse pointer and shorter side < 500px), the system shall use phone static mode in any orientation.
- REQ-901 [event] When a guest taps a WhatsApp or share button, the system shall share the invitation link without ?guest= and without a #section.
- REQ-902 [always] The system shall serve phone images with no single image over 200KB, and a full phone scroll at no more than 2.0MB of images.
- REQ-903 [state] While a notched phone is in landscape, the system shall keep text and the player inside the left/right safe areas.
- REQ-904 [always] The system shall show the wish counter and "Your wish" label at contrast >= 4.5:1.
- REQ-905 [event] When a wish reaches 80 characters, the system shall show "80 characters max".
- REQ-906 [always] The system shall render the dates/venue line at >= 15px without breaking layout at 320px.
- REQ-907 [always] The system shall show a visible gold focus ring on the wish box and buttons for keyboard focus.
- REQ-908 [always] The system shall place the music player earlier in the tab order than the footer.
- REQ-909 [state] While the viewport is under 900px wide, the system shall use the compact player pill.
- REQ-910 [event] When an iPhone guest taps "Save the dates", the system shall open the calendar file served as text/calendar from a URL.
- REQ-911 [unwanted] If the calendar URL fails, then the system shall fall back to the current download.
- REQ-912 [always] The system shall not show "YOU ARE INVITED" on the envelope.

## Quality requirements
Q-900  Tag: Phone.Landscape.Smooth
       Scale: % frames >16.7ms, 844×390 full scroll, 4× CPU
       Meter: Playwright frame trace ×1
       Must: <10%   Plan: <5%
Q-901  Tag: Load.LCP
       Scale: Lighthouse mobile first visit ms
       Meter: Lighthouse ×3
       Must: <2.5s   Plan: <2.2s
Q-902  Tag: Image.Quality
       Scale: visible banding/blur vs original, side-by-side
       Meter: orchestrator review of comparisons
       Must: no visible difference at phone size   Plan: same
Q-903  Tag: Device.RealPhone
       Scale: pass/fail (calendar on iPhone, notch, address bar)
       Meter: human
       Must: pass   Plan: pass
