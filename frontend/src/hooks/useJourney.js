import { useEffect, useRef } from "react";
import Lenis from "lenis";
import { clamp01 } from "@/lib/strip";
import { anchorLantern, GUEST_SPEED } from "@/lib/lanterns";
import { Fireworks } from "@/lib/fireworks";
import { ArtFx } from "@/lib/artfx";

const NAMES_SPEED = 0.7;
const MONO_RANGE = 0.32;
export const PARTICLE_CAP = { mobile: 100, desktop: 600 };

const monoParts = (inv) => {
  const paths = [...inv.querySelectorAll(".monogram-arch path")].map((p) => {
    const len = p.getTotalLength();
    p.style.strokeDasharray = `${len}`;
    return { p, len };
  });
  return { paths, text: inv.querySelector(".monogram-text"), rest: [inv.querySelector(".inv-label"), inv.querySelector(".foil-names")] };
};

const rangoliParts = (svg) => ({
  lines: [...svg.querySelectorAll(".rg-line")],
  motifs: [...svg.querySelectorAll(".rg-motif")].map((m) => ({ m, at: parseFloat(m.dataset.at), on: false })),
  glints: svg.querySelector(".glints"),
});

const setRangoli = (R, p) => {
  R.lines.forEach((l) => {
    l.style.strokeDasharray = "1 1";
    l.style.strokeDashoffset = `${(1 - p).toFixed(4)}`;
  });
  R.motifs.forEach((o) => {
    const on = p >= o.at;
    if (on !== o.on) {
      o.m.classList.toggle("on", on);
      o.on = on;
    }
  });
};

// One rAF loop: Lenis smoothing, parallax, sky deepening, detail layers, carpet moment, fireworks and sound zones.
export function useJourney({ cfg, L, reduced, items, refs, apiRef, ambientRef, openedRef }) {
  const lenisRef = useRef(null);
  const state = useRef({});
  state.current = { cfg, L, reduced, items };

  useEffect(() => {
    if (reduced) return undefined;
    const lenis = new Lenis({ lerp: 0.08, smoothWheel: true, syncTouch: false, autoRaf: false });
    if (document.documentElement.classList.contains("gate-locked")) lenis.stop();
    lenisRef.current = lenis;
    return () => {
      lenis.destroy();
      lenisRef.current = null;
    };
  }, [reduced]);

  useEffect(() => {
    const r = refs.current;
    const phone = state.current.L.mode === "mobile";
    const fw = !reduced && r.canvas ? new Fireworks(r.canvas, phone) : null;
    const art = !reduced && r.artCanvas ? new ArtFx(r.artCanvas, state.current.cfg.art, phone) : null;
    const cap = PARTICLE_CAP[state.current.L.mode];
    let mono = null;
    let R = null;
    let last = -1;
    let prevT = 0;
    let raf = 0;
    let peak = 0;
    let flown = false;
    let liveCount = 0;

    const anchors = () => {
      const { L: l, items: its, reduced: red } = state.current;
      const travelEnd = l.courtyard + 0.6 * l.tileH - l.vh * 0.5;
      return its.map((it) => anchorLantern(it, l, travelEnd, red));
    };
    let A = anchors();
    let layoutKey = null;

    const countLive = () => (fw ? fw.count() : 0) + (art ? art.count() : 0);

    const update = (s, force) => {
      const { L: l, reduced: red, cfg: c } = state.current;
      const key = `${l.vw}x${l.vh}:${l.offset}`;
      if (key !== layoutKey) {
        layoutKey = key;
        A = anchors();
        if (fw) fw.resize(l.vw, l.vh);
        if (art) art.resize(l.vw, l.vh);
        force = true;
      }
      if (!force && s === last) return;
      last = s;
      const vh = l.vh;
      if (r.names) r.names.style.transform = `translate3d(0,${(-s * (red ? 1 : NAMES_SPEED)).toFixed(1)}px,0)`;
      if (r.toran) r.toran.style.transform = `translate3d(0,${(red ? -s : -clamp01(s / (0.28 * vh)) * 110).toFixed(1)}px,0)`;
      if (r.sky) r.sky.style.opacity = (0.35 * clamp01(s / (0.25 * l.stripH))).toFixed(3);
      const { items: its } = state.current;
      for (let i = 0; i < its.length; i++) {
        const el = r.lanterns[i];
        if (!el) continue;
        const a = A[i];
        const y = a.base - s * a.speed;
        const on = y > -a.h - 30 && y < vh + 30;
        if (on !== el._on) {
          el.style.visibility = on ? "visible" : "hidden";
          el._on = on;
        }
        if (on) el.style.transform = `translate3d(${((its[i].x / 100) * l.vw - its[i].size / 2).toFixed(1)}px,${y.toFixed(1)}px,0)`;
      }
      if (r.guest) {
        const gs = red ? 1 : GUEST_SPEED;
        const cross = 0.45 * vh;
        const h = r.guest.offsetHeight;
        const y = l.dome - cross + (cross - s) * gs - h / 2 + (red ? cross : 0);
        r.guest.style.transform = `translate3d(${(l.vw * 0.5 - r.guest.offsetWidth / 2 + l.vw * 0.06).toFixed(1)}px,${y.toFixed(1)}px,0)`;
      }
      const domeY = l.dome - s;
      if (r.flock) {
        r.flock.style.transform = `translate3d(0,${(domeY - 0.12 * l.tileH).toFixed(1)}px,0)`;
        if (!flown && !red && openedRef.current && domeY < vh * 0.8 && domeY > 0) {
          flown = true;
          r.flock.classList.add("is-flying");
        }
      }
      if (r.art) {
        if (!R) R = rangoliParts(r.art);
        const start = l.y(c.carpetStart) - vh * 0.5;
        setRangoli(R, red ? 1 : clamp01((s - start) / (l.carpet - l.y(c.carpetStart))));
      }
      if (r.invitation) {
        if (!mono) mono = monoParts(r.invitation);
        const p = red ? 1 : clamp01((vh * 0.5 - (l.carpet - s)) / (MONO_RANGE * vh));
        const draw = clamp01(p / 0.5);
        mono.paths.forEach(({ p: path, len }) => {
          path.style.strokeDashoffset = `${(len * (1 - draw)).toFixed(2)}`;
        });
        if (mono.text) mono.text.style.opacity = clamp01((p - 0.5) / 0.2).toFixed(3);
        const o = clamp01((p - 0.7) / 0.3);
        mono.rest.forEach((el) => {
          if (!el) return;
          el.style.opacity = o.toFixed(3);
          el.style.transform = `translate3d(0,${((1 - o) * 18).toFixed(1)}px,0)`;
        });
        r.invitation.dataset.monogram = p >= 1 ? "complete" : p > 0 ? "drawing" : "idle";
      }
      const amb = ambientRef.current;
      if (amb && amb.on) {
        const skyW = clamp01(1 - s / (l.dome - vh * 0.2));
        const top = (s - l.offset) / l.k;
        const bot = top + vh / l.k;
        const [f0, f1] = c.art.forecourt;
        const waterW = clamp01(Math.min(bot - f0, f1 + 400 - top) / (vh / l.k / 2));
        amb.zones(skyW, waterW);
        if (domeY < vh * 0.55 && domeY > 0) amb.dhol();
      }
    };

    const loop = (t) => {
      if (document.hidden) {
        raf = 0;
        return;
      }
      const dt = prevT ? Math.min(0.05, (t - prevT) / 1000) : 0.016;
      prevT = t;
      if (lenisRef.current) lenisRef.current.raf(t);
      const s = window.scrollY;
      update(s, false);
      const { L: l } = state.current;
      liveCount = countLive();
      const room = cap - liveCount;
      if (art) art.frame(dt, s, l, room);
      if (fw) {
        const top = l.domeTip - s;
        fw.frame(dt, { x: l.vw / 2, top }, top < l.vh * 0.98 && l.dome + 0.35 * l.tileH - s > 0, cap - countLive(), s);
      }
      liveCount = countLive();
      if (liveCount > peak) peak = liveCount;
      raf = requestAnimationFrame(loop);
    };
    const onVis = () => {
      if (document.hidden) {
        if (ambientRef.current) ambientRef.current.pause();
        return;
      }
      if (ambientRef.current) ambientRef.current.resume();
      if (!raf) {
        prevT = 0;
        raf = requestAnimationFrame(loop);
      }
    };
    document.addEventListener("visibilitychange", onVis);
    raf = requestAnimationFrame(loop);
    apiRef.current = {
      update: (s) => update(s, true),
      lenis: () => lenisRef.current,
      launch: (x, y) => fw && fw.launch(x, y, cap - countLive()),
      trail: (x, y) => art && art.addTrail(x, y, cap - countLive()),
      particles: () => ({ live: countLive(), peak, cap }),
      running: () => raf !== 0,
    };
    return () => {
      cancelAnimationFrame(raf);
      document.removeEventListener("visibilitychange", onVis);
    };
  }, [reduced, refs, apiRef, ambientRef, openedRef, L.mode]);

  return lenisRef;
}
