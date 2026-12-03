// The finale's live sky (desktop only, loaded on demand): its own fireworks instance and the lantern swarm.
import { addEngine, addTask } from "@/lib/scheduler";
import { lanternSprite } from "@/lib/skyswarm";

const FW = {
  phone: { maxParticles: 600, trailScale: 0.7, maxDpr: 1, smoke: false, glow: false, interval: [1600, 3000], openingSalvo: 1, minY: 0.06, maxY: 0.3, titleBottom: 0, interactive: false },
  desktop: { interval: [1600, 3000], openingSalvo: 2, minY: 0.06, maxY: 0.3, titleBottom: 0, interactive: false },
};

// The finale's own RoyalFireworks instance (same /vendor/fireworks.js, reference options); paused while off screen.
export const mountFinaleFireworks = (canvas, section, phone) => {
  if (!window.RoyalFireworks) return null;
  const fw = window.RoyalFireworks.mount(canvas, phone ? FW.phone : FW.desktop);
  fw.pause();
  let on = false;
  const io = new IntersectionObserver(([e]) => ((on = e.isIntersecting), on ? fw.play() : fw.pause()));
  io.observe(section);
  const drop = addEngine("finale-fireworks", () => on, phone ? 1 : 2);
  return { fw, stop: () => (io.disconnect(), drop(), fw.pause(), fw.destroy && fw.destroy()) };
};

// Reference lantern swarm (opening sprite), drawn by the shared scheduler; stopped and cleared off screen.
export const mountSwarm = (canvas, section, phone) => {
  const g = canvas.getContext("2d");
  const L = Array.from({ length: phone ? 18 : 34 }, () => {
    const w = Math.round(8 + Math.random() ** 1.6 * (phone ? 34 : 50));
    return { s: lanternSprite(w), x: Math.random(), y: Math.random() * 1.1, v: (0.25 + Math.random() * 0.5) * (0.5 + w / 50), ph: Math.random() * 6.3, a: 0.55 + Math.random() * 0.45 };
  });
  let W = 0;
  let H = 0;
  const size = () => {
    const d = Math.min(window.devicePixelRatio || 1, phone ? 1 : 1.5);
    W = canvas.clientWidth;
    H = canvas.clientHeight;
    canvas.width = W * d;
    canvas.height = H * d;
    g.setTransform(d, 0, 0, d, 0, 0);
  };
  const ro = new ResizeObserver(size);
  ro.observe(canvas);
  size();
  const tick = (t) => {
    if (!W) return;
    g.clearRect(0, 0, W, H);
    for (const o of L) {
      o.y -= o.v / H;
      if (o.y < -0.15) {
        o.y = 1.1;
        o.x = Math.random();
      }
      const w = o.s.width / 2;
      g.globalAlpha = o.a * (0.85 + 0.15 * Math.sin(t / 180 + o.ph * 5));
      g.drawImage(o.s, o.x * W + Math.sin(t / 1600 + o.ph) * 8 - w, o.y * H, w * 2, o.s.height);
    }
  };
  const task = addTask({ name: "finale-lanterns", canvases: 1, el: section, tick, onStop: () => g.clearRect(0, 0, W, H) });
  return { count: L.length, stop: () => (task.remove(), ro.disconnect()) };
};

