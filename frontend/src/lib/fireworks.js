// Round peony bursts on a canvas: radial sparks with drag, gravity and fading trails.
const COLORS = [
  [242, 196, 107],
  [247, 235, 211],
  [242, 169, 59],
  [232, 106, 154],
  [194, 64, 111],
];

export class Fireworks {
  constructor(canvas, phone) {
    this.c = canvas;
    this.phone = phone;
    this.g = canvas.getContext("2d");
    this.bursts = [];
    this.next = 0.4;
    this.dirty = false;
  }

  resize(w, h) {
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    this.w = w;
    this.h = h;
    this.c.width = Math.round(w * dpr);
    this.c.height = Math.round(h * dpr);
    this.g.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  spawn(cx, cy, scale) {
    const col = COLORS[Math.floor(Math.random() * COLORS.length)];
    const alt = COLORS[Math.floor(Math.random() * COLORS.length)];
    const n = this.phone ? 30 + Math.floor(Math.random() * 10) : 54 + Math.floor(Math.random() * 26);
    const v = (110 + Math.random() * 70) * scale;
    const sparks = [];
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + Math.random() * 0.05;
      const sp = v * (0.86 + Math.random() * 0.14);
      sparks.push({ x: 0, y: 0, px: 0, py: 0, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, c: i % 3 === 0 ? alt : col });
    }
    this.bursts.push({ cx, cy: cy + (this.s || 0), t: 0, life: 1.7 + Math.random() * 0.6, sparks });
  }

  count() {
    return this.bursts.reduce((n, b) => n + b.sparks.length, 0);
  }

  launch(x, y, room) {
    if (room < (this.phone ? 30 : 54)) return;
    this.spawn(x, y, Math.min(1.25, Math.max(0.7, Math.min(this.w, 900) / 700)));
  }

  // anchor: { x, top } dome centre x and dome-tip y on screen; active: dome is on screen
  frame(dt, anchor, active, room = Infinity, s = 0) {
    const g = this.g;
    this.s = s;
    if (!active && !this.bursts.length) {
      if (this.dirty) g.clearRect(0, 0, this.w, this.h);
      this.dirty = false;
      return;
    }
    this.next -= dt;
    if (active && this.next <= 0 && this.bursts.length < (this.phone ? 2 : 4) && room >= (this.phone ? 40 : 80)) {
      const side = Math.random() < 0.5 ? -1 : 1;
      const span = Math.min(this.w, 900);
      const x = anchor.x + side * span * (0.12 + Math.random() * 0.3);
      const y = Math.min(this.h * 0.62, Math.max(this.h * 0.12, anchor.top - this.h * (0.04 + Math.random() * 0.3)));
      this.spawn(x, y, Math.min(1.25, Math.max(0.7, span / 700)));
      this.next = 0.7 + Math.random() * 0.8;
    }
    g.clearRect(0, 0, this.w, this.h);
    g.globalCompositeOperation = "lighter";
    g.lineCap = "round";
    this.bursts = this.bursts.filter((b) => {
      b.t += dt;
      const k = b.t / b.life;
      if (k >= 1) return false;
      const alpha = (1 - k) * (1 - k);
      const cy = b.cy - this.s;
      const drag = Math.pow(0.18, dt);
      g.lineWidth = 2.2 * (1 - k * 0.5);
      for (const s of b.sparks) {
        s.px = s.x;
        s.py = s.y;
        s.vx *= drag;
        s.vy = s.vy * drag + 60 * dt;
        s.x += s.vx * dt;
        s.y += s.vy * dt;
        g.strokeStyle = `rgba(${s.c[0]},${s.c[1]},${s.c[2]},${alpha})`;
        g.beginPath();
        g.moveTo(b.cx + s.px - (s.x - s.px) * 3, cy + s.py - (s.y - s.py) * 3);
        g.lineTo(b.cx + s.x, cy + s.y);
        g.stroke();
      }
      if (b.t < 0.18) {
        g.fillStyle = `rgba(247,235,211,${0.5 * (1 - b.t / 0.18)})`;
        g.beginPath();
        g.arc(b.cx, cy, 14, 0, Math.PI * 2);
        g.fill();
      }
      return true;
    });
    g.globalCompositeOperation = "source-over";
    this.dirty = true;
  }
}
