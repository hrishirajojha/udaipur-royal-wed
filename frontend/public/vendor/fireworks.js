/* Royal Fireworks v6: drop-in replacement for v5 (same API), matching the intro's realistic champagne shells.
   Usage (unchanged):
     const fw = RoyalFireworks.mount(canvasElement, { autoplay: true });
     fw.launch(xFraction, yFraction, shell); fw.salvo(n); fw.pause(); fw.play(); fw.destroy();
   Options (all optional, same names as v5; unknown v5 options are ignored safely):
     autoplay (true), interval:[min,max] ms ([900,2000]), openingSalvo (3), interactive (true), tapTarget, onTap(e),
     maxDpr (2), maxParticles (0 = auto star budget), trailScale (1), smoke (true),
     minY/maxY/titleBottom (auto-launch band, as fractions of the canvas height; keeps clear of a centred title).
   Shells: 'chrys' (champagne chrysanthemum), 'willow' (gold weeping willow with crackling glitter),
           'rose' (soft rose with warm-white tails), 'silver' (white glitter). v5 names map onto these.
   What changed from v5 and why:
     - The canvas is cleared every frame and trails are drawn from each star's path. v5 faded old frames with
       'destination-out', which never fully clears on an 8-bit canvas: faint trail remnants piled up into a grey
       haze and streaky lines over the sky. v6 leaves nothing behind.
     - Default resolution is the screen's own (up to 2x), so bursts are sharp on Retina displays.
     - Few stars per shell with uneven spacing, staggered ignition, glittering tails and wind drift, like real footage. */
(function (root) {
  'use strict';
  const R = (a, b) => a + Math.random() * (b - a);
  const pick = (a) => a[(Math.random() * a.length) | 0];

  const PAL = {   // tail colours: near the head -> oldest glitter; head tint
    chrys:  { tail: ['#ffffff', '#fff0cc', '#ffd590', '#f4b462'], line: ['#fff3d6', '#ffd996', '#f2b968'], head: [255, 238, 200] },
    willow: { tail: ['#fff6dc', '#ffe0a0', '#ffc062', '#e89640'], line: ['#ffe9b8', '#ffc978', '#e9a04e'], head: [255, 214, 140] },
    rose:   { tail: ['#ffffff', '#ffe3ec', '#ffbcd2', '#f293b4'], line: ['#fff0f4', '#ffc6d8', '#ec98b6'], head: [255, 214, 228] },
    silver: { tail: ['#ffffff', '#f3f6ff', '#dde4fa', '#bcc6ea'], line: ['#ffffff', '#e6ecff', '#c7d0f0'], head: [240, 244, 255] },
  };
  const V5 = { spider: 'chrys', dahlia: 'rose', willow: 'willow', crackle: 'silver', peony: 'rose' };
  const MIX = ['chrys', 'chrys', 'chrys', 'willow', 'willow', 'rose', 'silver'];

  function headSprite(rgb) {
    const z = 24, c = document.createElement('canvas'); c.width = c.height = z;
    const x = c.getContext('2d'), g = x.createRadialGradient(z / 2, z / 2, 0, z / 2, z / 2, z / 2);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.16, `rgba(${rgb[0]},${rgb[1]},${rgb[2]},1)`);
    g.addColorStop(0.38, `rgba(${rgb[0]},${rgb[1]},${rgb[2]},0.26)`); g.addColorStop(1, `rgba(${rgb[0]},${rgb[1]},${rgb[2]},0)`);
    x.fillStyle = g; x.fillRect(0, 0, z, z); return c;
  }

  function mount(canvas, o) {
    o = Object.assign({ autoplay: true, interval: [900, 2000], openingSalvo: 3, interactive: true, maxDpr: 2,
      maxParticles: 0, trailScale: 1, smoke: true, minY: 0.14, maxY: 0.48, titleBottom: 0.34 }, o || {});
    const ctx = canvas.getContext('2d');
    const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    const HEADS = {}; for (const k in PAL) HEADS[k] = headSprite(PAL[k].head);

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

    let W = 0, H = 0, dpr = 1, phone = false, running = false, raf = 0, nextAt = 0, last = 0;
    const rockets = [], shells = [], glit = [], puffs = [], flashes = [];
    let starCount = 0;

    function size() {
      W = canvas.clientWidth; H = canvas.clientHeight; phone = W < 700;
      dpr = Math.min(window.devicePixelRatio || 1, o.maxDpr);
      ctx.setTransform(1, 0, 0, 1, 0, 0); canvas.width = Math.max(1, Math.round(W * dpr)); canvas.height = Math.max(1, Math.round(H * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (sc) { const sd = dpr * 0.5; sc.width = Math.max(1, Math.round(W * sd)); sc.height = Math.max(1, Math.round(H * sd)); sctx.setTransform(sd, 0, 0, sd, 0, 0); }
    }
    const budget = () => o.maxParticles ? Math.min(o.maxParticles, phone ? 500 : 1100) : (phone ? 420 : 1000);

    function launch(fx, fy, type) {
      if (!W || !H) return;
      if (fx == null) {
        fy = R(o.minY, o.maxY); fx = R(0.1, 0.9);
        if (fy < o.titleBottom && fx > 0.3 && fx < 0.7) fx = fx < 0.5 ? fx - 0.24 : fx + 0.24;
      }
      const tx = W * fx, ty = H * fy, x0 = tx + R(-0.03, 0.03) * W;
      type = V5[type] || (PAL[type] ? type : pick(MIX));
      rockets.push({ x0, y0: H + 8, tx, ty, t: 0, dur: R(0.85, 1.15) * Math.min(1.25, 0.6 + (H - ty) / Math.max(H, 1)), hx: [], hy: [], type, far: Math.random() < 0.25 });
    }
    function salvo(n) { for (let i = 0; i < n; i++) setTimeout(() => launch(), i * R(160, 420)); }

    function burst(x, y, type, far) {
      const base = Math.min(W, H) * (phone ? 0.36 : 0.3) * (far ? R(0.5, 0.65) : R(0.85, 1.1));
      const n0 = type === 'willow' ? 56 : type === 'silver' ? 64 : 60;
      const n = Math.max(18, Math.round(n0 * (far ? 0.6 : 1) * (phone ? 0.8 : 1)));
      if (starCount + n > budget()) return;
      const drag = type === 'willow' ? 0.962 : 0.955, v0 = base * (1 - drag);
      const life = type === 'willow' ? R(2.8, 3.4) : type === 'rose' ? R(1.8, 2.2) : R(2.0, 2.5);
      const wind = R(0.2, 0.8) * (Math.random() < 0.5 ? -1 : 1) * (base / 400), wide = R(1.02, 1.12), stars = [];
      for (let i = 0; i < n; i++) {
        const a = Math.random() * Math.PI * 2, z = Math.random() * 2 - 1, kind = Math.random();
        const spd = kind < 0.1 ? R(1.12, 1.22) : kind < 0.18 ? R(0.55, 0.75) : R(0.84, 1.04);
        const sp = Math.sqrt(Math.max(0, 1 - z * z)) * spd;
        stars.push({ x, y, vx: Math.cos(a) * v0 * sp * wide, vy: Math.sin(a) * v0 * sp, age: -Math.random() * 0.08,
          L: life * (kind >= 0.1 && kind < 0.18 ? 0.55 : R(0.75, 1.2)), drag, g: base * (type === 'willow' ? 0.0007 : 0.0004), wind,
          sz: (phone ? 8 : 10) * R(0.75, 1.25) * (far ? 0.8 : 1), hx: [x], hy: [y],
          N: Math.round(((phone ? 22 : 28) + R(0, 8)) * o.trailScale * (type === 'willow' ? 1.35 : 1)), ph: R(0, 6.28),
          crackle: type === 'silver' && Math.random() < 0.6, brocade: type === 'willow' ? (phone ? 0.25 : 0.4) : 0 });
      }
      starCount += n;
      shells.push({ type, stars, lw: far ? 0.5 : 1 });
      flashes.push({ x, y, r: base, t: 0, a: far ? 0.45 : 0.8 });
      if (sctx) for (let i = 0; i < (phone ? 3 : 5); i++) { const a = R(0, 6.28), d = base * R(0.05, 0.3);
        puffs.push({ x: x + Math.cos(a) * d, y: y + Math.sin(a) * d, r: base * R(0.12, 0.26), vx: R(-0.07, 0.07) + wind * 0.3, vy: R(-0.13, -0.05), t: 0, delay: R(0, 0.25) }); }
    }

    // batched draw lists (one stroke/fill per colour group per frame)
    const LINES = new Map(), DOTS = new Map();
    const pushLine = (key, col, a, w, pts) => { let e = LINES.get(key); if (!e) { e = { col, a, w, paths: [] }; LINES.set(key, e); } e.paths.push(pts); };
    const pushDot = (key, col, a, x, y, s) => { let e = DOTS.get(key); if (!e) { e = { col, a, pts: [] }; DOTS.set(key, e); } e.pts.push(x, y, s); };

    function frame(t) {
      raf = requestAnimationFrame(frame);
      if (!W || !H) { last = t; return; }
      const dt = Math.max(0, Math.min(0.033, last ? (t - last) / 1000 : 0)); last = t; const k60 = dt * 60;
      if (o.autoplay && t > nextAt && document.visibilityState !== 'hidden') {
        Math.random() < 0.3 ? salvo((R(2, 4)) | 0) : launch();
        nextAt = t + R(o.interval[0], o.interval[1]);
      }
      ctx.clearRect(0, 0, W, H);                       // nothing is ever left behind
      ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round'; ctx.lineJoin = 'round';

      for (let i = flashes.length - 1; i >= 0; i--) { const f = flashes[i]; f.t += dt; if (f.t > 0.22) { flashes.splice(i, 1); continue; }
        const q = Math.pow(1 - f.t / 0.22, 1.6), g = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.r * (0.06 + f.t * 0.7));
        g.addColorStop(0, `rgba(255,252,240,${0.85 * q * f.a})`); g.addColorStop(0.3, `rgba(255,236,200,${0.4 * q * f.a})`); g.addColorStop(1, 'rgba(255,220,180,0)');
        ctx.globalAlpha = 1; ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }

      // rockets: a bright head climbing, slowing near the top, with a short glittering trail
      for (let i = rockets.length - 1; i >= 0; i--) { const r = rockets[i]; r.t += dt;
        const k = Math.min(1, r.t / r.dur), e = 1 - Math.pow(1 - k, 2.4), x = r.x0 + (r.tx - r.x0) * e + Math.sin(k * 9) * 1.5, y = r.y0 + (r.ty - r.y0) * e;
        r.hx.push(x); r.hy.push(y); if (r.hx.length > 14) { r.hx.shift(); r.hy.shift(); }
        if (r.hx.length > 2) { const pts = []; for (let j = r.hx.length - 1; j >= 0; j--) pts.push(r.hx[j], r.hy[j]); pushLine('rk', '#ffe7bf', 0.45, phone ? 1.1 : 1.3, pts); }
        for (let j = 0; j < r.hx.length; j += 2) if (Math.random() < 0.6) pushDot('rkd', '#ffd99a', 0.7, r.hx[j] + R(-1, 1), r.hy[j] + R(0, 3), 1.3);
        ctx.globalAlpha = 0.95; const hs = phone ? 11 : 13; ctx.drawImage(HEADS.chrys, x - hs / 2, y - hs / 2, hs, hs);
        if (k >= 1) { rockets.splice(i, 1); burst(x, y, r.type, r.far); } }

      let light = 0;
      for (let s = shells.length - 1; s >= 0; s--) { const sh = shells[s], pal = PAL[sh.type]; let alive = 0;
        for (const p of sh.stars) { if (p.age > p.L + 0.35) continue; alive++;
          p.age += dt; if (p.age < 0) continue;
          if (p.age <= p.L) { const dr = Math.pow(p.drag, k60); p.vx *= dr; p.vy = p.vy * dr + p.g * k60; p.x += (p.vx + p.wind * 0.06) * k60; p.y += p.vy * k60;
            p.hx.push(p.x); p.hy.push(p.y); if (p.hx.length > p.N) { p.hx.shift(); p.hy.shift(); } }
          else { p.hx.shift(); p.hy.shift(); }
          const k = Math.min(1, p.age / p.L), fade = k < 0.62 ? 1 : Math.max(0, 1 - (k - 0.62) / 0.38), n = p.hx.length, fb = fade > 0.5 ? 1 : 0.5;
          if (n > 2) { const cut = [n - 1, Math.floor((n - 1) * 0.66), Math.floor((n - 1) * 0.33), 0];
            for (let q = 0; q < 3; q++) { const a0 = cut[q], a1 = cut[q + 1]; if (a0 - a1 < 1) continue; const pts = [];
              for (let j = a0; j >= a1; j--) pts.push(p.hx[j], p.hy[j]);
              pushLine(sh.type + q + fb, pal.line[q], (q === 0 ? 0.7 : q === 1 ? 0.38 : 0.15) * fb, (phone ? 1.15 : 1.45) * (q === 0 ? 1 : q === 1 ? 0.75 : 0.55), pts); } }
          for (let j = n - 1; j >= 0; j -= phone ? 2 : 1) { const u = (n - 1 - j) / p.N, a = fade * (1 - u) * R(0.35, 1);
            if (a < 0.06 || Math.random() < 0.12) continue; const b = u < 0.18 ? 0 : u < 0.45 ? 1 : u < 0.75 ? 2 : 3;
            pushDot(sh.type + 'g' + b, pal.tail[b], b === 0 ? 1 : b === 1 ? 0.85 : b === 2 ? 0.6 : 0.38, p.hx[j] + R(-0.4, 0.4), p.hy[j] + R(-0.4, 0.4), a > 0.6 ? 1.9 : 1.3); }
          if (p.age <= p.L) { const tw = 0.55 + 0.45 * Math.abs(Math.sin(p.age * 23 + p.ph)), z = p.sz * (0.6 + 0.4 * fade) * (Math.random() < 0.12 ? 1.4 : 1);
            ctx.globalAlpha = fade * tw; ctx.drawImage(HEADS[sh.type], p.x - z / 2, p.y - z / 2, z, z);
            if (p.brocade && k > 0.15 && glit.length < (phone ? 700 : 1600) && Math.random() < p.brocade) glit.push({ x: p.x, y: p.y, vx: p.vx * 0.12 + R(-0.25, 0.25), vy: p.vy * 0.12, age: 0, L: R(0.4, 1.2) }); }
          else if (p.crackle && !p.popped) { p.popped = 1; for (let c = 0; c < (phone ? 3 : 5); c++) glit.push({ x: p.x, y: p.y, vx: R(-1.6, 1.6), vy: R(-1.6, 1.6), age: 0, L: R(0.12, 0.3), pop: 1 }); }
          light += fade * (1 - k) * sh.lw; }
        if (!alive) { starCount -= sh.stars.length; shells.splice(s, 1); } }

      for (let i = glit.length - 1; i >= 0; i--) { const q = glit[i]; q.age += dt; if (q.age > q.L) { glit[i] = glit[glit.length - 1]; glit.pop(); continue; }
        q.vx *= 0.93; q.vy = q.vy * 0.93 + (q.pop ? 0 : 0.045 * k60); q.x += q.vx * k60; q.y += q.vy * k60;
        if (Math.random() < (q.pop ? 1 : 0.55) * (1 - q.age / q.L)) pushDot(q.pop ? 'pop' : (Math.random() < 0.3 ? 'gw' : 'gg'), q.pop ? '#ffffff' : (Math.random() < 0.3 ? '#fffbe8' : '#ffcd6e'), 1, q.x, q.y, q.pop ? 2.6 : (Math.random() < 0.15 ? 2.2 : 1.3)); }

      for (const e of LINES.values()) { ctx.globalAlpha = e.a; ctx.strokeStyle = e.col; ctx.lineWidth = e.w; ctx.beginPath();
        for (const pts of e.paths) { ctx.moveTo(pts[0], pts[1]); for (let j = 2; j < pts.length; j += 2) ctx.lineTo(pts[j], pts[j + 1]); } ctx.stroke(); }
      for (const e of DOTS.values()) { ctx.globalAlpha = e.a; ctx.fillStyle = e.col; ctx.beginPath();
        for (let j = 0; j < e.pts.length; j += 3) { const s = e.pts[j + 2]; ctx.rect(e.pts[j] - s / 2, e.pts[j + 1] - s / 2, s, s); } ctx.fill(); }
      LINES.clear(); DOTS.clear(); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';

      if (sctx) { sctx.clearRect(0, 0, W, H); const lit = Math.min(1, light / (phone ? 50 : 80));
        for (let i = puffs.length - 1; i >= 0; i--) { const s = puffs[i]; if (s.delay > 0) { s.delay -= dt; continue; } s.t += dt;
          if (s.t > 5) { puffs.splice(i, 1); continue; } s.x += s.vx * k60; s.y += s.vy * k60; s.r *= 1 + 0.0012 * k60;
          const a = Math.min(1, s.t * 4) * Math.max(0, 1 - s.t / 5) * 0.18, col = `${Math.round(170 + 80 * lit)},${Math.round(160 + 72 * lit)},${Math.round(165 + 45 * lit)}`;
          const g = sctx.createRadialGradient(s.x, s.y, 0, s.x, s.y, s.r); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(0.6, `rgba(${col},${a * 0.45})`); g.addColorStop(1, `rgba(${col},0)`);
          sctx.fillStyle = g; sctx.fillRect(s.x - s.r, s.y - s.r, s.r * 2, s.r * 2); } }
    }
    function play() { if (running || reduce) return; running = true; last = 0; nextAt = 0; raf = requestAnimationFrame(frame); }
    function pause() { running = false; cancelAnimationFrame(raf); }
    const onVis = () => { if (document.visibilityState === 'hidden') { last = 0; } };
    document.addEventListener('visibilitychange', onVis);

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
      launch((e.clientX - b.left) / b.width, Math.min(0.55, Math.max(0.08, (e.clientY - b.top) / b.height)));
      if (!running) play();
      if (o.onTap) o.onTap(e);
    };
    const tgt = o.tapTarget || canvas;
    if (o.interactive) { tgt.addEventListener('pointerdown', onDown, { passive: true }); tgt.addEventListener('pointerup', onTap); tgt.addEventListener('pointercancel', onCancel); }

    const ro = new ResizeObserver(size); ro.observe(canvas); size();
    if (!reduce && o.autoplay) { play(); setTimeout(() => salvo(o.openingSalvo), 200); }

    function destroy() {
      pause(); ro.disconnect(); document.removeEventListener('visibilitychange', onVis);
      tgt.removeEventListener('pointerdown', onDown); tgt.removeEventListener('pointerup', onTap); tgt.removeEventListener('pointercancel', onCancel);
      if (sc && sc.parentNode) sc.parentNode.removeChild(sc);
    }
    return { launch, salvo, play, pause, destroy };
  }
  root.RoyalFireworks = { mount };
})(window);
