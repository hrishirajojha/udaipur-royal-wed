// Strip geometry. Positions in the config are in tile units (1 = one tile height from the strip top).
export const LAYOUT_QUERY = "(min-width: 900px) and (orientation: landscape) and (min-height: 500px), (min-width: 900px) and (orientation: landscape) and (pointer: fine)";

export const tileSrc = (cfg, n) => `${cfg.base}${cfg.file.replace("{n}", String(n).padStart(2, "0"))}`;

const clamp01 = (v) => Math.min(1, Math.max(0, v));
export { clamp01 };

export const tileHeights = (cfg) => cfg.tileHeights || Array.from({ length: cfg.tiles }, () => cfg.tileHeight);

export function computeLayout(cfg) {
  const vw = document.documentElement.clientWidth || window.innerWidth;
  const vh = window.innerHeight;
  const desktop = window.matchMedia(LAYOUT_QUERY).matches;
  const stripW = desktop ? vw : vw * (window.__butter ? cfg.butterWidth : cfg.phoneWidth);
  const k = stripW / cfg.tileWidth;
  const tileH = cfg.tileHeight * k;
  const artH = tileHeights(cfg).reduce((a, b) => a + b, 0);
  const stripH = artH * k;
  const auto = vh * (1 - cfg.domePeek) - cfg.domeTip * tileH;
  const manual = desktop ? cfg.desktopTopOffset : cfg.phoneTopOffset;
  const offset = typeof manual === "number" ? manual : desktop ? Math.min(0, auto) : auto;
  const y = (t) => offset + t * tileH;
  return {
    mode: desktop ? "desktop" : "mobile",
    vw,
    vh,
    stripW,
    k,
    artH,
    tileH,
    stripH,
    offset,
    ext: Math.max(0, offset),
    height: offset + stripH,
    y,
    domeTip: y(cfg.domeTip),
    dome: y(cfg.dome),
    courtyard: y(cfg.courtyard),
    carpet: y(cfg.carpet),
    // the sky stack fades over one screen once strip-01's opaque line (70%) is 60% up the screen
    skyFade: offset + 0.7 * tileH - 0.6 * vh,
  };
}

export const sectionAt = (cfg, L, s) => {
  const t = (s + L.vh / 2 - L.offset) / L.tileH;
  if (t >= cfg.carpet) return "carpet";
  const names = ["sky", "crown", "facade", "courtyard", "carpet"];
  return names[Math.max(0, Math.min(names.length - 1, Math.floor(t)))];
};
