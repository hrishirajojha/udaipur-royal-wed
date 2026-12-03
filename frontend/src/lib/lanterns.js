// Deterministic lantern field: 3 depth layers spread from the sky down to the courtyard.
export const LANTERN_LAYERS = [
  { name: "back", count: 14, speed: 0.85, size: [26, 44] },
  { name: "mid", count: 12, speed: 1.15, size: [52, 78] },
  { name: "front", count: 8, speed: 1.5, size: [90, 150] },
];
export const PHONE_SHARE = 0.6;
export const GUEST_SPEED = 1.08;

const rng = (seed) => () => {
  seed = (seed * 1664525 + 1013904223) % 4294967296;
  return seed / 4294967296;
};

// First-screen lanterns: [layer, x%, y-fraction of viewport]
const OPENERS = [
  ["back", 14, 0.42],
  ["mid", 84, 0.5],
  ["back", 70, 0.34],
  ["mid", 22, 0.62],
];

export function makeLanterns(phone) {
  const r = rng(phone ? 41 : 97);
  const out = [];
  LANTERN_LAYERS.forEach((layer) => {
    const n = Math.round(layer.count * (phone ? PHONE_SHARE : 1) * 0.5);
    const openers = OPENERS.filter((o) => o[0] === layer.name);
    for (let i = 0; i < n; i++) {
      const op = openers[i];
      out.push({
        layer: layer.name,
        speed: layer.speed,
        size: Math.round(layer.size[0] + r() * (layer.size[1] - layer.size[0])),
        x: op ? op[1] : 4 + r() * 92,
        y: op ? op[2] : 0.08 + r() * 0.84,
        at: op ? 0 : (i + 0.2 + r() * 0.6) / n,
        opener: Boolean(op),
        dur: 12 + r() * 8,
        delay: -r() * 20,
        swayDur: 5 + r() * 4,
      });
    }
  });
  return out;
}

// Page-space anchor so the lantern sits at y*vh on screen when scroll reaches its slot.
export function anchorLantern(it, L, travelEnd, reduced) {
  const speed = reduced ? 1 : it.speed;
  const first = (1.2 * L.vh) / speed;
  const s0 = it.opener ? 0 : first + it.at * Math.max(0, travelEnd - first);
  return { speed, base: it.y * L.vh + s0 * speed, h: it.size * 1.3 };
}
