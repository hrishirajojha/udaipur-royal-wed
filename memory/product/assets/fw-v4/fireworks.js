/* Royal Fireworks v4: realistic canvas fireworks (no dependencies).
   Usage:
     const fw = RoyalFireworks.mount(canvasElement, { autoplay: true });
     fw.launch(xFraction, yFraction); fw.salvo(n); fw.pause(); fw.play(); fw.destroy();
   Options (all optional):
     autoplay, interval:[min,max] ms, openingSalvo, interactive, tapTarget, onTap(e),
     maxDpr (1.5), maxParticles (0 = auto), trailScale (1 = full streaks), smoke (true),
     minY/maxY/titleBottom (auto-launch height band, keeps clear of a title at top centre).
   Phone lite mode: { maxParticles: 450, trailScale: 0.6, maxDpr: 1, smoke: false, glow: false, interval: [1800, 3200], openingSalvo: 2 }
   The canvas must fill its container (position absolute/fixed). Transparent, so a sky can sit underneath.
   A smoke canvas is inserted just behind it automatically. */
(function (root) {
  'use strict';

  // realistic pyrotechnic colours (strontium red, sodium gold, barium green, copper blue, magnesium white...)
  const COL = {
    gold:   [255, 196, 96],
    red:    [255, 64, 48],
    green:  [96, 255, 128],
    blue:   [96, 150, 255],
    white:  [255, 250, 240],
    magenta:[255, 70, 190],
    orange: [255, 140, 40],
    violet: [190, 110, 255],
    teal:   [80, 240, 220],
  };
  const EMBER = [255, 110, 40];
  const PAIRS = [['gold','red'],['red','gold'],['green','gold'],['blue','white'],['magenta','gold'],
                 ['white','red'],['violet','gold'],['teal','white'],['orange','green'],['gold','gold']];
  const SHELLS = ['peony','peony','chrysanthemum','chrysanthemum','willow','strobe','ring','pistil'];

  const R = (a, b) => a + Math.random() * (b - a);
  const pick = (a) => a[(Math.random() * a.length) | 0];
  const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

  function mount(canvas, o) {
    o = Object.assign({ autoplay: true, interval: [800, 1700], openingSalvo: 4, interactive: true, maxDpr: 1.5,
      maxParticles: 0, trailScale: 1, smoke: true, glow: true, minY: 0.18, maxY: 0.46, titleBottom: 0.34 }, o || {});
    const ctx = canvas.getContext('2d');
    const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

    // smoke layer behind the sparks
    let sc = null, sctx = null;
    if (o.smoke) {
      sc = document.createElement('canvas');
      const cs = getComputedStyle(canvas);
      sc.style.cssText = 'position:' + (cs.position === 'static' ? 'absolute' : cs.position) +
        ';inset:0;width:100%;height:100%;pointer-events:none;' + (cs.zIndex !== 'auto' ? 'z-index:' + cs.zIndex : '');
      sc.className = (canvas.className || '') + ' fw-smoke';
      canvas.parentNode && canvas.parentNode.insertBefore(sc, canvas);
      sctx = sc.getContext('2d');
    }

    let W = 0, H = 0, S = 1, GW = 1, dpr = 1, running = false, raf = 0, nextAt = 0, last = 0;
    let rockets = [], sparks = [], smoke = [], flashes = [];

    function size() {
      dpr = Math.min(window.devicePixelRatio || 1, o.maxDpr);
      W = canvas.clientWidth; H = canvas.clientHeight;
      for (const [c, x] of [[canvas, ctx], [sc, sctx]]) {
        if (!c) continue;
        c.width = Math.max(1, W * dpr); c.height = Math.max(1, H * dpr);
        x.setTransform(dpr, 0, 0, dpr, 0, 0);
      }
      S = Math.max(Math.min(W, H), 0.6 * Math.max(W, H)) / 620;
      GW = Math.max(1, S * 0.9);
    }
    const cap = () => o.maxParticles || (W < 700 ? 1100 : 2600);

    function launch(fx, fy, shell, pair) {
      if (!W || !H) return;   // hidden or zero-size canvas: nothing to do
      if (fx == null) {
        fy = R(o.minY, o.maxY); fx = R(0.1, 0.9);
        if (fy < o.titleBottom && fx > 0.3 && fx < 0.7) fx = fx < 0.5 ? fx - 0.24 : fx + 0.24;
      }
      const tx = W * fx, ty = H * fy, x0 = tx + R(-0.06, 0.06) * W;
      const g = 0.1 * S, dist = H + 20 - ty;
      const vy = -Math.sqrt(2 * g * dist), t = -vy / g;
      rockets.push({ x: x0, y: H + 10, px: x0, py: H + 10, vx: (tx - x0) / t, vy, g,
        shell: shell || pick(SHELLS), pair: pair || pick(PAIRS), wob: R(0, 6.28) });
    }
    function salvo(n) { for (let i = 0; i < n; i++) setTimeout(() => launch(), i * R(120, 320)); }

    function spark(p) { if (sparks.length < cap()) { p.px = p.x; p.py = p.y; sparks.push(p); } }

    // points on a sphere seen from the front: dense rim, like a real shell
    function sphere(n, speed, make) {
      for (let i = 0; i < n; i++) {
        const z = R(-1, 1), th = R(0, Math.PI * 2), r = Math.sqrt(1 - z * z);
        const sp = speed * R(0.92, 1.04);
        make(Math.cos(th) * r * sp, Math.sin(th) * r * sp, z);
      }
    }

    function burst(rk) {
      const [a, b] = rk.pair, ca = COL[a], cb = COL[b];
      const k = R(0.9, 1.15) * S, x = rk.x, y = rk.y;
      flashes.push({ x, y, life: 1, rad: 320 * k, c: mix(ca, COL.white, 0.5) });
      const base = (vx, vy, c, extra) => Object.assign({ x, y, vx, vy, c, life: 1, decay: 0.011, drag: 0.975, g: 0.045 * S,
        w: 1.6, hot: 1, glitter: false, strobe: false }, extra);
      switch (rk.shell) {
        case 'peony':
          sphere(150, 7.2 * k, (vx, vy) => spark(base(vx, vy, ca, { decay: R(0.011, 0.014) })));
          break;
        case 'pistil':   // peony with a contrasting inner core
          sphere(120, 7.4 * k, (vx, vy) => spark(base(vx, vy, ca, { decay: R(0.011, 0.014) })));
          sphere(50, 3.2 * k, (vx, vy) => spark(base(vx, vy, cb, { decay: 0.016, w: 1.9 })));
          break;
        case 'chrysanthemum':   // trailing glitter tails
          sphere(130, 7.0 * k, (vx, vy) => spark(base(vx, vy, ca, { decay: R(0.009, 0.012), glitter: true })));
          break;
        case 'willow':   // gold kamuro, long hanging streams
          sphere(110, 6.2 * k, (vx, vy) => spark(base(vx, vy, COL.gold, { decay: R(0.0045, 0.006), drag: 0.955, g: 0.06 * S,
            w: 1.3, glitter: true, gold: true })));
          break;
        case 'strobe':   // colour burst ending in white flickering strobes
          sphere(130, 7.0 * k, (vx, vy) => spark(base(vx, vy, ca, { decay: R(0.009, 0.012), strobe: true })));
          break;
        case 'ring': {   // a tilted ring, seen in perspective
          const tilt = R(0.25, 0.6), rot = R(0, Math.PI);
          for (let i = 0; i < 90; i++) {
            const t = (i / 90) * Math.PI * 2, sp = 7.0 * k;
            let vx = Math.cos(t) * sp, vy = Math.sin(t) * sp * tilt;
            const cr = Math.cos(rot), sr = Math.sin(rot);
            spark(base(vx * cr - vy * sr, vx * sr + vy * cr, ca, { decay: 0.012, w: 1.8 }));
          }
          sphere(40, 2.6 * k, (vx, vy) => spark(base(vx, vy, cb, { decay: 0.02 })));
          break; }
      }
      if (sctx) for (let i = 0; i < 7; i++) {
        const an = R(0, 6.28), d = R(0, 60) * k;
        smoke.push({ x: x + Math.cos(an) * d, y: y + Math.sin(an) * d, r: R(50, 110) * k, life: 1,
          decay: R(0.0025, 0.004), vx: R(0.05, 0.25), vy: R(-0.08, 0.02), c: ca });
      }
    }

    function frame(t) {
      raf = requestAnimationFrame(frame);
      if (!W || !H) { last = t; return; }
      const dt = Math.min(2, last ? (t - last) / 16.67 : 1); last = t;
      if (o.autoplay && t > nextAt && document.visibilityState !== 'hidden') {
        Math.random() < 0.3 ? salvo((R(2, 4)) | 0) : launch();
        nextAt = t + R(o.interval[0], o.interval[1]);
      }

      // long-exposure persistence: fade, never hard-clear
      ctx.globalCompositeOperation = 'destination-out';
      ctx.fillStyle = 'rgba(0,0,0,0.3)';
      ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'lighter';
      ctx.lineCap = 'round';

      // smoke (separate canvas, redrawn each frame, lit by the burst colour while fresh)
      if (sctx) {
        sctx.clearRect(0, 0, W, H);
        for (let i = smoke.length - 1; i >= 0; i--) {
          const s = smoke[i]; s.life -= s.decay * dt; s.x += s.vx * dt; s.y += s.vy * dt; s.r += 0.25 * dt;
          if (s.life <= 0) { smoke.splice(i, 1); continue; }
          const lit = Math.max(0, s.life - 0.7) / 0.3;
          const c = mix([120, 110, 130], s.c, lit * 0.6);
          const g = sctx.createRadialGradient(s.x, s.y, 0, s.x, s.y, s.r);
          g.addColorStop(0, `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${0.11 * s.life})`);
          g.addColorStop(1, 'rgba(0,0,0,0)');
          sctx.fillStyle = g; sctx.fillRect(s.x - s.r, s.y - s.r, s.r * 2, s.r * 2);
        }
      }

      // sky flash at each burst
      for (let i = flashes.length - 1; i >= 0; i--) {
        const f = flashes[i]; f.life -= 0.07 * dt;
        if (f.life <= 0) { flashes.splice(i, 1); continue; }
        const g = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.rad);
        g.addColorStop(0, `rgba(${f.c[0] | 0},${f.c[1] | 0},${f.c[2] | 0},${0.18 * f.life})`);
        g.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = g; ctx.fillRect(f.x - f.rad, f.y - f.rad, f.rad * 2, f.rad * 2);
      }

      // rockets: dim wobbling tail with falling sparks
      for (let i = rockets.length - 1; i >= 0; i--) {
        const r = rockets[i];
        r.px = r.x; r.py = r.y; r.vy += r.g * dt;
        r.x += (r.vx + Math.sin(t / 60 + r.wob) * 0.25) * dt; r.y += r.vy * dt;
        ctx.strokeStyle = 'rgba(255,190,120,0.55)'; ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.moveTo(r.px, r.py); ctx.lineTo(r.x, r.y); ctx.stroke();
        if (Math.random() < 0.5) spark({ x: r.x, y: r.y, vx: R(-0.3, 0.3), vy: R(0.5, 1.4), c: COL.gold, life: 0.5,
          decay: 0.05, drag: 0.94, g: 0.03 * S, w: 0.9, hot: 0 });
        if (r.vy >= -0.3 * S) { burst(r); rockets.splice(i, 1); }
      }

      // sparks as thin streaks: white-hot > colour > cooling ember
      for (let i = sparks.length - 1; i >= 0; i--) {
        const p = sparks[i];
        p.px = p.x; p.py = p.y;
        const dr = Math.pow(p.drag, dt);
        p.vx *= dr; p.vy = p.vy * dr + p.g * dt;
        p.x += p.vx * dt; p.y += p.vy * dt;
        p.life -= p.decay * dt;
        if (p.life <= 0 || p.y > H + 30) { sparks.splice(i, 1); continue; }

        let c = p.c, a = Math.min(1, p.life * 1.5);
        if (p.hot && p.life > 0.82) c = mix(p.c, COL.white, (p.life - 0.82) / 0.18);
        else if (p.life < 0.35 && !p.gold) c = mix(EMBER, p.c, p.life / 0.35);
        if (p.strobe && p.life < 0.4) { c = COL.white; a = Math.random() < 0.45 ? 1 : 0; }
        if (a <= 0.01) continue;

        const sl = 2.2 * o.trailScale;   // streak length from velocity
        const ex = p.x - p.vx * sl, ey = p.y - p.vy * sl;
        const lw = p.w * (0.75 + 0.75 * p.life) * GW;
        if (o.glow) {   // soft halo around each streak (bloom)
          ctx.strokeStyle = `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a * 0.22})`;
          ctx.lineWidth = lw * 3.2;
          ctx.beginPath(); ctx.moveTo(ex, ey); ctx.lineTo(p.x, p.y); ctx.stroke();
        }
        ctx.strokeStyle = `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
        ctx.lineWidth = lw;
        ctx.beginPath(); ctx.moveTo(ex, ey); ctx.lineTo(p.x, p.y); ctx.stroke();

        if (p.glitter && Math.random() < 0.22 && p.life < 0.85) {
          spark({ x: p.x, y: p.y, vx: R(-0.4, 0.4), vy: R(-0.2, 0.6), c: p.gold ? COL.gold : COL.white, life: 0.45,
            decay: R(0.05, 0.09), drag: 0.9, g: 0.02 * S, w: 0.9, hot: 0, strobe: Math.random() < 0.5 });
        }
      }
    }

    function play() { if (running || reduce) return; running = true; last = 0; nextAt = 0; raf = requestAnimationFrame(frame); }
    function pause() { running = false; cancelAnimationFrame(raf); }

    // launch only on a real tap: lifted within 350ms and moved less than 10px (a swipe never fires)
    let down = null;
    const onDown = (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; };
    const onCancel = () => { down = null; };
    const onTap = (e) => {
      if (!down) return;
      const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y), quick = performance.now() - down.t < 350;
      down = null;
      if (moved > 10 || !quick) return;
      const b = canvas.getBoundingClientRect();
      launch((e.clientX - b.left) / b.width, Math.min(0.55, (e.clientY - b.top) / b.height));
      if (o.onTap) o.onTap(e);
    };
    const tgt = o.tapTarget || canvas;
    if (o.interactive) { tgt.addEventListener('pointerdown', onDown, { passive: true }); tgt.addEventListener('pointerup', onTap); tgt.addEventListener('pointercancel', onCancel); }

    const ro = new ResizeObserver(size); ro.observe(canvas); size();
    if (!reduce && o.autoplay) { play(); setTimeout(() => salvo(o.openingSalvo), 200); }

    function destroy() {
      pause(); ro.disconnect();
      tgt.removeEventListener('pointerdown', onDown); tgt.removeEventListener('pointerup', onTap); tgt.removeEventListener('pointercancel', onCancel);
      if (sc && sc.parentNode) sc.parentNode.removeChild(sc);
    }
    return { launch, salvo, play, pause, destroy };
  }

  root.RoyalFireworks = { mount };
})(window);
