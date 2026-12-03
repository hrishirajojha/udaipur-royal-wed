import { useEffect, useRef } from "react";
import Lenis from "lenis";
import { clamp01 } from "@/lib/strip";
import { anchorLantern, GUEST_SPEED } from "@/lib/lanterns";
import { ArtFx } from "@/lib/artfx";
import { addTask } from "@/lib/scheduler";

const NAMES_SPEED = 0.7;
const MONO_RANGE = 0.32;
export const PARTICLE_CAP = { mobile: 100, desktop: 600 };

const monoParts = (inv) => {
  const paths = [...inv.querySelectorAll(".monogram-arch path")].map((p) => {
    const len = p.getTotalLength();
    p.style.strokeDasharray = `${len}`;
    return { p, len };
  });
  return { paths, text: inv.querySelector(".monogram-text"), rest: [".inv-label", ".foil-names", ".inv-lede", ".inv-meta"].map((q) => inv.querySelector(q)) };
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
export function useJourney({ cfg, L, reduced, items, refs, apiRef, openedRef, coverRef }) {
  const lenisRef = useRef(null);
  const state = useRef({});
  state.current = { cfg, L, reduced, items };

  useEffect(() => {
    // Touch devices scroll natively; Lenis smooths desktop wheels only (REQ-535).
    if (reduced || window.matchMedia("(pointer: coarse)").matches || navigator.maxTouchPoints > 0) return undefined;
    const lenis = new Lenis({ lerp: 0.08, smoothWheel: true, syncTouch: false, autoRaf: false });
    lenisRef.current = lenis;
    return () => {
      lenis.destroy();
      lenisRef.current = null;
    };
  }, [reduced]);

  useEffect(() => {
    const r = refs.current;
    const phone = state.current.L.mode === "mobile";
    const art = !reduced && r.artCanvas ? new ArtFx(r.artCanvas, state.current.cfg.art, phone) : null;
    // The viewport canvas sizes to its own CSS box (fixed layer), never to innerHeight or the page (REQ-494).
    const artRO = art && new ResizeObserver(() => art.resize(r.artCanvas.clientWidth, r.artCanvas.clientHeight));
    if (artRO) artRO.observe(r.artCanvas);
    const cap = PARTICLE_CAP[state.current.L.mode];
    let mono = null;
    let R = null;
    let last = -1;
    let prevT = 0;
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

    let covered = false;
    const countLive = () => (covered ? 0 : art ? art.count() : 0);

    const update = (s, force) => {
      const { L: l, reduced: red, cfg: c } = state.current;
      const key = `${l.vw}x${l.vh}:${l.offset}`;
      if (key !== layoutKey) {
        layoutKey = key;
        A = anchors();
        force = true;
      }
      if (!force && s === last) return;
      last = s;
      const vh = l.vh;
      if (r.names) r.names.style.transform = `translate3d(0,${(-s * (red ? 1 : NAMES_SPEED)).toFixed(1)}px,0)`;
      // The scroll cue fades out on the first scroll and stays gone.
      if (r.bottom && s > 2 && !r.bottom.classList.contains("is-gone")) r.bottom.classList.add("is-gone");
      // One owner for the sky stack's fade, visibility and pause/play.
      const B = window.__bootSky;
      if (B && B.setSky) B.setSky(clamp01(1 - (s - l.skyFade) / vh));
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
    };

    // Journey (Lenis + parallax) and the .art-fx canvas both run on the shared scheduler. In lite mode the art canvas
    // only runs once the sky stack is hidden, so the phone never has more than 2 live canvases.
    const B = window.__bootSky;
    const lite = !!(B && B.lite);
    let artDt = 0.016;
    let artTask = null;
    const loop = (t) => {
      const dt = prevT ? Math.min(0.05, (t - prevT) / 1000) : 0.016;
      prevT = t;
      if (lenisRef.current) lenisRef.current.raf(t);
      const s = window.scrollY;
      update(s, false);
      // Under the opaque colour chapters the journey canvases are hidden: freeze them (no simulation, no draw).
      covered = s >= coverRef.current;
      artDt = dt;
      if (artTask) artTask.setGate(!covered && !(lite && B.visible));
      liveCount = covered ? 0 : countLive();
      if (liveCount > peak) peak = liveCount;
    };
    // journey first, so the art canvas always draws with this frame's scroll position
    const task = addTask({ name: "journey", tick: loop });
    if (art) artTask = addTask({ name: "art-fx", canvases: 1, gate: false, tick: () => art.frame(artDt, window.scrollY, state.current.L, cap - countLive()), onStop: () => art.clear() });
    apiRef.current = {
      update: (s) => update(s, true),
      lenis: () => lenisRef.current,
      trail: (x, y) => art && art.addTrail(x, y, cap - countLive()),
      particles: () => ({ live: countLive(), peak, cap }),
      running: () => task.isOn(),
    };
    return () => {
      task.remove();
      if (artTask) artTask.remove();
      if (artRO) artRO.disconnect();
    };
  }, [reduced, refs, apiRef, openedRef, coverRef, L.mode]);

  return lenisRef;
}
