// Procedural turmeric splatters: noisy blob, radial arms, satellites and growing drips. No two alike.
const rand = (a, b) => a + Math.random() * (b - a);
const COLORS = [
  [232, 180, 0],
  [242, 169, 59],
  [245, 194, 27],
  [224, 160, 8],
  [236, 150, 30],
];

const smoothPath = (g, pts) => {
  const n = pts.length;
  g.beginPath();
  const mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  let m = mid(pts[n - 1], pts[0]);
  g.moveTo(m[0], m[1]);
  for (let i = 0; i < n; i++) {
    const p = pts[i];
    m = mid(p, pts[(i + 1) % n]);
    g.quadraticCurveTo(p[0], p[1], m[0], m[1]);
  }
  g.closePath();
};

const fillStyle = (g, x, y, r, c, a) => {
  const grd = g.createRadialGradient(x, y, r * 0.1, x, y, r * 1.25);
  grd.addColorStop(0, `rgba(${c[0]},${c[1]},${c[2]},${a * 0.62})`);
  grd.addColorStop(0.75, `rgba(${c[0]},${c[1]},${c[2]},${a * 0.8})`);
  grd.addColorStop(1, `rgba(${Math.round(c[0] * 0.86)},${Math.round(c[1] * 0.78)},${c[2]},${a})`);
  return grd;
};

export function makeSplat(x, y, scale) {
  const c = COLORS[Math.floor(Math.random() * COLORS.length)].map((v, i) => Math.max(0, Math.min(255, v + rand(-10, 10) * (i === 2 ? 0.5 : 1))));
  const r0 = rand(26, 54) * scale;
  const n = Math.round(rand(26, 40));
  const harm = [2, 3, 4, 5, 7, 9].map((k) => [k, rand(0, 0.16) / Math.sqrt(k - 1), rand(0, 6.28)]);
  const arms = Array.from({ length: Math.round(rand(3, 9)) }, () => [rand(0, 6.28), rand(0.1, 0.22), rand(1.25, 2.1)]);
  const pts = [];
  for (let i = 0; i < n; i++) {
    const th = (i / n) * Math.PI * 2;
    let r = 1;
    harm.forEach(([k, a, ph]) => {
      r += a * Math.sin(k * th + ph);
    });
    arms.forEach(([at, w, len]) => {
      const d = Math.atan2(Math.sin(th - at), Math.cos(th - at));
      r += (len - 1) * Math.exp(-(d * d) / (2 * w * w * 0.25));
    });
    pts.push([x + Math.cos(th) * r0 * r, y + Math.sin(th) * r0 * r * rand(0.9, 1.02)]);
  }
  const drops = Array.from({ length: Math.round(rand(6, 20)) }, () => {
    const arm = Math.random() < 0.6 ? arms[Math.floor(Math.random() * arms.length)] : null;
    const th = arm ? arm[0] + rand(-0.25, 0.25) : rand(0, 6.28);
    const dist = r0 * (arm ? arm[2] + rand(0.15, 1.1) : rand(1.2, 2.6));
    return { x: x + Math.cos(th) * dist, y: y + Math.sin(th) * dist, rx: rand(1.2, 6.5) * scale, stretch: rand(1, 2.6), th };
  });
  const bottom = pts.filter((p) => p[1] > y + r0 * 0.5 && Math.abs(p[0] - x) < r0 * 0.9);
  const drips = Array.from({ length: Math.min(bottom.length, Math.round(rand(1, 4.4))) }, () => {
    const p = bottom[Math.floor(Math.random() * bottom.length)];
    return { x: p[0] + rand(-3, 3), y: p[1] - 4 * scale, w: rand(2.6, 7.5) * scale, len: rand(24, 120) * scale, speed: rand(30, 75) * scale, cur: 0, done: false };
  });
  return { c, a: rand(0.68, 0.86), x, y, r0, pts, drops, drips };
}

export function drawSplat(g, s) {
  const { c, a } = s;
  g.save();
  g.globalCompositeOperation = "multiply";
  g.fillStyle = fillStyle(g, s.x, s.y, s.r0 * 1.4, c, a);
  smoothPath(g, s.pts);
  g.fill();
  g.globalAlpha = 0.35;
  g.lineWidth = 1.2;
  g.strokeStyle = `rgb(${Math.round(c[0] * 0.8)},${Math.round(c[1] * 0.68)},0)`;
  g.stroke();
  g.globalAlpha = 1;
  g.fillStyle = `rgba(${c[0]},${c[1]},${c[2]},${a})`;
  s.drops.forEach((d) => {
    g.beginPath();
    g.ellipse(d.x, d.y, d.rx * d.stretch, d.rx, d.th, 0, Math.PI * 2);
    g.fill();
  });
  g.restore();
}

// Grows drips by the frame; returns true while any drip is still running.
export function growDrips(g, s, dt) {
  let live = false;
  g.save();
  g.globalCompositeOperation = "multiply";
  g.fillStyle = `rgba(${s.c[0]},${s.c[1]},${s.c[2]},${s.a})`;
  s.drips.forEach((d) => {
    if (d.done) return;
    const prev = d.cur;
    d.speed *= 1 - dt * 0.9;
    d.cur = Math.min(d.len, d.cur + Math.max(6, d.speed) * dt);
    const w = d.w * (1 - (d.cur / d.len) * 0.35);
    g.fillRect(d.x - w / 2, d.y + prev, w, d.cur - prev + 0.01);
    if (d.cur >= d.len) {
      d.done = true;
      g.beginPath();
      g.ellipse(d.x, d.y + d.len, w * 0.85, w * 1.05, 0, 0, Math.PI * 2);
      g.fill();
    } else live = true;
  });
  g.restore();
  return live;
}
