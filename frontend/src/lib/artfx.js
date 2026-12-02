// Canvas layers drawn in strip-art pixel space (1792-wide art): fairy lights, fountain, gold dust, petal rain, cursor petals.
const TAU = Math.PI * 2;
const PETAL_COLORS = ["#F2A93B", "#E8892B", "#F7C35A", "#C2406F", "#E86A9A"];
const rand = (a, b) => a + Math.random() * (b - a);

const catenary = ([x1, y1, x2, y2, sag], step) => {
  const len = Math.hypot(x2 - x1, y2 - y1);
  const n = Math.max(4, Math.round(len / step));
  return Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n;
    return { x: x1 + (x2 - x1) * t, y: y1 + (y2 - y1) * t + sag * 4 * t * (1 - t), ph: Math.random() * TAU, sp: rand(1.2, 3.4), hue: Math.random() };
  });
};

export class ArtFx {
  constructor(canvas, A, phone) {
    this.c = canvas;
    this.g = canvas.getContext("2d");
    this.A = A;
    this.phone = phone;
    this.strings = A.lights.map((s) => catenary(s, 30));
    this.dust = Array.from({ length: phone ? 22 : 56 }, () => ({ x: Math.random(), y: Math.random(), vx: rand(-6, 6), vy: rand(-10, -3), r: rand(0.6, 1.6), ph: Math.random() * TAU }));
    this.drops = [];
    this.rings = [];
    this.ringT = 0;
    this.poolPetals = Array.from({ length: phone ? 4 : 7 }, (_, i) => ({ a: (i / 7) * TAU, r: rand(0.35, 0.85), w: rand(0.04, 0.09) * (Math.random() < 0.5 ? -1 : 1), c: PETAL_COLORS[i % 5], rot: Math.random() * TAU }));
    this.rain = [];
    this.settled = [];
    this.trail = [];
    this.t = 0;
  }

  resize(w, h) {
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    this.w = w;
    this.h = h;
    this.c.width = Math.round(w * dpr);
    this.c.height = Math.round(h * dpr);
    this.g.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  count() {
    return this.dust.length + this.drops.length + this.rings.length + this.poolPetals.length + this.rain.length + this.settled.length + this.trail.length;
  }

  addTrail(x, y, room) {
    if (room < 1 || this.trail.length > 18) return;
    this.trail.push({ x, y, vx: rand(-30, 30), vy: rand(-20, 10), life: 0.9, t: 0, c: PETAL_COLORS[Math.floor(Math.random() * 5)], rot: Math.random() * TAU });
  }

  carpetHalf(y) {
    const [[x0, y0], [x1, y1]] = this.A.carpetEdge;
    const t = Math.min(1, Math.max(0, (y - y0) / (y1 - y0)));
    return this.A.axis - (x0 + (x1 - x0) * t);
  }

  petal(g, x, y, s, rot, c, a) {
    g.save();
    g.translate(x, y);
    g.rotate(rot);
    g.globalAlpha = a;
    g.fillStyle = c;
    g.beginPath();
    g.ellipse(0, 0, s, s * 0.58, 0, 0, TAU);
    g.fill();
    g.restore();
  }

  frame(dt, s, L, room) {
    const g = this.g;
    const A = this.A;
    this.t += dt;
    const k = L.stripW / 1792;
    const ox = (L.vw - L.stripW) / 2;
    const oy = L.offset - s;
    const X = (ax) => ox + ax * k;
    const Y = (ay) => oy + ay * k;
    const onScreen = (a, b) => Y(b) > -40 && Y(a) < this.h + 40;
    g.clearRect(0, 0, this.w, this.h);

    // Fairy lights
    g.globalCompositeOperation = "lighter";
    this.strings.forEach((bulbs) => {
      const ys = bulbs.map((b) => b.y);
      if (!onScreen(Math.min(...ys), Math.max(...ys))) return;
      g.strokeStyle = "rgba(60,36,20,0.55)";
      g.lineWidth = Math.max(0.6, 1.4 * k);
      g.beginPath();
      bulbs.forEach((b, i) => (i ? g.lineTo(X(b.x), Y(b.y)) : g.moveTo(X(b.x), Y(b.y))));
      g.stroke();
      bulbs.forEach((b) => {
        const tw = 0.45 + 0.55 * Math.max(0, Math.sin(this.t * b.sp + b.ph)) ** 3;
        const r = Math.max(1.1, 3.2 * k);
        g.fillStyle = `rgba(255,${b.hue > 0.7 ? 170 : 206},${b.hue > 0.7 ? 120 : 130},${0.16 * tw})`;
        g.beginPath();
        g.arc(X(b.x), Y(b.y) + r, r * 3.2, 0, TAU);
        g.fill();
        g.fillStyle = `rgba(255,236,190,${0.55 + 0.45 * tw})`;
        g.beginPath();
        g.arc(X(b.x), Y(b.y) + r, r, 0, TAU);
        g.fill();
      });
    });

    // Fountain: droplet arcs, ripple rings, petals on the pool
    const F = A.fountain;
    const P = F.pool;
    if (onScreen(F.top, P.cy + P.ry)) {
      const per = this.phone ? 4 : 8;
      if (this.drops.length < F.arcs.length * 2 * per && room > 0) {
        const arc = F.arcs[Math.floor(Math.random() * F.arcs.length)];
        this.drops.push({ arc, side: Math.random() < 0.5 ? -1 : 1, t: 0, dur: rand(0.7, 1.05) });
      }
      g.fillStyle = "rgba(220,240,255,0.85)";
      this.drops = this.drops.filter((d) => {
        d.t += dt / d.dur;
        if (d.t >= 1) return false;
        const [[fx, fy], [tx, ty], lift] = d.arc;
        const ax = A.axis + d.side * (fx + (tx - fx) * d.t);
        const ay = fy + (ty - fy) * d.t - lift * 4 * d.t * (1 - d.t);
        g.beginPath();
        g.arc(X(ax), Y(ay), Math.max(1, 2.6 * k), 0, TAU);
        g.fill();
        return true;
      });
      this.ringT -= dt;
      if (this.ringT <= 0) {
        this.rings.push({ t: 0 });
        this.ringT = 1.5;
      }
      g.lineWidth = Math.max(0.8, 2.2 * k);
      this.rings = this.rings.filter((r) => {
        r.t += dt / 2.6;
        if (r.t >= 1) return false;
        g.strokeStyle = `rgba(235,248,255,${0.6 * (1 - r.t)})`;
        g.beginPath();
        g.ellipse(X(A.axis), Y(P.cy), P.rx * k * (0.12 + 0.85 * r.t), P.ry * k * (0.12 + 0.85 * r.t), 0, 0, TAU);
        g.stroke();
        return true;
      });
      g.globalCompositeOperation = "source-over";
      this.poolPetals.forEach((p) => {
        p.a += p.w * dt;
        p.rot += dt * 0.2;
        const px = A.axis + Math.cos(p.a) * P.rx * p.r * 0.9;
        const py = P.cy + Math.sin(p.a) * P.ry * p.r * 0.8;
        this.petal(g, X(px), Y(py), Math.max(2.5, 9 * k), p.rot, p.c, 0.9);
      });
      g.globalCompositeOperation = "lighter";
    } else {
      this.drops.length = 0;
    }

    // Gold dust at 25%, sparse, through the whole page
    {
      g.fillStyle = "#F2C46B";
      g.globalAlpha = 0.25;
      this.dust.forEach((d) => {
        d.x = (d.x + (d.vx * dt) / this.w + 1) % 1;
        d.y = (d.y + (d.vy * dt) / this.h + 1) % 1;
        g.beginPath();
        g.arc(d.x * this.w, d.y * this.h, d.r * (0.7 + 0.3 * Math.sin(this.t * 2 + d.ph)), 0, TAU);
        g.fill();
      });
      g.globalAlpha = 1;
    }
    g.globalCompositeOperation = "source-over";

    // Petal rain from the forecourt that settles on the carpet
    const viewTop = (s - L.offset) / k;
    const viewBot = viewTop + L.vh / k;
    const forecourt = viewBot > A.forecourt[0] && viewTop < A.forecourt[1] + 200;
    const maxRain = this.phone ? 16 : 36;
    if (forecourt && this.rain.length < maxRain && room > 0 && Math.random() < dt * (this.phone ? 7 : 14)) {
      const visHalf = Math.min(L.stripW, L.vw) / k / 2;
      const restY = rand(A.carpetRest[0], A.carpetRest[1]);
      const half = Math.max(40, Math.min(this.carpetHalf(restY), visHalf) - 30);
      this.rain.push({ x: A.axis + rand(-visHalf, visHalf), y: viewTop - 20, tx: A.axis + rand(-half, half), restY, vy: rand(55, 85) / k, ph: Math.random() * TAU, rot: Math.random() * TAU, c: PETAL_COLORS[Math.floor(Math.random() * 5)] });
    }
    const maxSettled = this.phone ? 26 : 70;
    this.rain = this.rain.filter((p) => {
      p.y += p.vy * dt;
      p.x += (p.tx - p.x) * Math.min(1, dt * 0.35) + Math.sin(this.t * 2 + p.ph) * 12 * dt;
      p.rot += dt * 1.6;
      if (p.y >= p.restY) {
        this.settled.push({ x: p.x, y: p.restY, rot: p.rot, c: p.c });
        if (this.settled.length > maxSettled) this.settled.shift();
        return false;
      }
      if (Y(p.y) > this.h + 40) return false;
      this.petal(g, X(p.x), Y(p.y), Math.max(3, 10 * k), p.rot, p.c, 0.95);
      return true;
    });
    this.settled.forEach((p) => {
      if (Y(p.y) > -20 && Y(p.y) < this.h + 20) this.petal(g, X(p.x), Y(p.y), Math.max(3, 10 * k), p.rot, p.c, 0.92);
    });

    // Cursor petals (screen space)
    this.trail = this.trail.filter((p) => {
      p.t += dt;
      if (p.t >= p.life) return false;
      p.vy += 90 * dt;
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      p.rot += dt * 3;
      this.petal(g, p.x, p.y, 5, p.rot, p.c, 1 - p.t / p.life);
      return true;
    });
  }
}
