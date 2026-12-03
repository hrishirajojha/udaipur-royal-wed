// One shared requestAnimationFrame for the whole site (REQ-458). Tasks run only while their element is near the
// viewport (IntersectionObserver, 20% margin) and their gate is open; a stopped task clears its canvas.
const tasks = new Set();
const engines = new Set();
let raf = 0;

const loop = (t) => {
  raf = 0;
  if (document.hidden) return;
  let any = false;
  tasks.forEach((k) => {
    if (!k.on) return;
    any = true;
    k.tick(t);
  });
  if (any) raf = requestAnimationFrame(loop);
};
const wake = () => {
  if (!raf && !document.hidden) raf = requestAnimationFrame(loop);
};
document.addEventListener("visibilitychange", wake);

export function addTask({ name, tick, canvases = 0, el = null, gate = true, onStop }) {
  const k = { name, tick, canvases, on: false, vis: !el, gate };
  const update = () => {
    const on = k.vis && k.gate;
    if (on === k.on) return;
    k.on = on;
    if (on) wake();
    else if (onStop) onStop();
  };
  tasks.add(k);
  const io = el && new IntersectionObserver(([e]) => ((k.vis = e.isIntersecting), update()), { rootMargin: "20% 0px" });
  if (io) io.observe(el);
  update();
  return {
    setGate: (g) => ((k.gate = g), update()),
    isOn: () => k.on,
    remove: () => {
      if (io) io.disconnect();
      tasks.delete(k);
      if (k.on && onStop) onStop();
    },
  };
}

// Fireworks engines keep their own loop; they are counted here and driven with play()/pause().
export const addEngine = (name, playing, canvases) => {
  const e = { name, playing, canvases };
  engines.add(e);
  return () => engines.delete(e);
};

export const loopsNow = () => {
  const live = [...tasks].filter((k) => k.on);
  const eng = [...engines].filter((e) => e.playing());
  return {
    loops: (live.length ? 1 : 0) + eng.length,
    canvases: live.reduce((a, k) => a + k.canvases, 0) + eng.reduce((a, e) => a + e.canvases, 0),
    tasks: live.map((k) => k.name),
    engines: eng.map((e) => e.name),
  };
};
