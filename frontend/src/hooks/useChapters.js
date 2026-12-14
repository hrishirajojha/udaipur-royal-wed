import { useEffect, useRef } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { resumeDhol, suspendDhol } from "@/lib/dhol";
import { ChapterFx } from "@/lib/chapterfx";
import { addTask } from "@/lib/scheduler";
import { PHONE_MQ } from "@/lib/device";

gsap.registerPlugin(ScrollTrigger);
// Phone URL-bar show/hide must not trigger a refresh (heights are svh-based and fixed).
ScrollTrigger.config({ ignoreMobileResize: true });

const PIN = 1.5;
const HENNA = { caps: [0, 0.15], paisleys: [0.15, 0.36], floral: [0.36, 0.56], feathers: [0.5, 0.62], vines: [0.62, 0.8] };
const DEEPEN = [0.8, 0.94];
const FRESH = [92, 84, 38];
const MAROON = [94, 31, 20];
const CONFETTI = ["#C2406F", "#F2A93B", "#C9A24B", "#F7EBD3", "#0E6B55", "#E8892B"];
const clamp01 = (v) => Math.max(0, Math.min(1, v));
const DEPTH = { back: 0.3, mid: 0.6, front: 1.2 };
const PARALLAX = 0.08; // layer travel per unit of depth speed, as a share of the viewport height
const FX = ["haldi", "mehendi", "wedding", "reception"];
// Phones get the phone-sized art (heroes max 900px tall, backdrops 1080px wide), never the desktop files (REQ-468).
const PHONE_ART = window.matchMedia(PHONE_MQ).matches;
export const phoneSrc = (src) => (PHONE_ART && src.startsWith("/chapters/") ? src.replace(/^\/chapters\/(bg\/)?/, (m) => `${m}m/`) : src);

// Falling confetti (rectangles and round dots only) while Sangeet is on screen.
class Confetti {
  constructor(c, cap) {
    this.c = c;
    this.g = c.getContext("2d");
    this.cap = cap;
    this.list = [];
    this.peak = 0;
    this.raf = 0;
  }
  size() {
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    this.w = this.c.clientWidth;
    this.h = this.c.clientHeight;
    this.c.width = Math.round(this.w * dpr);
    this.c.height = Math.round(this.h * dpr);
    this.g.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  start() {
    if (this.task) return;
    this.size();
    let prev = 0;
    const loop = (t) => {
      const dt = prev ? Math.min(0.05, (t - prev) / 1000) : 0.016;
      prev = t;
      this.frame(dt);
    };
    this.task = addTask({ name: "confetti", canvases: 1, tick: loop });
  }
  stop() {
    if (this.task) this.task.remove();
    this.task = null;
    this.list = [];
    this.g.clearRect(0, 0, this.w || 0, this.h || 0);
  }
  frame(dt) {
    const { g, w, h } = this;
    if (this.list.length < this.cap && Math.random() < dt * this.cap * 0.35) {
      this.list.push({ x: Math.random() * w, y: -10, vy: 50 + Math.random() * 70, vx: -15 + Math.random() * 30, r: Math.random() * 6, vr: -3 + Math.random() * 6, s: 4 + Math.random() * 5, col: CONFETTI[Math.floor(Math.random() * CONFETTI.length)], dot: Math.random() < 0.3, petal: Math.random() < 0.28, ph: Math.random() * 6 });
    }
    g.clearRect(0, 0, w, h);
    this.list = this.list.filter((p) => {
      p.y += p.vy * dt;
      p.x += (p.vx + Math.sin(p.y / 30 + p.ph) * 20) * dt;
      p.r += p.vr * dt;
      g.fillStyle = p.petal ? (p.s > 6.5 ? "#F08A1C" : "#FFC23D") : p.col;
      if (p.petal) {
        g.save();
        g.translate(p.x, p.y);
        g.rotate(p.r);
        g.scale(1, Math.abs(Math.cos(p.r * 1.3)) * 0.6 + 0.4);
        g.beginPath();
        g.ellipse(0, 0, p.s * 0.75, p.s * 0.45, 0, 0, Math.PI * 2);
        g.fill();
        g.restore();
      } else if (p.dot) {
        g.beginPath();
        g.arc(p.x, p.y, p.s * 0.45, 0, Math.PI * 2);
        g.fill();
      } else {
        g.save();
        g.translate(p.x, p.y);
        g.rotate(p.r);
        g.scale(1, Math.abs(Math.cos(p.r * 1.7)) * 0.8 + 0.2);
        g.fillRect(-p.s / 2, -p.s / 4, p.s, p.s / 2);
        g.restore();
      }
      return p.y < h + 12;
    });
    if (this.list.length > this.peak) this.peak = this.list.length;
  }
}

// Desktop henna memory: once the drawing has been completed, later visits show it finished.
const HENNA_KEY = "vt-henna-done";
const hennaDone = () => {
  try {
    return window.localStorage.getItem(HENNA_KEY) === "1";
  } catch (e) {
    return false;
  }
};
const markHenna = () => {
  try {
    window.localStorage.setItem(HENNA_KEY, "1");
  } catch (e) {
    /* storage blocked: keep the scroll-tied drawing */
  }
};

const henna = (palm, p) => {
  const groups = palm.querySelectorAll(".pm-group");
  if (!groups.length) return;
  groups.forEach((el) => {
    const [a, b] = HENNA[el.dataset.group];
    el.style.setProperty("--gp", clamp01((p - a) / (b - a)).toFixed(4));
  });
  const t = clamp01((p - DEEPEN[0]) / (DEEPEN[1] - DEEPEN[0]));
  palm.style.setProperty("--henna", `rgb(${FRESH.map((v, i) => Math.round(v + (MAROON[i] - v) * t)).join(",")})`);
  palm.dataset.progress = p.toFixed(3);
};

export function useChapters({ rootRef, palmRef, lenisRef, reduced, phone, apiRef, coverRef }) {
  const confettiRef = useRef(null);

  // Lazy art, about one screen ahead. Every box has a fixed CSS size, so a loaded image never changes layout (no refresh needed).
  useEffect(() => {
    const root = rootRef.current;
    const io = new IntersectionObserver(
      (es) =>
        es.forEach((e) => {
          if (!e.isIntersecting) return;
          io.unobserve(e.target);
          e.target.querySelectorAll("img[data-src]").forEach((img) => {
            img.src = phoneSrc(img.dataset.src);
            img.removeAttribute("data-src");
          });
        }),
      { rootMargin: "100% 0px 100% 0px" },
    );
    root.querySelectorAll(".chapter").forEach((s) => io.observe(s));
    return () => io.disconnect();
  }, [rootRef]);

  // Mouse / gyro tilt for the backdrop layers (6 / 12 / 20px via --tn in CSS).
  useEffect(() => {
    if (reduced) return undefined;
    const root = rootRef.current;
    const cur = { x: 0, y: 0 };
    const tgt = { x: 0, y: 0 };
    const step = () => {
      cur.x += (tgt.x - cur.x) * 0.08;
      cur.y += (tgt.y - cur.y) * 0.08;
      root.style.setProperty("--tx", cur.x.toFixed(3));
      root.style.setProperty("--ty", cur.y.toFixed(3));
      if (Math.abs(tgt.x - cur.x) <= 0.002 && Math.abs(tgt.y - cur.y) <= 0.002) task.setGate(false);
    };
    const task = addTask({ name: "chapter-tilt", tick: step, gate: false });
    const aim = (x, y) => {
      tgt.x = clamp01((x + 1) / 2) * 2 - 1;
      tgt.y = clamp01((y + 1) / 2) * 2 - 1;
      task.setGate(true);
    };
    const onMove = (e) => e.pointerType === "mouse" && aim(-((e.clientX / window.innerWidth) * 2 - 1), -((e.clientY / window.innerHeight) * 2 - 1));
    const onTilt = (e) => e.gamma != null && aim(-e.gamma / 25, -(e.beta - 45) / 25);
    window.addEventListener("pointermove", onMove, { passive: true });
    window.addEventListener("deviceorientation", onTilt, { passive: true });
    return () => {
      task.remove();
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("deviceorientation", onTilt);
    };
  }, [rootRef, reduced]);

  useEffect(() => {
    const root = rootRef.current;
    const sections = [...root.querySelectorAll(".chapter")];
    const tracks = Object.fromEntries(sections.map((sec) => [sec.dataset.chapter, sec.parentElement]));
    // Pin ranges come straight from the CSS tracks, so they exist before any GSAP code runs.
    const pinStart = (slug) => window.scrollY + tracks[slug].getBoundingClientRect().top;
    const pins = Object.fromEntries(sections.map((sec) => [sec.dataset.chapter, { get start() { return pinStart(sec.dataset.chapter); }, get end() { return pinStart(sec.dataset.chapter) + window.innerHeight * PIN; } }]));
    const fx = {};
    const engines = new Map();
    const io = reduced ? null : new IntersectionObserver((es) => es.forEach((e) => (e.isIntersecting ? engines.get(e.target).start() : engines.get(e.target).stop())), { threshold: 0.15 });
    const ctxs = [];
    // Each chapter's effects and scroll animations are created only when its track is a screen away, one chapter per task.
    const setup = (sec) => {
      const slug = sec.dataset.chapter;
      if (FX.includes(slug)) {
        fx[slug] = new ChapterFx(sec.querySelector("canvas.bd-fx"), sec, slug, phone);
        engines.set(sec, fx[slug]);
      }
      if (slug === "sangeet") {
        confettiRef.current = new Confetti(sec.querySelector(".ch-confetti"), phone ? 32 : 140);
        engines.set(sec, confettiRef.current);
      }
      if (engines.has(sec)) io.observe(sec);
      const trk = tracks[slug];
      // The chapter's tweens are queued and added a few per task, so no single task builds the whole chapter.
      const ctx = gsap.context(() => {}, root);
      ctxs.push(ctx);
      const queue = [];
      const later = (fn) => queue.push(fn);
      const drain = () => {
        const t0 = performance.now();
        while (queue.length && performance.now() - t0 < 12) ctx.add(queue.shift());
        if (queue.length) setTimeout(drain, 0);
      };
      const hero = sec.querySelector(".ch-hero");
      const pin = { get start() { return pinStart(slug); }, get end() { return pinStart(slug) + window.innerHeight * PIN; } };
      const vh = () => window.innerHeight;
      const big = slug === "wedding";
      const extra = { trigger: trk, start: "top 75%", end: () => `+=${vh() * 1.75}`, scrub: 0.8, invalidateOnRefresh: true };
      later(() => {
          const rise = gsap.timeline({ scrollTrigger: { trigger: trk, start: "top bottom", end: "top top", scrub: 0.8, invalidateOnRefresh: true } });
          rise
            .fromTo(hero, { y: () => -0.3 * vh(), scale: big ? 0.82 : 0.9 }, { y: () => -0.65 * vh(), scale: big ? 0.92 : 0.97, duration: 0.3, ease: "power1.out" })
            .to(hero, { y: 0, scale: 1, duration: 0.7, ease: "power1.inOut" })
            // The copy arrives once the hero has risen clear of it.
            .fromTo(sec.querySelector(".ch-copy"), { opacity: 0 }, { opacity: 1, duration: 0.4, ease: "none" }, 0.55);
      });
      later(() => {
          if (slug !== "reception") {
            // Clear the stage before the next hero crosses in.
            const exit = { trigger: trk, start: () => pin.start + vh() * PIN * 0.55, end: () => pin.start + vh() * PIN * 0.95, scrub: 0.6, invalidateOnRefresh: true };
            // Phone Mehendi: the palm stays until the next hero crosses in, so there is no empty green screen.
            const heroExit = phone && slug === "mehendi" ? { ...exit, start: () => pin.start + vh() * PIN * 0.8, end: () => pin.start + vh() * (PIN + 0.2) } : exit;
            gsap.fromTo(hero, { opacity: 1 }, { opacity: 0, ease: "power1.in", immediateRender: false, scrollTrigger: heroExit });
            gsap.fromTo(sec.querySelector(".ch-copy"), { opacity: 1, y: 0 }, { opacity: 0, y: () => -0.06 * vh(), ease: "power1.in", immediateRender: false, scrollTrigger: exit });
          }
      });
      later(() => {
          sec.querySelectorAll(".bd-layer").forEach((layer) =>
            later(() => {
            const sp = DEPTH[layer.dataset.depth] * PARALLAX;
            gsap.fromTo(layer, { y: () => sp * vh() }, { y: () => -sp * vh(), ease: "none", scrollTrigger: { trigger: trk, start: "top bottom", end: () => pin.end + vh(), scrub: 0.5, invalidateOnRefresh: true } });
            }),
          );
      });
      later(() => {
          if (slug === "haldi") {
            ScrollTrigger.create({ trigger: trk, start: "top 55%", onEnter: () => sec.classList.add("is-fly"), onLeaveBack: () => sec.classList.remove("is-fly") });
            gsap.fromTo(sec.querySelectorAll(".bd-bell"), { rotation: 0 }, { keyframes: { rotation: [0, 18, -14, 10, -7, 4, 0] }, ease: "none", scrollTrigger: { ...extra, scrub: 0.4 } });
          }
      });
      later(() => {
          if (slug === "mehendi") {
            gsap.fromTo(sec.querySelectorAll(".bd-glint"), { backgroundPosition: "0% 130%" }, { backgroundPosition: "0% -30%", ease: "none", scrollTrigger: { trigger: trk, start: "top bottom", end: () => pin.end, scrub: 0.4, invalidateOnRefresh: true } });
          }
      });
      later(() => {
          if (slug === "wedding") {
            ScrollTrigger.create({ trigger: trk, start: "top 6%", onEnter: () => sec.classList.add("is-lift"), onLeaveBack: () => sec.classList.remove("is-lift") });
          }
      });
      later(() => {
          if (slug === "haldi") {
            gsap.fromTo(sec.querySelectorAll(".ch-splash"), { scale: 0.05, opacity: 0, rotation: (i) => -30 + i * 17 }, { scale: 1, opacity: 0.95, rotation: (i) => i * 9, stagger: 0.09, ease: "back.out(1.6)", scrollTrigger: extra });
          }
      });
      later(() => {
          if (slug === "wedding") {
            // One scrubbed timeline; the petal tweens join it 8 at a time so no task builds all of them.
            const petals = [...sec.querySelectorAll(".ch-petal")];
            const n = petals.length;
            const tl = gsap.timeline({ scrollTrigger: { ...extra, start: "top 65%" } });
            for (let k = 0; k < n; k += 8)
              later(() =>
                tl.fromTo(
                  petals.slice(k, k + 8),
                  { x: 0, y: 0, scale: 0.2, opacity: 0, rotation: 0 },
                  {
                    keyframes: { opacity: [0, 1, 1, 0], ease: "none" },
                    x: (j) => Math.cos(((k + j) / n) * Math.PI * 2 + 0.3) * (phone ? 170 : 330) * (0.6 + (((k + j) * 7) % 5) / 10),
                    y: (j) => Math.sin(((k + j) / n) * Math.PI * 2 + 0.3) * (phone ? 150 : 230) * (0.6 + (((k + j) * 3) % 5) / 10) - 60,
                    scale: (j) => 0.8 + ((k + j) % 4) * 0.2,
                    rotation: (j) => -220 + (k + j) * 31,
                    stagger: 0.02,
                    ease: "power2.out",
                  },
                  k * 0.02,
                ),
              );
          }
      });
      later(() => {
          if (slug === "reception") {
            // Rising lanterns stop 24px below the copy, so nothing moving crosses the text (layout offsets ignore transforms).
            const rise = sec.querySelector(".ch-rise");
            const copy = sec.querySelector(".ch-copy");
            const room = (el) => rise.offsetParent.offsetTop + rise.offsetTop - Math.max(el.offsetHeight, el.offsetWidth * 1.5) - (copy.offsetTop + copy.offsetHeight) - 24;
            gsap.fromTo(sec.querySelectorAll(".ch-rise-l"), { y: 0, opacity: 0 }, { keyframes: { opacity: [0, 1, 1, 0.85] }, y: (i, el) => -Math.max(0, Math.min((0.35 + ((i * 5) % 7) * 0.07) * vh(), room(el))), stagger: 0.05, ease: "none", scrollTrigger: { ...extra, start: "top 35%", end: () => `+=${vh() * 1.85}` } });
          }
      });
      later(() => {
          if (slug === "mehendi") {
            if (hennaDone()) {
              palmRef.current.classList.add("is-done");
              palmRef.current.style.setProperty("--henna", `rgb(${MAROON.join(",")})`);
            } else {
              let marked = false;
              ScrollTrigger.create({
                trigger: trk,
                start: "top top",
                end: () => `+=${vh() * PIN}`,
                invalidateOnRefresh: true,
                onUpdate: (st) => {
                  if (palmRef.current) henna(palmRef.current, st.progress);
                  if (!marked && st.progress >= 0.999) {
                    marked = true;
                    markHenna();
                  }
                },
              });
            }
          }

      });
      drain();
    };
    const near = reduced
      ? null
      : new IntersectionObserver(
          (es) =>
            es.forEach((e) => {
              if (!e.isIntersecting) return;
              near.unobserve(e.target);
              setTimeout(() => setup(e.target.firstElementChild), 0);
            }),
          { rootMargin: "100% 0px 100% 0px" },
        );
    if (near) Object.values(tracks).forEach((t) => near.observe(t));

    // Keep ScrollTrigger in step with Lenis (the journey loop already drives lenis.raf).
    const cover = () => {
      coverRef.current = window.scrollY + root.getBoundingClientRect().top;
      sections.forEach((sec) => {
        const c = sec.querySelector(".ch-copy");
        sec.style.setProperty("--cbp", `${(((c.offsetTop + c.offsetHeight) / sec.offsetHeight) * 100).toFixed(1)}%`);
      });
    };
    ScrollTrigger.addEventListener("refresh", cover);
    cover();
    let tries = 0;
    let lenis = null;
    const attach = () => {
      lenis = lenisRef.current;
      if (lenis) lenis.on("scroll", ScrollTrigger.update);
      else if (!reduced && tries++ < 120) requestAnimationFrame(attach);
    };
    attach();

    apiRef.current = {
      chapter: () => {
        const mid = window.innerHeight / 2;
        const hit = sections.filter((s) => {
          const r = s.getBoundingClientRect();
          return r.top <= mid && r.bottom >= mid;
        });
        return hit.length ? hit[hit.length - 1].dataset.chapter : null;
      },
      start: (slug) => pins[slug].start,
      pins: () => Object.fromEntries(Object.entries(pins).map(([k, st]) => [k, { start: Math.round(st.start), end: Math.round(st.end), screens: PIN }])),
      particles: () => {
        const c = confettiRef.current;
        const on = (slug, cls) => (root.querySelector(`.ch-${slug}`).classList.contains(cls) ? 1 : 0);
        const vis = (sel) => [...root.querySelectorAll(sel)].filter((el) => el.getClientRects().length > 0).length;
        const f = (slug) => (fx[slug] ? fx[slug].count() : 0);
        const fp = (slug) => (fx[slug] ? fx[slug].peak : 0);
        // Moving things per chapter: canvas particles plus DOM movers.
        const movers = reduced
          ? {}
          : {
              haldi: f("haldi") + on("haldi", "is-fly") * vis(".bd-parakeets .bd-bird"),
              mehendi: f("mehendi"),
              sangeet: (c ? c.list.length : 0) + vis(".bd-disco-dots .dd"),
              wedding: f("wedding") + vis(".ch-petal") + on("wedding", "is-lift") * vis(".bd-pigeons .bd-bird"),
              reception: f("reception") + vis(".ch-rise-l") + vis(".bd-boat"),
            };
        const maxMovers = reduced
          ? {}
          : {
              haldi: fp("haldi") + vis(".bd-parakeets .bd-bird"),
              mehendi: fp("mehendi"),
              sangeet: (c ? c.cap : 0) + vis(".bd-disco-dots .dd"),
              wedding: fp("wedding") + vis(".ch-petal") + vis(".bd-pigeons .bd-bird"),
              reception: fp("reception") + vis(".ch-rise-l") + vis(".bd-boat"),
            };
        return { confetti: c ? c.list.length : 0, confettiPeak: c ? c.peak : 0, movers, maxMovers };
      },
    };
    if (reduced) palmRef.current && palmRef.current.style.setProperty("--henna", `rgb(${MAROON.join(",")})`);
    const onVis = () => (document.hidden ? suspendDhol() : resumeDhol()) && false;
    const onVisConfetti = () =>
      !document.hidden &&
      engines.forEach((e, sec) => {
        const r = sec.getBoundingClientRect();
        if (r.top < window.innerHeight && r.bottom > 0) e.start();
      });
    document.addEventListener("visibilitychange", onVis);
    document.addEventListener("visibilitychange", onVisConfetti);
    return () => {
      document.removeEventListener("visibilitychange", onVis);
      document.removeEventListener("visibilitychange", onVisConfetti);
      ScrollTrigger.removeEventListener("refresh", cover);
      if (lenis) lenis.off("scroll", ScrollTrigger.update);
      if (io) io.disconnect();
      if (near) near.disconnect();
      engines.forEach((e) => e.stop());
      ctxs.forEach((c) => c.revert());
    };
  }, [rootRef, palmRef, lenisRef, reduced, phone, apiRef, coverRef]);
}
