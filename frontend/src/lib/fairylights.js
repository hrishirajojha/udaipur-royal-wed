import { addTask } from "@/lib/scheduler";

// Fairy lights on a strip-local canvas (scrolls natively with the strip); same drawing as the approved Stage A lights.
const TAU = Math.PI * 2;
const rand = (a, b) => a + Math.random() * (b - a);
const catenary = ([x1, y1, x2, y2, sag], step) => {
  const len = Math.hypot(x2 - x1, y2 - y1);
  const n = Math.max(4, Math.round(len / step));
  return Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n;
    return { x: x1 + (x2 - x1) * t, y: y1 + (y2 - y1) * t + sag * 4 * t * (1 - t), ph: Math.random() * TAU, sp: rand(1.2, 3.4), hue: Math.random() };
  });
};

// Art-pixel rows the lights occupy (with room for the glow).
export const lightsBand = (lights) => {
  const ys = lights.flatMap(([, y1, , y2, sag]) => [y1, y2, Math.max(y1, y2) + sag]);
  return [Math.min(...ys) - 40, Math.max(...ys) + 40];
};

export function fairyLights(canvas, lights, k, top) {
  const g = canvas.getContext("2d");
  const strings = lights.map((s) => catenary(s, 30));
  const lite = !!(window.__bootSky && window.__bootSky.lite);
  let w = 0;
  let h = 0;
  const size = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, lite ? 1 : 1.5);
    w = canvas.clientWidth;
    h = canvas.clientHeight;
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
  };
  const ro = new ResizeObserver(size);
  ro.observe(canvas);
  size();
  const X = (ax) => ax * k;
  const Y = (ay) => (ay - top) * k;
  const frame = (ms) => {
    const t = ms / 1000;
    g.clearRect(0, 0, w, h);
    g.globalCompositeOperation = "lighter";
    strings.forEach((bulbs) => {
      g.strokeStyle = "rgba(60,36,20,0.55)";
      g.lineWidth = Math.max(0.6, 1.4 * k);
      g.beginPath();
      bulbs.forEach((b, i) => (i ? g.lineTo(X(b.x), Y(b.y)) : g.moveTo(X(b.x), Y(b.y))));
      g.stroke();
      bulbs.forEach((b) => {
        const tw = 0.45 + 0.55 * Math.max(0, Math.sin(t * b.sp + b.ph)) ** 3;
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
    g.globalCompositeOperation = "source-over";
  };
  // Lite mode: only once the sky stack is hidden (phone budget: 2 live canvases).
  const B = window.__bootSky;
  const task = addTask({ name: "fairy-lights", canvases: 1, el: canvas, gate: !(lite && B.visible), tick: frame, onStop: () => g.clearRect(0, 0, w, h) });
  const onSky = (e) => lite && task.setGate(!e.detail);
  window.addEventListener("skyvisible", onSky);
  return () => {
    window.removeEventListener("skyvisible", onSky);
    ro.disconnect();
    task.remove();
  };
}
