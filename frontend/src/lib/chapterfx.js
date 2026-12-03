import { addTask } from "@/lib/scheduler";

// Quiet ambient life for the chapter backdrops. Everything is clipped below the copy, so nothing moving crosses the text.
const rnd = (a, b) => a + Math.random() * (b - a);
const TAU = Math.PI * 2;

const sprite = (r, stops) => {
  const c = document.createElement("canvas");
  c.width = c.height = r * 2;
  const g = c.getContext("2d");
  const gr = g.createRadialGradient(r, r, 0, r, r, r);
  stops.forEach(([o, col]) => gr.addColorStop(o, col));
  g.fillStyle = gr;
  g.fillRect(0, 0, r * 2, r * 2);
  return c;
};

let S = null;
const sprites = () => {
  if (S) return S;
  S = {
    fly: sprite(16, [[0, "rgba(255,246,170,1)"], [0.25, "rgba(226,240,120,0.8)"], [1, "rgba(200,230,90,0)"]]),
    spark: sprite(10, [[0, "rgba(255,244,214,1)"], [0.35, "rgba(242,190,90,0.85)"], [1, "rgba(242,169,59,0)"]]),
    glow: sprite(40, [[0, "rgba(255,190,90,0.55)"], [1, "rgba(242,140,40,0)"]]),
  };
  return S;
};

const COUNTS = {
  // [phone, desktop]: on phone only the hero motion (Reception's lanterns from the lake, max 12) stays (REQ-463)
  haldi: { petals: [0, 26] },
  mehendi: { butterflies: [0, 5], flies: [0, 14] },
  wedding: {},
  reception: { lanterns: [12, 20], flies: [0, 10] },
};
const PETALS = ["#F08A1C", "#FFC23D", "#FFF3D6", "#E86A10"];

export class ChapterFx {
  constructor(canvas, section, slug, phone) {
    this.c = canvas;
    this.g = canvas.getContext("2d");
    this.sec = section;
    this.slug = slug;
    this.n = Object.fromEntries(Object.entries(COUNTS[slug]).map(([k, v]) => [k, v[phone ? 0 : 1]]));
    this.list = [];
    this.raf = 0;
    this.peak = 0;
    this.frameNo = 0;
    // Phone budget (2 canvases): chapter ambient life yields while the finale is on screen.
    this.yieldTo = false;
    if (phone)
      window.addEventListener("finale-visible", (e) => {
        this.yieldTo = e.detail;
        const r = this.sec.getBoundingClientRect();
        if (e.detail) this.stop();
        else if (r.top < window.innerHeight && r.bottom > 0) this.start();
      });
  }

  size() {
    const dpr = 1;
    this.w = this.c.clientWidth;
    this.h = this.c.clientHeight;
    this.c.width = Math.round(this.w * dpr);
    this.c.height = Math.round(this.h * dpr);
    this.g.setTransform(dpr, 0, 0, dpr, 0, 0);
    this.measure();
  }

  // Copy bottom and the hero art box, in section coordinates.
  measure() {
    const s = this.sec.getBoundingClientRect();
    const copy = this.sec.querySelector(".ch-copy").getBoundingClientRect();
    const art = this.sec.querySelector(".ch-palm, .ch-palace, .ch-car") || this.sec.querySelector(".ch-hero");
    const a = art.getBoundingClientRect();
    this.cb = copy.bottom - s.top + 14;
    this.art = { x: a.left - s.left, y: a.top - s.top, w: a.width, h: a.height };
  }

  start() {
    if (this.task || this.yieldTo || !Object.values(this.n).some((v) => v > 0)) return;
    this.size();
    if (!this.list.length) this.seed();
    let prev = 0;
    const loop = (t) => {
      const dt = prev ? Math.min(0.05, (t - prev) / 1000) : 0.016;
      prev = t;
      if (++this.frameNo % 20 === 0) this.measure();
      this.frame(dt, t / 1000);
    };
    this.task = addTask({ name: `fx-${this.slug}`, canvases: 1, tick: loop });
  }

  stop() {
    if (this.task) this.task.remove();
    this.task = null;
    if (this.w) this.g.clearRect(0, 0, this.w, this.h);
  }

  count() {
    return this.list.length;
  }

  seed() {
    const { n, w, h } = this;
    const add = (kind, k, f) => {
      for (let i = 0; i < k; i++) this.list.push({ kind, ...f(i) });
    };
    if (n.petals) add("petal", n.petals, () => this.petal(rnd(this.cb, h)));
    if (n.butterflies) add("bfly", n.butterflies, (i) => ({ x: rnd(0, w), y: rnd(this.cb + 40, h), tx: 0, ty: 0, rest: 0, ph: rnd(0, TAU), hue: i % 2, next: rnd(0.5, 3) }));
    if (n.flies) add("fly", n.flies, () => ({ x: rnd(0, w), y: rnd(this.cb, h), ph: rnd(0, TAU), sp: rnd(0.4, 1) }));
    if (n.lanterns) add("lan", n.lanterns, (i) => this.lantern(i % 2, true));
  }

  petal(y) {
    return { x: rnd(-20, this.w + 40), y, vx: rnd(-26, -8), vy: rnd(14, 30), r: rnd(0, TAU), vr: rnd(-1.2, 1.2), s: rnd(4, 8), col: PETALS[Math.floor(rnd(0, PETALS.length))], ph: rnd(0, TAU) };
  }

  lantern(depth, anywhere) {
    const { art } = this;
    const water = art.y + art.h * 0.66;
    return { depth, x: art.x + rnd(0.06, 0.94) * art.w, y: anywhere ? rnd(this.cb + 20, water) : water + rnd(0, art.h * 0.2), vy: depth ? rnd(9, 14) : rnd(15, 22), s: depth ? rnd(4, 6) : rnd(7, 10), ph: rnd(0, TAU) };
  }

  frame(dt, t) {
    const { g, w, h, cb, art } = this;
    const sp = sprites();
    g.clearRect(0, 0, w, h);
    g.save();
    g.beginPath();
    g.rect(0, cb, w, h - cb);
    g.clip();
    this.list.forEach((p) => {
      if (p.kind === "petal") {
        p.x += (p.vx + Math.sin(t * 1.3 + p.ph) * 10) * dt;
        p.y += p.vy * dt;
        p.r += p.vr * dt;
        if (p.y > h + 12 || p.x < -24) Object.assign(p, this.petal(cb - 10));
        g.save();
        g.translate(p.x, p.y);
        g.rotate(p.r);
        g.scale(1, Math.abs(Math.cos(t * 2 + p.ph)) * 0.6 + 0.4);
        g.fillStyle = p.col;
        g.beginPath();
        g.ellipse(0, 0, p.s, p.s * 0.55, 0, 0, TAU);
        g.fill();
        g.restore();
      } else if (p.kind === "fly") {
        p.x += Math.cos(t * 0.5 * p.sp + p.ph) * 12 * dt;
        p.y += Math.sin(t * 0.7 * p.sp + p.ph * 2) * 9 * dt;
        if (this.slug === "reception") {
          const shore = art.y + art.h * 0.7;
          p.y += (shore + Math.sin(p.ph) * 14 - p.y) * 0.02;
          p.x = Math.min(art.x + art.w, Math.max(art.x, p.x));
        }
        const a = 0.35 + 0.65 * Math.max(0, Math.sin(t * 1.6 * p.sp + p.ph));
        g.globalAlpha = a;
        g.drawImage(sp.fly, p.x - 8, p.y - 8, 16, 16);
        g.globalAlpha = 1;
      } else if (p.kind === "lan") {
        p.y -= p.vy * dt;
        p.x += Math.sin(t * 0.6 + p.ph) * 4 * dt;
        if (p.y < cb - 10) Object.assign(p, this.lantern(p.depth, false));
        const fade = Math.min(1, (p.y - cb) / 60);
        g.globalAlpha = (p.depth ? 0.55 : 0.85) * fade;
        g.drawImage(sp.glow, p.x - p.s * 2.2, p.y - p.s * 2.2, p.s * 4.4, p.s * 4.4);
        g.fillStyle = p.depth ? "#E9A24A" : "#F2B45A";
        g.beginPath();
        g.ellipse(p.x, p.y, p.s * 0.55, p.s * 0.75, 0, 0, TAU);
        g.fill();
        g.globalAlpha = 1;
      } else if (p.kind === "bfly") this.butterfly(p, dt, t);
    });
    g.restore();
    const c = this.count();
    if (c > this.peak) this.peak = c;
  }

  butterfly(p, dt, t) {
    const { g, art, w, h, cb } = this;
    p.next -= dt;
    if (p.next <= 0) {
      const onHand = Math.random() < 0.55;
      const spots = [[0.3, 0.22], [0.6, 0.16], [0.48, 0.5], [0.72, 0.4], [0.36, 0.66], [0.58, 0.78]];
      const [sx, sy] = spots[Math.floor(rnd(0, spots.length))];
      p.tx = onHand ? art.x + sx * art.w : rnd(0.04, 0.96) * w;
      p.ty = Math.max(cb + 30, onHand ? art.y + sy * art.h : rnd(cb + 40, h * 0.92));
      p.rest = 0;
      p.resting = false;
      p.onHand = onHand;
      p.next = rnd(3.5, 6);
    }
    const dx = p.tx - p.x;
    const dy = p.ty - p.y;
    const d = Math.hypot(dx, dy);
    if (d > 3) {
      const v = Math.min(70, d * 1.4);
      p.x += (dx / d) * v * dt + Math.sin(t * 5 + p.ph) * 18 * dt;
      p.y += (dy / d) * v * dt + Math.cos(t * 6 + p.ph) * 14 * dt;
    } else p.resting = p.onHand;
    const flap = p.resting ? 0.25 + 0.15 * Math.sin(t * 2 + p.ph) : Math.abs(Math.sin(t * 14 + p.ph));
    const s = 15;
    g.save();
    g.translate(p.x, Math.max(cb + 12, p.y));
    g.rotate(Math.sin(t * 2 + p.ph) * 0.25);
    g.scale(0.25 + 0.75 * flap, 1);
    g.fillStyle = p.hue ? "#E883A6" : "#F09AB6";
    g.beginPath();
    g.ellipse(-s * 0.55, -s * 0.35, s * 0.6, s * 0.48, -0.5, 0, TAU);
    g.ellipse(s * 0.55, -s * 0.35, s * 0.6, s * 0.48, 0.5, 0, TAU);
    g.fill();
    g.fillStyle = "#D9A23A";
    g.beginPath();
    g.ellipse(-s * 0.4, s * 0.3, s * 0.36, s * 0.3, 0.4, 0, TAU);
    g.ellipse(s * 0.4, s * 0.3, s * 0.36, s * 0.3, -0.4, 0, TAU);
    g.fill();
    g.restore();
    g.fillStyle = "#3A1A10";
    g.fillRect(p.x - 0.8, Math.max(cb + 12, p.y) - s * 0.5, 1.6, s);
  }
}
