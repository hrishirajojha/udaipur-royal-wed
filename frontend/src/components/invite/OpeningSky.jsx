import { useEffect, useRef } from "react";
import { addEngine, addTask } from "@/lib/scheduler";
import { crackle, thump } from "@/lib/burstsound";
import { sfx } from "@/lib/sfx";

// The engine exposes no burst events: watch a tiny copy of its canvas and thump when a burst flash lights it up.
const burstListener = (canvas) => {
  const probe = document.createElement("canvas");
  probe.width = 12;
  probe.height = 7;
  const g = probe.getContext("2d", { willReadFrequently: true });
  let prev = 0;
  let lastAt = 0;
  return (t) => {
    g.clearRect(0, 0, 12, 7);
    g.drawImage(canvas, 0, 0, 12, 7);
    const d = g.getImageData(0, 0, 12, 7).data;
    let sum = 0;
    for (let i = 0; i < d.length; i += 4) sum += d[i + 3];
    const jump = sum - prev;
    prev = sum;
    if (jump > 650 && t - lastAt > 220) {
      lastAt = t;
      thump();
      if (Math.random() < 0.25) setTimeout(crackle, 700);
    }
  };
};

const QUALITY = { fps: 45, window: 2000 };

// The sky stack lives in the static shell (one sticky 100svh container, started by /boot-sky.js); React only wires it up.
// Visibility (opacity, pause/play) has one owner: window.__bootSky.setSky, driven by the journey scroll loop.
export const OpeningSky = ({ tip, apiRef, onTap, onBootTap }) => {
  const tapRef = useRef(onTap);
  tapRef.current = onTap;

  useEffect(() => {
    const B = window.__bootSky;
    const hero = B.hero;
    hero.querySelector(".sky-tip").textContent = tip;
    B.onTap = (e) => tapRef.current && tapRef.current(e);
    if (B.firstTapDone && onBootTap) onBootTap(B);
    const canvases = [hero.querySelector(".sky-fw:not(.fw-smoke)"), hero.querySelector(".sky-fw-tap")].filter(Boolean);
    const quality = { fps: 60, far: B.farN, reduced: false };
    // Auto-quality (fps over 2s windows while the sky is shown); burst sounds only while the song plays, every 3rd frame.
    const listeners = canvases.map(burstListener);
    const listen = (t) => listeners.forEach((l) => l(t));
    let t0 = 0;
    let frames = 0;
    let n = 0;
    // The swarms (started by /boot-sky.js) now draw from the shared scheduler, gated by the sky's visibility.
    B.swarms.forEach((sw) => sw.drive());
    const tick = (t) => {
      B.swarms.forEach((sw) => sw.tick(t));
      if (!t0) t0 = t;
      frames++;
      if (t - t0 >= QUALITY.window) {
        quality.fps = Math.round((frames * 1000) / (t - t0));
        if (quality.fps < QUALITY.fps && !quality.reduced && !B.lite && t > 3000) {
          quality.reduced = true;
          quality.far = Math.round(B.farN / 2);
          B.swarms[0].setCount(quality.far);
        }
        t0 = t;
        frames = 0;
      }
      if (sfx.on && ++n % (quality.reduced ? 6 : 3) === 0) listen(t);
    };
    const task = addTask({ name: "sky-lanterns", canvases: B.swarms.length, tick, gate: B.visible, onStop: () => {
      B.swarms.forEach((sw) => sw.clear());
      t0 = 0;
      frames = 0;
    } });
    B.onVisible = (v) => task.setGate(v);
    const dropEngine = addEngine("sky-fireworks", () => !!B.engine && B.visible, B.lite ? 1 : 2);
    apiRef.current = { fireworks: () => B.engine, running: () => B.visible, lanterns: () => B.swarms.map((sw) => sw.count()), quality: () => ({ ...quality }), boot: () => ({ firstMove: B.firstMove, fwMounted: B.fwMounted, firstRocket: B.firstRocket, opacity: B.opacity }) };
    return () => {
      task.remove();
      dropEngine();
      B.onVisible = null;
      B.onTap = null;
    };
  }, [apiRef, tip, onBootTap]);
  return null;
};
