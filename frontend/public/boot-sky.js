// Opening sky bootstrap: starts the reference lantern swarms and the supplied fireworks engine on the static
// canvases in index.html before the React bundle arrives. React adopts everything through window.__bootSky.
(function () {
  var reduce = function () { return window.matchMedia("(prefers-reduced-motion: reduce)").matches; };

  // Reference lantern sprite, copied from the approved opening-sky reference.
  function lanternSprite(w) {
    var h = Math.round(w * 1.3), c = document.createElement("canvas"); c.width = w * 2; c.height = h * 2; var g = c.getContext("2d");
    var cx = w, cy = h * 1.05;
    var glow = g.createRadialGradient(cx, cy, 0, cx, cy, w); glow.addColorStop(0, "rgba(255,180,80,.55)"); glow.addColorStop(1, "rgba(255,120,60,0)");
    g.fillStyle = glow; g.fillRect(0, 0, c.width, c.height);
    var bx = w * 0.5, by = h * 0.55, bw = w, bh = h;
    var body = g.createRadialGradient(cx, by + bh * 0.6, 2, cx, by + bh * 0.55, bw * 0.75);
    body.addColorStop(0, "#fff1c4"); body.addColorStop(0.35, "#ffb347"); body.addColorStop(0.8, "#e0603a"); body.addColorStop(1, "#a8324a");
    g.fillStyle = body; g.beginPath();
    g.moveTo(bx + bw * 0.18, by); g.lineTo(bx + bw * 0.82, by); g.quadraticCurveTo(bx + bw * 1.02, by + bh * 0.55, bx + bw * 0.86, by + bh);
    g.lineTo(bx + bw * 0.14, by + bh); g.quadraticCurveTo(bx - bw * 0.02, by + bh * 0.55, bx + bw * 0.18, by); g.fill();
    g.strokeStyle = "rgba(150,60,30,.25)"; g.lineWidth = Math.max(1, w / 30);
    for (var i = 1; i < 4; i++) { var x = bx + bw * (0.2 + i * 0.15); g.beginPath(); g.moveTo(x, by + 2); g.lineTo(x + (i - 2) * bw * 0.04, by + bh - 2); g.stroke(); }
    g.fillStyle = "#d9a441"; g.fillRect(bx + bw * 0.2, by - bh * 0.05, bw * 0.6, bh * 0.07);
    return c;
  }

  // groups: [{ n, minW, maxW, speed }]; only the far swarm remains (behind the rising palace).
  function swarm(canvas, groups, blur, maxDpr) {
    var still = reduce();
    var ctx = canvas.getContext("2d"), W = 0, H = 0, dpr = 1;
    var size = function () { dpr = Math.min(devicePixelRatio || 1, maxDpr); W = canvas.clientWidth; H = canvas.clientHeight; canvas.width = W * dpr; canvas.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); };
    var ro = new ResizeObserver(size); ro.observe(canvas); size();
    var L = [];
    groups.forEach(function (gr) {
      for (var i = 0; i < gr.n; i++) { var w = Math.round(gr.minW + Math.pow(Math.random(), 1.6) * (gr.maxW - gr.minW));
        L.push({ w: w, spr: lanternSprite(Math.max(8, w)), x: Math.random(), y: Math.random() * 1.1, v: (0.6 + Math.random() * 0.8) * gr.speed * (0.5 + w / gr.maxW), ph: Math.random() * 6.3, a: 0.55 + Math.random() * 0.45 }); }
    });
    L.sort(function (a, b) { return a.w - b.w; });
    if (blur) canvas.style.filter = "blur(" + blur + "px)";
    var raf = 0, ext = false;
    function frame(t) { raf = requestAnimationFrame(frame); draw(t); }
    function draw(t) { ctx.clearRect(0, 0, W, H);
      if (!B.firstMove) B.firstMove = Math.round(performance.now());
      for (var k = 0; k < L.length; k++) { var o = L[k]; if (!still) { o.y -= o.v / H; if (o.y < -0.15) { o.y = 1.1; o.x = Math.random(); } }
        var fl = 0.85 + 0.15 * Math.sin(t / 180 + o.ph * 5), sx = Math.sin(t / 1600 + o.ph) * 8;
        ctx.globalAlpha = o.a * fl; var ww = o.spr.width / 2 * (o.w / Math.max(8, o.w));
        ctx.drawImage(o.spr, o.x * W + sx - ww, o.y * H, ww * 2, o.spr.height / o.spr.width * ww * 2); }
    }
    var play = function () { if (!raf && !ext) raf = requestAnimationFrame(frame); };
    var pause = function () { cancelAnimationFrame(raf); raf = 0; ctx.clearRect(0, 0, W, H); };
    play();
    // React's shared scheduler takes over the drawing after handover (drive + tick).
    return { play: play, pause: pause, tick: draw, clear: function () { ctx.clearRect(0, 0, W, H); }, drive: function () { ext = true; cancelAnimationFrame(raf); raf = 0; }, count: function () { return L.length; }, setCount: function (k) { L.length = Math.min(L.length, k); } };
  }

  var hero = document.getElementById("boot-sky");
  var B = (window.__bootSky = { fwMinY: 0.14, fwMaxY: 0.48, liteFw: { maxParticles: 600, trailScale: 0.7, maxDpr: 1, smoke: false, glow: false, interval: [1300, 2600], openingSalvo: 2 }, hero: hero, lanternSprite: lanternSprite, engine: null, swarms: [], firstMove: 0, firstRocket: 0, onTap: null, firstTapDone: false, gyro: null, visible: true, opacity: 1, react: false });
  if (!hero) return;
  var stack = hero.parentNode;

  // One switch for the sky stack: opacity, then visibility + pause/play of the swarms and the fireworks engine.
  B.setSky = function (o) {
    if (o === B.opacity) return;
    B.opacity = o;
    stack.style.opacity = o.toFixed(3);
    var vis = o > 0.001;
    if (vis === B.visible) return;
    B.visible = vis;
    stack.style.visibility = vis ? "" : "hidden";
    hero.dataset.running = vis ? "1" : "0";
    B.swarms.forEach(function (sw) { vis ? sw.play() : sw.pause(); });
    if (B.engine) vis ? B.engine.play() : B.engine.pause();
    if (B.onVisible) B.onVisible(vis);
    window.dispatchEvent(new CustomEvent("skyvisible", { detail: vis }));
  };

  // Before React: the static shell scrolls natively; keep names, cue and sky fade in step with it.
  var names = document.getElementById("boot-names"), cue = document.getElementById("boot-cue");
  function onScroll() {
    if (B.react) return window.removeEventListener("scroll", onScroll);
    var y = window.scrollY, sh = window.__shell;
    if (names) names.style.transform = "translate3d(0," + (-0.7 * y).toFixed(1) + "px,0)";
    if (cue && y > 2) cue.classList.add("is-gone");
    if (sh) B.setSky(Math.min(1, Math.max(0, 1 - (y - sh.skyFade) / sh.vh)));
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // Until React takes over, the first tap gets its shutter flash and the motion-permission request here.
  function bootFirstTap() {
    if (B.firstTapDone) return;
    B.firstTapDone = true;
    if (!reduce()) { var d = document.createElement("div"); d.className = "shutter-flash"; d.setAttribute("aria-hidden", "true"); document.body.appendChild(d); setTimeout(function () { d.remove(); }, 220); }
    var D = window.DeviceOrientationEvent;
    if (D && typeof D.requestPermission === "function" && !reduce()) B.gyro = D.requestPermission().catch(function () { return "denied"; });
  }

  var cv = hero.querySelectorAll("canvas");
  var nav = navigator, conn = nav.connection || {};
  // Lite mode (REQ-462): phone width, low memory, few cores or Save-Data.
  B.lite = matchMedia("(max-width: 699px), (pointer: coarse) and (max-height: 499px)").matches || (nav.deviceMemory && nav.deviceMemory <= 4) || (nav.hardwareConcurrency && nav.hardwareConcurrency <= 4) || !!conn.saveData;
  document.documentElement.classList.toggle("is-lite", !!B.lite);
  // Lanterns and fireworks start right after the first frame is painted, so the static first screen paints without waiting on them.
  function go() {
  var far = { n: B.lite ? 16 : 60, minW: 6, maxW: 22, speed: 0.35 };
  B.farN = far.n;
  if (B.lite) {
    B.swarms = [swarm(cv[0], [far], 0, 1)];
  } else B.swarms = [swarm(cv[0], [far], 0, 2)];
  if (!B.visible) B.swarms.forEach(function (sw) { sw.pause(); });

  function mountFireworks() {
    if (B.engine || !window.RoyalFireworks) return;
    var onTap = function (e) {
      hero.dataset.taps = String(Number(hero.dataset.taps || 0) + 1);
      (B.onTap || bootFirstTap)(e);
    };
    // Two instances of the same engine on full-cover canvases: automatic bursts (kept below the title by the engine), guest taps.
    var RF = window.RoyalFireworks, lite = B.lite ? B.liteFw : {};
    // The automatic bursts wait for the cloud intro: mounted paused (its opening salvo moves to the intro's end).
    var auto = RF.mount(cv[1], Object.assign({ interactive: false, minY: B.fwMinY, maxY: B.fwMaxY, titleBottom: 0.34, maxDpr: 2 }, lite, { openingSalvo: 0 }));
    auto.pause();
    var tap = RF.mount(cv[2], Object.assign({ smoke: false, maxDpr: 2 }, lite, { autoplay: false, tapTarget: hero, onTap: onTap }));
    tap.play();
    B.introDone = !!window.__vtIntroDone || !document.getElementById("vt-intro");
    B.engine = { auto: auto, tap: tap, launch: tap.launch, salvo: auto.salvo,
      play: function () { if (B.introDone) auto.play(); tap.play(); }, pause: function () { auto.pause(); tap.pause(); },
      destroy: function () { auto.destroy(); tap.destroy(); } };
    var start = function () {
      B.introDone = true;
      if (!B.visible) return;
      auto.play();
      setTimeout(function () { auto.salvo(3); }, 150);
    };
    if (B.introDone) start(); else window.addEventListener("vt-intro-done", start, { once: true });
    B.fwMounted = Math.round(performance.now());
    if (!B.visible) B.engine.pause();
    // First rocket = first frame the fireworks canvas has anything drawn on it.
    var probe = document.createElement("canvas"); probe.width = 16; probe.height = 16;
    var pg = probe.getContext("2d", { willReadFrequently: true });
    (function look() {
      pg.clearRect(0, 0, 16, 16); pg.drawImage(cv[1], 0, 0, 16, 16);
      var d = pg.getImageData(0, 0, 16, 16).data, s = 0;
      for (var i = 3; i < d.length; i += 4) s += d[i];
      if (s > 0) B.firstRocket = Math.round(performance.now()); else if (performance.now() - B.fwMounted < 8000) requestAnimationFrame(look);
    })();
  }
  if (window.RoyalFireworks) mountFireworks();
  else { var s = document.getElementById("fw-script"); if (s) s.addEventListener("load", mountFireworks); }
  }
  requestAnimationFrame(function () { setTimeout(go, 0); });
})();
