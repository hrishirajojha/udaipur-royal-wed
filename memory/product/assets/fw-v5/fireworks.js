/* Royal Fireworks v5: realistic canvas fireworks, modelled on real display footage (no dependencies).
   Usage:
     const fw = RoyalFireworks.mount(canvasElement, { autoplay: true });
     fw.launch(xFraction, yFraction); fw.salvo(n); fw.pause(); fw.play(); fw.destroy();
   Options (all optional):
     autoplay, interval:[min,max] ms, openingSalvo, interactive, tapTarget, onTap(e),
     maxDpr (1.5), maxParticles (0 = auto), trailScale (1), smoke (true), glow (true),
     minY/maxY/titleBottom (auto-launch band; keeps clear of a title at top centre).
   Phone lite mode: { maxParticles: 600, trailScale: 0.7, maxDpr: 1, smoke: false, glow: false, interval: [1300, 2600], openingSalvo: 2 }
   Shells: spider (gold hair-thin streaks), dahlia (scattered glowing pips), willow (falling gold rain),
           crackle (white flashing glitter), peony (two-colour). No rings, no star shapes.
   The canvas must fill its container. Transparent, so a sky sits underneath. A smoke canvas is
   inserted just behind it automatically (unless smoke:false). */
(function (root) {
  'use strict';

  const C = {
    gold:   [255, 198, 92],
    amber:  [255, 150, 40],
    red:    [255, 46, 64],
    pink:   [255, 92, 160],
    white:  [255, 246, 232],
    magenta:[240, 70, 210],
    green:  [110, 255, 140],
    blue:   [110, 160, 255],
  };
  const EMBER = [255, 105, 35];
  // mostly warm like real displays, with occasional cool colours
  const PIP_COLS = ['red', 'red', 'red', 'pink', 'pink', 'magenta', 'gold', 'green', 'blue'];
  const SHELLS = ['spider', 'spider', 'spider', 'dahlia', 'dahlia', 'dahlia', 'willow', 'willow', 'crackle', 'crackle', 'peony'];

  const R = (a, b) => a + Math.random() * (b - a);
  const pick = (a) => a[(Math.random() * a.length) | 0];
  const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

  function dotSprite(rgb) {
    const s = 64, c = document.createElement('canvas'); c.width = c.height = s;
    const g = c.getContext('2d'), r = s / 2, gr = g.createRadialGradient(r, r, 0, r, r, r);
    gr.addColorStop(0, 'rgba(255,255,255,1)');
    gr.addColorStop(0.18, `rgba(${rgb[0]},${rgb[1]},${rgb[2]},1)`);
    gr.addColorStop(0.45, `rgba(${rgb[0]},${rgb[1]},${rgb[2]},0.28)`);
    gr.addColorStop(1, `rgba(${rgb[0]},${rgb[1]},${rgb[2]},0)`);
    g.fillStyle = gr; g.fillRect(0, 0, s, s); return c;
  }

  function mount(canvas, o) {
    o = Object.assign({ autoplay: true, interval: [650, 1500], openingSalvo: 4, interactive: true, maxDpr: 1.5,
      maxParticles: 0, trailScale: 1, smoke: true, glow: true, minY: 0.16, maxY: 0.5, titleBottom: 0.34 }, o || {});
    const ctx = canvas.getContext('2d');
    const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    const sprites = {}; for (const k in C) sprites[k] = dotSprite(C[k]);
    const emberSprite = dotSprite(EMBER);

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

    let W = 0, H = 0, S = 1, LW = 1, dpr = 1, running = false, raf = 0, nextAt = 0, last = 0;
    let rockets = [], parts = [], smoke = [], flares = [];

    function size() {
      dpr = Math.min(window.devicePixelRatio || 1, o.maxDpr);
      W = canvas.clientWidth; H = canvas.clientHeight;
      for (const [c, x] of [[canvas, ctx], [sc, sctx]]) {
        if (!c) continue;
        c.width = Math.max(1, W * dpr); c.height = Math.max(1, H * dpr);
        x.setTransform(dpr, 0, 0, dpr, 0, 0);
      }
      S = Math.max(Math.min(W, H), 0.62 * Math.max(W, H)) / 560;   // big bursts
      LW = Math.max(0.9, Math.min(1.6, S * 0.85));
    }
    const cap = () => o.maxParticles || (W < 700 ? 1400 : 3200);

    function launch(fx, fy, shell) {
      if (!W || !H) return;
      if (fx == null) {
        fy = R(o.minY, o.maxY); fx = R(0.08, 0.92);
        if (fy < o.titleBottom && fx > 0.3 && fx < 0.7) fx = fx < 0.5 ? fx - 0.24 : fx + 0.24;
      }
      const tx = W * fx, ty = H * fy, x0 = tx + R(-0.05, 0.05) * W;
      const g = 0.1 * S, vy = -Math.sqrt(2 * g * (H + 20 - ty)), t = -vy / g;
      const far = Math.random() < 0.25;   // some smaller, more distant shells for depth
      rockets.push({ x: x0, y: H + 10, px: x0, py: H + 10, vx: (tx - x0) / t, vy, g, shell: shell || pick(SHELLS),
        scale: far ? R(0.45, 0.65) : R(0.9, 1.2), wob: R(0, 6.28) });
    }
    function salvo(n) { for (let i = 0; i < n; i++) setTimeout(() => launch(), i * R(80, 260)); }
    const add = (p) => { if (parts.length < cap()) { p.px = p.x; p.py = p.y; parts.push(p); } };

    function burst(rk) {
      const x = rk.x, y = rk.y, k = rk.scale * S;
      const P = (vx, vy, extra) => Object.assign({ x, y, vx, vy, life: 1, decay: 0.01, drag: 0.972, g: 0.045 * S,
        mode: 'streak', c: C.gold, hot: true, w: 1, len: 2.6 }, extra);
      let flareCol = C.gold;
      switch (rk.shell) {
        case 'spider': {   // hundreds of hair-thin gold streaks from a bright core
          const col = Math.random() < 0.75 ? C.gold : C.amber, n = (180 * Math.min(1, rk.scale + 0.2)) | 0;
          for (let i = 0; i < n; i++) {
            const a = R(0, Math.PI * 2), z = R(-1, 1), r = Math.sqrt(1 - z * z), sp = R(8.5, 10.5) * k * r;
            add(P(Math.cos(a) * sp, Math.sin(a) * sp, { c: col, decay: R(0.012, 0.017), drag: 0.955, len: 5.5, w: 0.8 }));
          }
          flareCol = C.white;
          break; }
        case 'dahlia': {   // scattered glowing pips (not a perfect sphere)
          const col = C[pick(PIP_COLS)], col2 = Math.random() < 0.35 ? C[pick(PIP_COLS)] : col;
          for (let i = 0; i < 95; i++) {
            const a = R(0, Math.PI * 2), sp = Math.pow(Math.random(), 0.45) * R(5.5, 7.5) * k;
            add(P(Math.cos(a) * sp, Math.sin(a) * sp, { mode: 'pip', c: i % 3 ? col : col2, decay: R(0.006, 0.0095),
              drag: 0.962, g: 0.03 * S, size: R(2.4, 3.8), tw: Math.random() < 0.4, fadeIn: true }));
          }
          flareCol = col;
          break; }
        case 'willow': {   // long falling gold rain with glitter
          for (let i = 0; i < 120; i++) {
            const a = R(0, Math.PI * 2), z = R(-1, 1), r = Math.sqrt(1 - z * z), sp = R(5.5, 7) * k * r;
            add(P(Math.cos(a) * sp, Math.sin(a) * sp - 0.8 * S, { c: C.gold, decay: R(0.0042, 0.0058), drag: 0.95,
              g: 0.055 * S, len: 4.2, w: 0.75, glitter: true, gold: true }));
          }
          break; }
        case 'crackle': {   // white glitter that splits into flashing crackles
          for (let i = 0; i < 110; i++) {
            const a = R(0, Math.PI * 2), sp = Math.pow(Math.random(), 0.5) * R(5, 6.5) * k;
            add(P(Math.cos(a) * sp, Math.sin(a) * sp, { mode: 'pip', c: C.white, decay: R(0.012, 0.016), drag: 0.955,
              g: 0.03 * S, size: R(1.2, 2.0), crackle: true, fadeIn: true }));
          }
          flareCol = C.white;
          for (let i = 0; i < 4; i++) smoke.push(smokePuff(x, y, k, C.white));
          break; }
        default: {   // peony: two-colour streak sphere
          const c1 = C[pick(['red', 'gold', 'pink', 'magenta', 'green', 'blue'])], c2 = C[pick(['gold', 'white', 'red'])];
          for (let i = 0; i < 130; i++) {
            const a = R(0, Math.PI * 2), z = R(-1, 1), r = Math.sqrt(1 - z * z), sp = R(6.8, 7.6) * k * r;
            add(P(Math.cos(a) * sp, Math.sin(a) * sp, { c: i % 4 ? c1 : c2, decay: R(0.0095, 0.013), len: 3, w: 1.1 }));
          }
          flareCol = c1;
        }
      }
      flares.push({ x, y, life: 1, rad: 300 * k, c: flareCol, core: 12 * k });
      if (sctx) for (let i = 0; i < 5; i++) smoke.push(smokePuff(x, y, k, flareCol));
    }
    function smokePuff(x, y, k, c) {
      const an = R(0, 6.28), d = R(0, 70) * k;
      return { x: x + Math.cos(an) * d, y: y + Math.sin(an) * d, r: R(45, 100) * k, life: 1,
        decay: R(0.003, 0.005), vx: R(0.05, 0.3), vy: R(-0.06, 0.04), c };
    }

    function frame(t) {
      raf = requestAnimationFrame(frame);
      if (!W || !H) { last = t; return; }
      const dt = Math.min(2, last ? (t - last) / 16.67 : 1); last = t;
      if (o.autoplay && t > nextAt && document.visibilityState !== 'hidden') {
        Math.random() < 0.35 ? salvo((R(2, 5)) | 0) : launch();
        nextAt = t + R(o.interval[0], o.interval[1]);
      }

      ctx.globalCompositeOperation = 'destination-out';
      ctx.fillStyle = 'rgba(0,0,0,0.28)';
      ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'lighter';
      ctx.lineCap = 'round';

      if (sctx) {
        sctx.clearRect(0, 0, W, H);
        for (let i = smoke.length - 1; i >= 0; i--) {
          const s = smoke[i]; s.life -= s.decay * dt; s.x += s.vx * dt; s.y += s.vy * dt; s.r += 0.22 * dt;
          if (s.life <= 0) { smoke.splice(i, 1); continue; }
          const lit = Math.max(0, s.life - 0.75) / 0.25, c = mix([125, 118, 135], s.c, lit * 0.55);
          const g = sctx.createRadialGradient(s.x, s.y, 0, s.x, s.y, s.r);
          g.addColorStop(0, `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${0.1 * s.life})`);
          g.addColorStop(1, 'rgba(0,0,0,0)');
          sctx.fillStyle = g; sctx.fillRect(s.x - s.r, s.y - s.r, s.r * 2, s.r * 2);
        }
      }

      // burst flash: sky glow + bright core
      for (let i = flares.length - 1; i >= 0; i--) {
        const f = flares[i]; f.life -= 0.075 * dt;
        if (f.life <= 0) { flares.splice(i, 1); continue; }
        const g = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.rad);
        g.addColorStop(0, `rgba(${f.c[0] | 0},${f.c[1] | 0},${f.c[2] | 0},${0.16 * f.life})`);
        g.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = g; ctx.fillRect(f.x - f.rad, f.y - f.rad, f.rad * 2, f.rad * 2);
        ctx.globalAlpha = f.life * 0.7; const cr = f.core * (0.6 + f.life);
        ctx.drawImage(sprites.white, f.x - cr, f.y - cr, cr * 2, cr * 2); ctx.globalAlpha = 1;
      }

      for (let i = rockets.length - 1; i >= 0; i--) {
        const r = rockets[i];
        r.px = r.x; r.py = r.y; r.vy += r.g * dt;
        r.x += (r.vx + Math.sin(t / 60 + r.wob) * 0.2) * dt; r.y += r.vy * dt;
        ctx.strokeStyle = 'rgba(255,200,140,0.6)'; ctx.lineWidth = 1.4 * LW;
        ctx.beginPath(); ctx.moveTo(r.px, r.py); ctx.lineTo(r.x, r.y); ctx.stroke();
        if (Math.random() < 0.5) add({ x: r.x, y: r.y, vx: R(-0.3, 0.3), vy: R(0.5, 1.3), life: 0.5, decay: 0.05, drag: 0.94,
          g: 0.03 * S, mode: 'pip', c: C.gold, size: 1.2, hot: false });
        if (r.vy >= -0.3 * S) { burst(r); rockets.splice(i, 1); }
      }

      for (let i = parts.length - 1; i >= 0; i--) {
        const p = parts[i];
        p.px = p.x; p.py = p.y;
        const dr = Math.pow(p.drag, dt);
        p.vx *= dr; p.vy = p.vy * dr + p.g * dt;
        p.x += p.vx * dt; p.y += p.vy * dt; p.life -= p.decay * dt;
        if (p.crackle && !p.cracked && p.life < 0.45) {   // split into flashing white crackles
          p.cracked = true;
          for (let j = 0; j < 4; j++) {
            const a = R(0, 6.28), sp = R(0.8, 2.2) * S;
            add({ x: p.x, y: p.y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, life: 0.55, decay: R(0.04, 0.07), drag: 0.9,
              g: 0.02 * S, mode: 'pip', c: C.white, size: R(1.4, 2.2), strobe: true, hot: false });
          }
        }
        if (p.life <= 0 || p.y > H + 30) { parts.splice(i, 1); continue; }

        let a = Math.min(1, p.life * 1.5);
        if (p.fadeIn) a *= Math.min(1, (1 - p.life) * 5);
        if (p.strobe) a *= Math.random() < 0.5 ? 1 : 0.1;
        if (p.tw && p.life < 0.5) a *= 0.55 + 0.45 * Math.sin(t / 45 + i);
        if (a <= 0.02) continue;

        if (p.mode === 'pip') {
          const spr = (!p.gold && p.life < 0.28) ? emberSprite : (sprites[colName(p.c)] || sprites.gold);
          const s = p.size * LW * (0.7 + 0.5 * p.life) * (o.glow ? 3.2 : 2.2);
          ctx.globalAlpha = a; ctx.drawImage(spr, p.x - s, p.y - s, s * 2, s * 2); ctx.globalAlpha = 1;
          continue;
        }
        // streak: white-hot > colour > cooling ember
        let c = p.c;
        if (p.hot && p.life > 0.85) c = mix(p.c, C.white, (p.life - 0.85) / 0.15);
        else if (!p.gold && p.life < 0.3) c = mix(EMBER, p.c, p.life / 0.3);
        const L = p.len * o.trailScale, ex = p.x - p.vx * L, ey = p.y - p.vy * L;
        const lw = p.w * LW * (0.6 + 0.6 * p.life);
        if (o.glow) {
          ctx.strokeStyle = `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a * 0.2})`; ctx.lineWidth = lw * 3;
          ctx.beginPath(); ctx.moveTo(ex, ey); ctx.lineTo(p.x, p.y); ctx.stroke();
        }
        ctx.strokeStyle = `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`; ctx.lineWidth = lw;
        ctx.beginPath(); ctx.moveTo(ex, ey); ctx.lineTo(p.x, p.y); ctx.stroke();
        if (p.glitter && p.life < 0.8 && Math.random() < 0.2) {
          add({ x: p.x, y: p.y, vx: R(-0.3, 0.3), vy: R(0, 0.6), life: 0.4, decay: R(0.06, 0.1), drag: 0.9, g: 0.02 * S,
            mode: 'pip', c: C.gold, size: R(0.9, 1.4), strobe: true, hot: false, gold: true });
        }
      }
    }
    const NAMES = Object.keys(C);
    function colName(c) { for (const n of NAMES) if (C[n] === c) return n; return 'gold'; }

    function play() { if (running || reduce) return; running = true; last = 0; nextAt = 0; raf = requestAnimationFrame(frame); }
    function pause() { running = false; cancelAnimationFrame(raf); }

    // launch only on a real tap (lifted within 350ms, moved under 10px); a swipe never fires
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
