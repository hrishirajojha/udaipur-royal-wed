import { lazy, Suspense, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { buildGreeting, guestName } from "@/lib/greeting";
import { usePrefersReducedMotion } from "@/lib/media";
import { clamp01, computeLayout, sectionAt } from "@/lib/strip";
import { useJourney } from "@/hooks/useJourney";
import { Strip } from "@/components/invite/Strip";
import { Cue, GateTop } from "@/components/invite/Gate";
import { OpeningSky } from "@/components/invite/OpeningSky";
import { shutterNod } from "@/lib/shutter";
import { loopsNow } from "@/lib/scheduler";
import { Flock } from "@/components/invite/Ornaments";
import { PEACOCK_ASPECT, PEACOCK_FEET, Peacock } from "@/components/invite/Peacock";
import { Countdown, InviteActions } from "@/components/invite/Extras";
import { NowPlaying } from "@/components/invite/NowPlaying";
import { Chapters } from "@/components/invite/Chapters";
import { Finale } from "@/components/invite/Finale";
import { usePointerFx } from "@/hooks/usePointerFx";
import { Invitation } from "@/components/invite/Invitation";
import { CONFIG } from "@/lib/config";
import { afterIntroUnlock, useIntroHold } from "@/lib/intro";
export { CONFIG };

// Chapters, finale and GSAP load after the first screen, as the guest nears them (REQ-470).
const Below = lazy(() => import("@/components/invite/Below"));
const whenIdle = (fn) => (window.requestIdleCallback ? window.requestIdleCallback(fn, { timeout: 1200 }) : setTimeout(fn, 300));

// ── Editable copy: change anything here, nothing else needs touching ──
const Mount = ({ name }) => <div className={`mount mount-${name}`} data-mount={name} aria-hidden="true" />;

const MONO_DONE = 0.18;

const useStripLayout = (cfg) => {
  const [L, setL] = useState(() => computeLayout(cfg));
  useEffect(() => {
    let w = window.innerWidth;
    let h = window.innerHeight;
    const on = () => {
      if (window.innerWidth === w && Math.abs(window.innerHeight - h) < 120) return;
      w = window.innerWidth;
      h = window.innerHeight;
      setL(computeLayout(cfg));
    };
    window.addEventListener("resize", on);
    return () => window.removeEventListener("resize", on);
  }, [cfg]);
  return L;
};

export default function Invite() {
  const cfg = CONFIG.strip;
  const reduced = usePrefersReducedMotion();
  const L = useStripLayout(cfg);
  const greeting = useMemo(() => buildGreeting(window.location.search, CONFIG.greeting), []);
  const guest = useMemo(() => guestName(window.location.search, CONFIG.greeting) || cfg.guestFallback, [cfg]);
  const invited = useMemo(() => {
    const n = guestName(window.location.search, CONFIG.greeting);
    const f = CONFIG.finale;
    return n ? { full: `${n} ${f.invitedSuffix}`, name: n, rest: f.invitedSuffix } : { full: f.noGuest.join(" "), name: f.noGuest[0], rest: f.noGuest[1] };
  }, []);
  const chaptersRef = useRef(null);
  const coverRef = useRef(Infinity);
  const palmRef = useRef(null);
  const chaptersApi = useRef(null);
  const finaleApi = useRef(null);

  const refs = useRef({});
  const apiRef = useRef(null);
  const openedRef = useRef(true);
  const skyApi = useRef(null);
  const songApi = useRef(null);
  const [fanned, setFanned] = useState(false);
  const LRef = useRef(L);
  LRef.current = L;
  const bind = (k) => (el) => {
    refs.current[k] = el;
  };

  const lenisRef = useJourney({ cfg, L, reduced, refs, apiRef, openedRef, coverRef });
  // A chapter hash needs the chapters straight away; otherwise they mount when the main thread is idle.
  const [late, setLate] = useState(() => CONFIG.chapters.list.some((c) => c.slug === window.location.hash.slice(1)));
  const [ST, setST] = useState(null);
  const setLateRef = useRef(setLate);
  const onBelowReady = useCallback((st) => setST(() => st), []);
  // Otherwise they mount (idle) once the guest is within ~3 screens of the end of the palace journey.
  const introHeld = useIntroHold();
  useEffect(() => {
    if (late || introHeld) return undefined;
    const near = () => window.scrollY + window.innerHeight * 3 > L.height;
    const check = () => near() && (window.removeEventListener("scroll", check), whenIdle(() => setLate(true)));
    window.addEventListener("scroll", check, { passive: true });
    check();
    return () => window.removeEventListener("scroll", check);
  }, [late, L.height, introHeld]);
  const { idle, requestGyro, fine } = usePointerFx({ refs, apiRef, LRef, art: cfg.art, reduced });


  const fan = useCallback(() => {
    if (reduced) return;
    setFanned(true);
    clearTimeout(refs.current.fanT);
    refs.current.fanT = setTimeout(() => setFanned(false), 2800);
  }, [reduced]);

  const jump = useCallback(
    (y) => {
      const lenis = lenisRef.current;
      if (lenis) lenis.scrollTo(y, { immediate: true, force: true });
      else window.scrollTo(0, y);
      if (apiRef.current) apiRef.current.update(window.scrollY);
      return window.scrollY;
    },
    [lenisRef],
  );


  const scrollToChapter = useCallback(
    (slug) => {
      if (!chaptersApi.current || !CONFIG.chapters.list.some((c) => c.slug === slug)) return false;
      const y = chaptersApi.current.start(slug) + 2;
      const lenis = lenisRef.current;
      if (lenis) lenis.scrollTo(y, { duration: 1.6, force: true });
      else window.scrollTo({ top: y, behavior: reduced ? "auto" : "smooth" });
      return true;
    },
    [lenisRef, reduced],
  );
  const scrollBy = useCallback(
    (dy) => {
      const lenis = lenisRef.current;
      if (lenis) lenis.scrollTo(window.scrollY + dy, { immediate: true, force: true });
      else window.scrollBy(0, dy);
    },
    [lenisRef],
  );

  // Takeover from the static shell (index.html): same layout, same scroll position, before the first React paint.
  useLayoutEffect(() => {
    const B = window.__bootSky;
    if (B) B.react = true;
    document.getElementById("boot-track").style.height = `${Math.ceil(L.skyFade + 2 * L.vh + 32)}px`;
    document.body.style.minHeight = `${Math.ceil(L.height)}px`;
    const r = refs.current;
    const s = window.scrollY;
    if (r.names) r.names.style.transform = `translate3d(0,${(-s * (reduced ? 1 : 0.7)).toFixed(1)}px,0)`;
    if (r.bottom && s > 2) r.bottom.classList.add("is-gone");
    const clip = document.getElementById("boot-strip-clip");
    if (!clip) return;
    const tiles = [...document.querySelectorAll(".journey .strip-tile")].slice(0, 2);
    Promise.all(tiles.map((t) => (t.decode ? t.decode().catch(() => {}) : null))).then(() => requestAnimationFrame(() => clip.remove()));
  }, [L, reduced]);

  useLayoutEffect(() => {
    const inv = refs.current.invitation;
    inv.style.marginTop = `${L.carpet - L.height}px`;
    inv.style.setProperty("--damask-top", `${L.height - L.carpet}px`);
    if (apiRef.current) apiRef.current.update(window.scrollY);
  }, [L]);

  // Changing only the hash (#wedding, then #sangeet) lands exactly on that chapter, mounting the chapters first if needed.
  useEffect(() => {
    let raf = 0;
    const onHash = () => {
      const slug = window.location.hash.slice(1);
      if (!CONFIG.chapters.list.some((c) => c.slug === slug)) return;
      cancelAnimationFrame(raf);
      setLate(true);
      const t0 = performance.now();
      const go = () => {
        if (chaptersApi.current) jump(chaptersApi.current.start(slug) + 2);
        else if (performance.now() - t0 < 6000) raf = requestAnimationFrame(go);
      };
      go();
    };
    window.addEventListener("hashchange", onHash);
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("hashchange", onHash);
    };
  }, [jump]);

  // A chapter hash lands straight on that chapter once layout and ScrollTrigger have settled; anything else loads at the top.
  useEffect(() => {
    if ("scrollRestoration" in window.history) window.history.scrollRestoration = "manual";
    const slug = window.location.hash.slice(1);
    const known = CONFIG.chapters.list.some((c) => c.slug === slug);
    let raf = 0;
    let cancelled = false;
    let touched = false;
    const touch = () => (touched = true);
    const t0 = performance.now();
    const go = () => {
      if (cancelled || touched) return;
      if (!chaptersApi.current) {
        if (performance.now() - t0 < 6000) raf = requestAnimationFrame(go);
        return;
      }
      jump(chaptersApi.current.start(slug) + 2);
    };
    // Late refreshes (art, fonts, strip tiles) can move the pins: re-land until the guest scrolls or 4s pass.
    const reland = () => requestAnimationFrame(go);
    const land = () => {
      if (cancelled || !ST) return;
      if (!known) return undefined;
      ST.addEventListener("refresh", reland);
      ["wheel", "touchstart", "keydown"].forEach((ev) => window.addEventListener(ev, touch, { passive: true, once: true }));
      setTimeout(() => ST.removeEventListener("refresh", reland), 4000);
      ST.refresh();
      raf = requestAnimationFrame(() => {
        raf = requestAnimationFrame(go);
      });
    };
    const fonts = document.fonts ? document.fonts.ready : Promise.resolve();
    let t = 0;
    const off = afterIntroUnlock(() => {
      t = setTimeout(() => fonts.then(land), known ? 120 : 0);
    });
    return () => {
      cancelled = true;
      off();
      clearTimeout(t);
      cancelAnimationFrame(raf);
      if (ST) ST.removeEventListener("refresh", reland);
    };
  }, [jump, ST]);

  // First real tap on the sky: shutter nod + motion permission (the engine only calls this after a tap launch).
  const tapped = useRef(false);
  const firstTapShutterOnce = useCallback(() => {
    if (tapped.current) return;
    tapped.current = true;
    shutterNod({ reduced });
    requestGyro();
  }, [reduced, requestGyro]);
  // The guest tapped before React arrived: /boot-sky.js already flashed and asked for motion access.
  const onBootTap = useCallback((B) => {
    tapped.current = true;
    if (B.gyro) B.gyro.then((res) => res === "granted" && requestGyro());
  }, [requestGyro]);
  const cardShutter = useCallback(() => shutterNod({ reduced }), [reduced]);

  const skip = useCallback(() => {
    const l = LRef.current;
    const target = Math.round(l.carpet - MONO_DONE * l.vh);
    const lenis = lenisRef.current;
    if (lenis && !reduced) lenis.scrollTo(target, { duration: 2.6, force: true, easing: (t) => 1 - Math.pow(1 - t, 3) });
    else window.scrollTo({ top: target, behavior: reduced ? "auto" : "smooth" });
  }, [reduced, lenisRef]);

  useEffect(() => {
    const maxY = () => document.documentElement.scrollHeight - window.innerHeight;
    window.__invite = {
      skip: () => skip(),
      sky: () => (skyApi.current ? { running: skyApi.current.running(), lanterns: skyApi.current.lanterns(), fireworks: Boolean(skyApi.current.fireworks()), ...skyApi.current.boot() } : null),
      quality: () => (skyApi.current ? skyApi.current.quality() : null),
      progress: () => window.scrollY / Math.max(1, maxY()),
      scrollToProgress: (p) => jump(clamp01(p) * maxY()),
      scrollToY: (y) => jump(y),
      layout: () => {
        const l = LRef.current;
        return { mode: l.mode, vw: l.vw, vh: l.vh, stripW: l.stripW, tileH: l.tileH, stripH: l.stripH, offset: l.offset, dome: l.dome, domeTip: l.domeTip, carpet: l.carpet, height: l.height };
      },
      plateSet: () => LRef.current.mode,
      section: () => sectionAt(cfg, LRef.current, window.scrollY),
      pacing: () => {
        const l = LRef.current;
        return { screens: (l.carpet - l.vh / 2) / l.vh, scroll: l.carpet - l.vh / 2, vh: l.vh };
      },
      stripBase: () => cfg.base,
      particleCount: () => (apiRef.current ? apiRef.current.particles().live : 0),
      particles: () => {
        const j = apiRef.current ? apiRef.current.particles() : { live: 0, peak: 0, cap: 0 };
        const c = chaptersApi.current ? chaptersApi.current.particles() : { confetti: 0, confettiPeak: 0 };
        const f = finaleApi.current ? finaleApi.current.live() : 0;
        return { ...j, live: j.live + c.confetti + f, journey: j.live, confetti: c.confetti, confettiPeak: c.confettiPeak, finale: f, chapters: c.movers || {}, chaptersMax: c.maxMovers || {} };
      },
      sound: () => ({ on: Boolean(songApi.current && songApi.current.playing()), song: songApi.current ? { canFade: songApi.current.canFade, failed: songApi.current.failed(), volume: songApi.current.audio().volume, src: songApi.current.audio().currentSrc } : null }),
      loopRunning: () => (apiRef.current ? apiRef.current.running() : false),
      lenis: () => Boolean(lenisRef.current),
      loops: () => loopsNow(),
      // chapters mount lazily; tests (and deep links) can ask for them now
      mountChapters: () =>
        new Promise((res) => {
          setLateRef.current(true);
          const t0 = performance.now();
          const poll = () => (chaptersApi.current && chaptersApi.current.pins && Object.keys(chaptersApi.current.pins()).length) || performance.now() - t0 > 8000 ? setTimeout(res, 300) : setTimeout(poll, 50);
          poll();
        }),
      chapter: () => (chaptersApi.current ? chaptersApi.current.chapter() : null),
      chapterPins: () => (chaptersApi.current ? chaptersApi.current.pins() : {}),
      scrollToChapter,
      finaleState: () => {
        const f = finaleApi.current;
        return f ? { state: f.state(), phase: f.phase(), fromStorage: f.fromStorage, card: f.card || null, lanterns: document.querySelectorAll(".fn-l-deco").length, guestLantern: (document.querySelector(".fn-l-guest .fn-l-name") || {}).textContent || null } : null;
      },
      extraParticles: () => {
        const c = chaptersApi.current ? chaptersApi.current.particles() : { confetti: 0, confettiPeak: 0 };
        return { ...c, finale: finaleApi.current ? finaleApi.current.live() : 0 };
      },
    };
  }, [skip, cfg, jump, scrollToChapter, lenisRef]);

  return (
    <div className={`invite layout-${L.mode}${reduced ? " is-reduced" : ""}`} data-layout={L.mode} data-plate-set={L.mode} style={{ background: `linear-gradient(to bottom, transparent ${Math.round(L.height)}px, var(--teal) ${Math.round(L.height)}px, var(--teal) var(--fin-top, 100%), #141c4a var(--fin-top, 100%))` }}>
      <section className="journey" data-testid="journey" aria-label="Opening journey" style={{ height: L.height, background: `linear-gradient(to bottom, transparent ${Math.ceil(L.skyFade + 2 * L.vh + 16)}px, var(--teal) ${Math.ceil(L.skyFade + 2 * L.vh + 16)}px)` }}>
        <OpeningSky tip={CONFIG.opening.tip} apiRef={skyApi} onTap={firstTapShutterOnce} onBootTap={onBootTap} />
        <Strip cfg={cfg} L={L} artRef={bind("art")} lights={!reduced}>
          <Peacock
            style={{
              left: (cfg.art.peacock.x - PEACOCK_FEET[0] * cfg.art.peacock.h * PEACOCK_ASPECT) * L.k,
              top: (cfg.art.peacock.y - PEACOCK_FEET[1] * cfg.art.peacock.h) * L.k,
              width: cfg.art.peacock.h * PEACOCK_ASPECT * L.k,
              height: cfg.art.peacock.h * L.k,
            }}
            onTap={fan}
            fanned={fanned}
            idle={idle && !reduced}
            headRef={bind("peacockHead")}
            btnRef={bind("peacock")}
          />
        </Strip>
        <div className="gate" data-testid="gate">
          <Cue greeting={greeting} label={CONFIG.opening.cue} bottomRef={bind("bottom")} />
        </div>
      </section>

      <div className="fx fx-back" aria-hidden="true">
        {!reduced && <canvas className="art-fx" ref={bind("artCanvas")} data-testid="art-fx-canvas" />}
      </div>
      <div className="names-layer" ref={bind("names")}>
        <GateTop config={CONFIG} topRef={bind("top")} titleRef={bind("title")} datesRef={bind("dates")} />
      </div>
      <div className="fx" aria-hidden="true">
        {!reduced && <Flock flockRef={bind("flock")} />}
        {!reduced && fine && <div className="cursor-glow" ref={bind("glow")} data-testid="cursor-glow" />}
      </div>

      <Invitation
        config={CONFIG}
        reduced={reduced}
        sectionRef={bind("invitation")}
        monoRef={bind("invMono")}
        damaskRef={bind("invDamask")}
        onCard={scrollToChapter}
        extras={
          <div className="inv-extras">
            <Countdown target={CONFIG.countdownTarget} doneLabel={CONFIG.countdownDone} />
            <InviteActions config={CONFIG} />
          </div>
        }
      >
        <Mount name="couple" />
        <Mount name="venue-map" />
      </Invitation>
      <Chapters chapters={CONFIG.chapters.list} labels={{ dress: CONFIG.chapters.dressLabel }} rootRef={chaptersRef} palmRef={palmRef} />
      <div className="finale-bleed" aria-hidden="true" />
      <NowPlaying apiRef={songApi} />
      <Finale copy={CONFIG.finale} guest={guest} invited={invited} palace={CONFIG.finale.palace} reduced={reduced} phone={L.mode === "mobile"} apiRef={finaleApi} scrollBy={scrollBy} onCard={cardShutter} onJump={scrollToChapter} closing={{ line: CONFIG.coupleLine, footer: CONFIG.footer }} />
      {late && (
        <Suspense fallback={null}>
          <Below chapterHook={{ rootRef: chaptersRef, palmRef, lenisRef, reduced, phone: L.mode === "mobile", apiRef: chaptersApi, coverRef }} onReady={onBelowReady} />
        </Suspense>
      )}
    </div>
  );
}
