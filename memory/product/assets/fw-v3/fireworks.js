/* Royal Fireworks — drop-in canvas fireworks engine (no dependencies).
   Usage:
     const fw = RoyalFireworks.mount(canvasElement, { autoplay: true });
     fw.launch(xFraction, yFraction)   // launch one shell toward a point (0..1)
     fw.salvo(n)                        // launch n shells at once
     fw.pause(); fw.play(); fw.destroy();
   Phone lite mode: { maxParticles: 500, trailScale: 0.4, maxDpr: 1, interval: [2400, 4000], openingSalvo: 2 }
   Option onTap(event): called after a tap launches a shell (e.g. for the first-tap shutter flash).
   The canvas should be position:absolute/fixed and fill its container. Transparent background,
   so a sky image can sit underneath. Round bursts only (no star shapes). */
(function (root) {
  'use strict';

  const PALETTE = {
    gold:    [255, 205, 110],
    amber:   [255, 150, 50],
    pink:    [255, 80, 165],
    rose:    [255, 120, 140],
    magenta: [235, 60, 210],
    teal:    [70, 245, 215],
    emerald: [90, 255, 140],
    white:   [255, 245, 230],
    azure:   [110, 190, 255],
  };
  const COMBOS = [
    ['gold', 'gold'], ['pink', 'gold'], ['teal', 'white'], ['magenta', 'gold'],
    ['emerald', 'gold'], ['rose', 'white'], ['azure', 'pink'], ['amber', 'amber'],
    ['white', 'pink'], ['gold', 'teal'],
  ];
  const TYPES = ['peony', 'peony', 'chrysanthemum', 'chrysanthemum', 'willow', 'ring', 'palm', 'double'];

  const rand = (a, b) => a + Math.random() * (b - a);
  const pick = (arr) => arr[(Math.random() * arr.length) | 0];

  function makeSprite(rgb, size) {
    const c = document.createElement('canvas');
    c.width = c.height = size;
    const g = c.getContext('2d');
    const r = size / 2;
    const grad = g.createRadialGradient(r, r, 0, r, r, r);
    grad.addColorStop(0, 'rgba(255,255,255,1)');
    grad.addColorStop(0.12, `rgba(${rgb[0]},${rgb[1]},${rgb[2]},1)`);
    grad.addColorStop(0.35, `rgba(${rgb[0]},${rgb[1]},${rgb[2]},0.35)`);
    grad.addColorStop(1, `rgba(${rgb[0]},${rgb[1]},${rgb[2]},0)`);
    g.fillStyle = grad;
    g.fillRect(0, 0, size, size);
    return c;
  }

  function mount(canvas, opts) {
    opts = Object.assign({ maxParticles: 0, trailScale: 1, minY: 0.2, maxY: 0.5, titleBottom: 0.34, autoplay: true, interval: [900, 1900], openingSalvo: 4, interactive: true, maxDpr: 1.5 }, opts || {});
    const ctx = canvas.getContext('2d');
    const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    let W = 0, H = 0, S = 1, dpr = 1;
    let rockets = [], parts = [], flashes = [];
    let running = false, raf = 0, nextAt = 0, last = 0;
    const sprites = {};
    for (const k in PALETTE) sprites[k] = makeSprite(PALETTE[k], 64);

    function size() {
      dpr = Math.min(window.devicePixelRatio || 1, opts.maxDpr);
      W = canvas.clientWidth; H = canvas.clientHeight;
      canvas.width = Math.max(1, W * dpr); canvas.height = Math.max(1, H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      S = Math.max(Math.min(W, H), 0.6 * Math.max(W, H)) / 700; // bursts grow with the screen
    }
    const maxParts = () => opts.maxParticles || (W < 700 ? 1400 : 2800);

    function launch(fx, fy, type, combo) {
      if (fx == null) {               // keep automatic bursts clear of the title zone (top centre)
        fy = rand(opts.minY, opts.maxY); fx = rand(0.1, 0.9);
        if (fy < opts.titleBottom && fx > 0.3 && fx < 0.7) fx = fx < 0.5 ? fx - 0.24 : fx + 0.24;
      }
      const x0 = W * (fx + rand(-0.05, 0.05));
      const tx = W * fx;
      const ty = H * fy;
      const dist = H + 20 - ty;
      const vy = -Math.sqrt(2 * 0.12 * S * dist) * rand(0.98, 1.02);
      rockets.push({ x: x0, y: H + 10, vx: (tx - x0) / (-vy / (0.12 * S)), vy, ty,
        type: type || pick(TYPES), combo: combo || pick(COMBOS), trail: [] });
    }

    function salvo(n) { for (let i = 0; i < n; i++) setTimeout(() => launch(), i * rand(90, 260)); }

    function addPart(p) { if (parts.length < maxParts()) parts.push(p); }

    function burst(r) {
      const [c1, c2] = r.combo;
      const R = rand(0.85, 1.15) * S;           // overall size
      flashes.push({ x: r.x, y: r.y, life: 1, rad: 260 * R, rgb: PALETTE[c1] });
      const base = { x: r.x, y: r.y };
      const ring = (n, speed, col, o) => {
        for (let i = 0; i < n; i++) {
          const a = (i / n) * Math.PI * 2 + rand(-0.02, 0.02);
          const sp = speed * (o.even ? 1 : Math.pow(Math.random(), 0.35)) * R;
          addPart(Object.assign({}, base, { vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, col,
            life: 1, decay: o.decay * rand(0.85, 1.15), drag: o.drag, g: o.g * S, size: o.size,
            trail: Math.round(o.trail * opts.trailScale), hist: [], crackle: o.crackle, flick: o.flick }));
        }
      };
      switch (r.type) {
        case 'peony':
          ring(170, 6.4, c1, { decay: 0.0125, drag: 0.968, g: 0.055, size: 1.0, trail: 3, flick: true });
          break;
        case 'chrysanthemum':
          ring(150, 6.8, c1, { decay: 0.010, drag: 0.970, g: 0.05, size: 0.9, trail: 9, crackle: true });
          ring(40, 3.2, c2, { decay: 0.018, drag: 0.96, g: 0.05, size: 1.1, trail: 2 });
          break;
        case 'willow':
          ring(140, 5.2, 'gold', { decay: 0.0052, drag: 0.955, g: 0.07, size: 0.75, trail: 16, flick: true });
          break;
        case 'ring':
          ring(90, 6.0, c1, { even: true, decay: 0.013, drag: 0.968, g: 0.04, size: 1.25, trail: 4 });
          ring(70, 3.4, c2, { decay: 0.016, drag: 0.962, g: 0.05, size: 0.9, trail: 2, flick: true });
          break;
        case 'palm': {
          const arms = (rand(8, 12)) | 0;
          for (let i = 0; i < arms; i++) {
            const a = (i / arms) * Math.PI * 2 + rand(-0.1, 0.1);
            for (let k = 0; k < 7; k++) {
              const sp = (6.6 - k * 0.22) * R;
              addPart(Object.assign({}, base, { vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 0.6 * S, col: k < 2 ? 'white' : c1,
                life: 1, decay: 0.0075, drag: 0.972, g: 0.06 * S, size: 1.5 - k * 0.1, trail: Math.round(14 * opts.trailScale), hist: [] }));
            }
          }
          ring(60, 2.6, c2, { decay: 0.02, drag: 0.95, g: 0.05, size: 0.9, trail: 2, flick: true });
          break; }
        case 'double':
          ring(130, 7.0, c1, { decay: 0.012, drag: 0.968, g: 0.05, size: 1.0, trail: 5 });
          ring(90, 3.8, c2, { decay: 0.014, drag: 0.965, g: 0.05, size: 1.05, trail: 3, flick: true });
          break;
      }
    }

    function crackle(p) {
      for (let i = 0; i < 6; i++) {
        const a = rand(0, Math.PI * 2), sp = rand(0.6, 1.8) * S;
        addPart({ x: p.x, y: p.y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, col: 'white', life: 0.7,
          decay: 0.05, drag: 0.9, g: 0.03 * S, size: 0.55, trail: 0, hist: [], flick: true });
      }
    }

    function step(t) {
      raf = requestAnimationFrame(step);
      const dt = Math.min(2.2, (t - (last || t)) / 16.67 || 1); last = t;
      if (opts.autoplay && t > nextAt && document.visibilityState !== 'hidden') {
        if (Math.random() < 0.22) salvo((rand(2, 4)) | 0); else launch();
        nextAt = t + rand(opts.interval[0], opts.interval[1]);
      }
      // fade previous frame while keeping the canvas transparent (long glowing trails)
      ctx.globalCompositeOperation = 'destination-out';
      ctx.fillStyle = 'rgba(0,0,0,0.22)';
      ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'lighter';

      // sky flashes
      for (let i = flashes.length - 1; i >= 0; i--) {
        const f = flashes[i]; f.life -= 0.06 * dt;
        if (f.life <= 0) { flashes.splice(i, 1); continue; }
        const g = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.rad);
        g.addColorStop(0, `rgba(${f.rgb[0]},${f.rgb[1]},${f.rgb[2]},${0.22 * f.life})`);
        g.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = g; ctx.fillRect(f.x - f.rad, f.y - f.rad, f.rad * 2, f.rad * 2);
      }

      // rockets
      for (let i = rockets.length - 1; i >= 0; i--) {
        const r = rockets[i];
        r.vy += 0.12 * S * dt; r.x += r.vx * dt; r.y += r.vy * dt;
        r.trail.push([r.x, r.y]); if (r.trail.length > 10) r.trail.shift();
        for (let k = 0; k < r.trail.length; k++) {
          const [x, y] = r.trail[k], a = k / r.trail.length;
          ctx.globalAlpha = a * 0.8;
          const s = (3 + a * 5) * S;
          ctx.drawImage(sprites.amber, x - s, y - s, s * 2, s * 2);
        }
        if (Math.random() < 0.6) addPart({ x: r.x, y: r.y, vx: rand(-0.4, 0.4) * S, vy: rand(0.2, 1) * S, col: 'gold', life: 0.6,
          decay: 0.04, drag: 0.95, g: 0.02 * S, size: 0.5, trail: 0, hist: [] });
        if (r.vy >= -0.4 * S || r.y <= r.ty) { burst(r); rockets.splice(i, 1); }
      }

      // particles
      for (let i = parts.length - 1; i >= 0; i--) {
        const p = parts[i];
        p.vx *= Math.pow(p.drag, dt); p.vy = p.vy * Math.pow(p.drag, dt) + p.g * dt;
        if (p.trail) { p.hist.push(p.x, p.y); if (p.hist.length > p.trail * 2) p.hist.splice(0, 2); }
        p.x += p.vx * dt; p.y += p.vy * dt; p.life -= p.decay * dt;
        if (p.crackle && p.life < 0.25 && !p.cracked) { p.cracked = true; crackle(p); }
        if (p.life <= 0 || p.y > H + 40) { parts.splice(i, 1); continue; }
        let a = Math.min(1, p.life * 1.6);
        if (p.flick && p.life < 0.45) a *= Math.random() < 0.5 ? 0.25 : 1;
        const spr = sprites[p.col] || sprites.gold;
        const s = (6 + 6 * p.life) * p.size * S;
        // trail
        for (let k = 0; k < p.hist.length; k += 2) {
          const f = k / p.hist.length;
          ctx.globalAlpha = a * f * 0.45;
          const ts = s * (0.35 + 0.5 * f);
          ctx.drawImage(spr, p.hist[k] - ts, p.hist[k + 1] - ts, ts * 2, ts * 2);
        }
        ctx.globalAlpha = a;
        ctx.drawImage(spr, p.x - s, p.y - s, s * 2, s * 2);
      }
      ctx.globalAlpha = 1;
    }

    function play() { if (running || reduce) return; running = true; last = 0; nextAt = 0; raf = requestAnimationFrame(step); }
    function pause() { running = false; cancelAnimationFrame(raf); }
    // launch only on a real tap: finger/mouse lifted within 350ms and moved less than 10px (a swipe-to-scroll never fires)
    let down = null;
    function onDown(e) { down = { x: e.clientX, y: e.clientY, t: performance.now() }; }
    function onCancel() { down = null; }
    function onTap(e) {
      if (!down) return;
      const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y), quick = performance.now() - down.t < 350;
      down = null;
      if (moved > 10 || !quick) return;
      const b = canvas.getBoundingClientRect();
      launch((e.clientX - b.left) / b.width, Math.min(0.55, (e.clientY - b.top) / b.height));
      if (opts.onTap) opts.onTap(e);
    }
    const ro = new ResizeObserver(size); ro.observe(canvas); size();
    const tgt = opts.tapTarget || canvas;
    if (opts.interactive) { tgt.addEventListener('pointerdown', onDown, { passive: true }); tgt.addEventListener('pointerup', onTap); tgt.addEventListener('pointercancel', onCancel); }
    if (reduce) {
      // one still, frozen burst for reduced motion
      launch(0.5, 0.3, 'peony', ['gold', 'gold']);
    } else if (opts.autoplay) {
      play(); setTimeout(() => salvo(opts.openingSalvo), 250);
    }
    function destroy() { pause(); ro.disconnect(); tgt.removeEventListener('pointerdown', onDown); tgt.removeEventListener('pointerup', onTap); tgt.removeEventListener('pointercancel', onCancel); }
    return { launch, salvo, play, pause, destroy };
  }

  root.RoyalFireworks = { mount };
})(window);
