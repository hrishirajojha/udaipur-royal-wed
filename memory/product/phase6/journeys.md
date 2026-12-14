# phase-6 journeys

- JRN-320 steps: hold a phone sideways (844×390, touch) and scroll the whole invitation. expected: phone static layout, 0 canvases, no rAF loops, smooth scroll.
- JRN-321 steps: open /?guest=Priya#sangeet, tap each WhatsApp/share button. expected: shared text/link contains the plain site link, no "guest=" and no "#".
- JRN-322 steps: scroll the full page on a 390px phone. expected: no image >200KB, total images <=2.0MB, images look the same as before.
- JRN-323 steps: type 80 characters in the wish box. expected: counter readable (contrast >=4.5:1), "80 characters max" shown, no more input accepted.
- JRN-324 steps: Tab through the page with a keyboard. expected: gold focus ring visible; player reached before the footer.
- JRN-325 steps: open on a 768×1024 tablet. expected: compact player pill, opening sky not covered.
- JRN-326 steps: on an iPhone, tap Save the dates. expected: calendar file opens from a URL with content-type text/calendar (real iPhone: human).
- JRN-327 steps: open on 320px. expected: dates line >=15px, no overflow or clipping.
- JRN-328 steps: fresh visit. expected: envelope shows "Dear Guest" and the tap prompt, no "YOU ARE INVITED".
- JRN-329 steps: desktop 1470×835. expected: unchanged desktop journey and fireworks.
