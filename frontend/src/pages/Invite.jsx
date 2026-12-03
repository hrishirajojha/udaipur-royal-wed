import { lazy, Suspense, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import "@/invite.css";
import "@/journey.css";
import "@/chapters.css";
import "@/backdrop.css";
import "@/opening.css";
import "@/player.css";
import "@/finale.css";
import { buildGreeting, guestName } from "@/lib/greeting";
import { usePrefersReducedMotion } from "@/lib/media";
import { clamp01, computeLayout, sectionAt } from "@/lib/strip";
import { makeLanterns } from "@/lib/lanterns";
import { useJourney } from "@/hooks/useJourney";
import { Strip } from "@/components/invite/Strip";
import { GuestLantern, LanternField } from "@/components/invite/Lanterns";
import { Cue, GateTop } from "@/components/invite/Gate";
import { OpeningSky } from "@/components/invite/OpeningSky";
import { shutterNod } from "@/lib/shutter";
import { loopsNow } from "@/lib/scheduler";
import { Flock } from "@/components/invite/Ornaments";
import { PEACOCK_ASPECT, PEACOCK_FEET, Peacock } from "@/components/invite/Peacock";
import { Countdown, InviteActions } from "@/components/invite/Extras";
import { NowPlaying } from "@/components/invite/NowPlaying";
import { usePointerFx } from "@/hooks/usePointerFx";
import { Invitation } from "@/components/invite/Invitation";

// Chapters, finale and GSAP load after the first screen, as the guest nears them (REQ-470).
const Below = lazy(() => import("@/components/invite/Below"));
const whenIdle = (fn) => (window.requestIdleCallback ? window.requestIdleCallback(fn, { timeout: 1200 }) : setTimeout(fn, 300));

// ── Editable copy: change anything here, nothing else needs touching ──
export const CONFIG = {
  couple: { first: "Vihaan", second: "Tara" },
  monogram: "V & T",
  datesLine: "Fri 12 – Sun 14 February 2027",
  venue: {
    name: "Aravali Palace (fictional)",
    short: "Aravali Palace · Udaipur, Rajasthan",
    city: "Udaipur, Rajasthan",
    lat: 24.5764,
    lng: 73.6835,
  },
  hashtag: "#VihaanWedsTara",
  countdownTarget: "2027-02-12T11:00:00+05:30",
  countdownDone: "The celebrations have begun",
  timezone: "Asia/Kolkata",
  greeting: { prefix: "Dear", familySuffix: "& family", fallback: "Dear Guest", maxLength: 40 },
  opening: { cue: "SCROLL TO ENTER", tip: "Tap the sky", plate: { desktop: "/sky/sky-desktop.webp", phone: "/sky/sky-phone.webp" } },
  captions: { invited: "You are invited", venue: "Aravali Palace · Udaipur, Rajasthan" },
  invitation: {
    label: "INVITE",
    lede: "Together with their families, Vihaan and Tara invite you to three days of colour, music and celebration by the lake.",
    eventsHeading: "The Celebrations",
  },
  events: [
    { id: "haldi", name: "Haldi", when: "Fri 12 Feb · 11:00 AM", start: "2027-02-12T11:00:00+05:30", end: "2027-02-12T13:00:00+05:30" },
    { id: "mehendi", name: "Mehendi", when: "Fri 12 Feb · 4:00 PM", start: "2027-02-12T16:00:00+05:30", end: "2027-02-12T19:00:00+05:30" },
    { id: "sangeet", name: "Sangeet", when: "Sat 13 Feb · 7:30 PM", start: "2027-02-13T19:30:00+05:30", end: "2027-02-13T23:30:00+05:30" },
    { id: "wedding", name: "The Wedding", subtitle: "Baraat & Wedding Ceremony", when: "Sun 14 Feb · 5:30 PM", start: "2027-02-14T17:30:00+05:30", end: "2027-02-14T20:30:00+05:30" },
    { id: "reception", name: "Reception", when: "Sun 14 Feb · 9:00 PM", start: "2027-02-14T21:00:00+05:30", end: "2027-02-15T01:00:00+05:30" },
  ],
  bios: {
    vihaan: "Vihaan collects postcards from places he hasn't been yet and believes every plan improves with a long drive. He met Tara over rooftop chai and has been late to everything since.",
    tara: "Tara keeps a notebook of recipes she never follows and a playlist for every mood. She says yes to adventures, no to alarms, and yes to Vihaan.",
  },
  coupleLine: "Two people. One very long celebration.",
  // Colour chapters after the celebrations cards (ids match the event cards).
  chapters: {
    dressLabel: "Dress code",
    list: [
      { slug: "haldi", name: "Haldi", when: "Fri 12 Feb · 11:00 AM–1:00 PM · Sun Courtyard", dress: "Yellow and white.", bg: "#E8B400", ink: "#0B1230", art: { urn: "/chapters/urn.webp" }, alt: "A painted brass urn overflowing with marigolds and turmeric paste" },
      { slug: "mehendi", name: "Mehendi", when: "Fri 12 Feb · 4:00–7:00 PM · Garden Pavilion", dress: "Greens and pinks.", bg: "#4F6B2A", ink: "#F7EBD3", art: {}, alt: "An open palm with henna" },
      { slug: "sangeet", name: "Sangeet", when: "Sat 13 Feb · 7:30–11:30 PM · Mirror Hall", dress: "Sequins and dancing shoes.", bg: "#0B1230", ink: "#F7EBD3", art: { dhol: "/chapters/dhol.webp", disco: "/chapters/disco.webp" }, alt: "A mirror-mosaic disco ball", dholLabel: "Play the dhol" },
      { slug: "wedding", name: "Baraat & Wedding", when: "Sun 14 Feb · 5:30–8:30 PM · Lake Lawn", dress: "Jewel tones.", bg: "#9E1B32", ink: "#F7EBD3", art: { car: "/chapters/car.webp" }, alt: "An ivory-and-gold vintage open-top car decorated with marigold strings" },
      { slug: "reception", name: "Reception", when: "Sun 14 Feb · 9:00 PM–1:00 AM · Lake Terrace", dress: "Black tie, Indian or Western.", bg: "#141C4A", ink: "#F7EBD3", art: { palace: "/chapters/palace.webp" }, alt: "The palace at night across the lake, its lit windows reflected in the water" },
    ],
  },
  finale: {
    title: "Send a wish to Vihaan & Tara",
    kicker: "Send a wish to",
    names: "Vihaan & Tara",
    sub: "Write a few words and set your lantern free over the lake.",
    flying: "Your lantern is flying",
    noName: "With love",
    label: "Your wish",
    placeholder: "Write a wish for the couple",
    release: "Release your lantern",
    note: "Your wish stays on your phone.",
    sentLine: "Your lantern is in the sky",
    invitedSuffix: "is invited",
    noGuest: ["You are", "invited"],
    cardLine: "Vihaan & Tara · 12-14 Feb 2027 · Udaipur",
    hashtag: "#VihaanWedsTara",
    download: "Download",
    whatsapp: "Share on WhatsApp",
    share: "Share",
    shareTitle: "Vihaan & Tara",
    shareText: "You're invited to Vihaan & Tara's wedding celebrations:",
    palace: "/chapters/palace.webp",
  },
  footer: { label: "Made with Emergent. Build yours in minutes", href: "https://app.emergent.sh/?utm_source=viral_build&utm_medium=organic_viral_build" },
  strip: {
    // One-path switch for the painted strip.
    base: "/strip/",
    file: "strip-{n}.webp",
    tiles: 6,
    tileWidth: 1792,
    tileHeight: 1344,
    // Per-tile art heights (px at tileWidth); the last tile is shorter.
    tileHeights: [1344, 1344, 1344, 1344, 1344, 504],
    eager: 2,
    phoneWidth: 2,
    // Tile units from the strip top (1 = 1344 art px).
    domeTip: 0.84,
    dome: 1.23,
    courtyard: 3.42,
    carpetStart: 3.92,
    carpet: 4.24,
    skyOverlayEnd: 1.6,
    grainEnd: 3.87,
    domePeek: 0.02,
    // Strip sky feather above the dome tips, in viewport heights: fully clear above [0], fully painted below [1].
    skyFeather: [0.34, 0.03],
    // "auto" lands the dome tips just above the bottom of the first screen; a number (px) overrides.
    desktopTopOffset: "auto",
    phoneTopOffset: "auto",
    skyTop: "#26376D",
    guestFallback: "With love",
    // Art-aligned layers, in art pixels of the 1792x7224 painting.
    art: {
      axis: 896,
      skyEnd: 1420,
      lights: [
        [170, 2010, 350, 2000, 50],
        [590, 2000, 1200, 2000, 150],
        [1440, 2000, 1620, 2010, 50],
        [300, 2265, 896, 2265, 60],
        [896, 2265, 1500, 2265, 60],
      ],
      facade: [300, 2300, 1500, 4150],
      glints: 26,
      fountain: {
        top: 4390,
        arcs: [
          [[78, 4548], [140, 4648], 25],
          [[148, 4650], [232, 4815], 30],
          [[241, 4815], [380, 5010], 40],
        ],
        pool: { cy: 5010, rx: 440, ry: 40 },
      },
      peacock: { x: 1215, y: 4230, h: 340 },
      forecourt: [4560, 5270],
      carpetEdge: [[483, 5300], [24, 6300]],
      rangoliEdge: [[483, 5300], [160, 6000]],
      carpetRest: [5320, 6250],
    },
    alt: "A painted Rajasthani palace at dusk seen from the sky down to a teal carpet in its courtyard",
  },
  plates: {
    mobile: [
      { id: "m1", src: "/plates/m1.webp", water: 30, alt: "An illuminated palace beside a still lake at dusk, its golden lights reflected in the water while fireworks and floating lanterns fill the sky" },
      { id: "m2", src: "/plates/m2.webp", alt: "A carved sandstone palace gateway under a domed roof, hung with marigold garlands and red drapes, with lamp-lit stairs leading up to the arch" },
      { id: "m3", src: "/plates/m3.webp", water: 32, alt: "A palace courtyard with a fountain and a long reflecting pool mirroring the glowing facade, framed by chandeliers and marigold garlands" },
    ],
    desktop: [
      { id: "d1", src: "/plates/d1.webp", water: 23, alt: "A wide view of an illuminated palace across a lake at dusk, fireworks and floating lanterns above and golden reflections below" },
      { id: "d2", src: "/plates/d2.webp", alt: "A wide carved palace gateway with a dome, marigold garlands and red drapes, and broad lamp-lit stairs rising to the arch" },
      { id: "d3", src: "/plates/d3.webp", alt: "A wide palace courtyard with chandeliers and marigold garlands overhead and a long teal carpet leading toward a fountain and the glowing hall" },
    ],
  },
};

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
  const items = useMemo(() => makeLanterns(L.mode === "mobile"), [L.mode]);

  const refs = useRef({ lanterns: [] });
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
  const bindLantern = (i) => (el) => {
    refs.current.lanterns[i] = el;
  };

  const lenisRef = useJourney({ cfg, L, reduced, items, refs, apiRef, openedRef, coverRef });
  // A chapter hash needs the chapters straight away; otherwise they mount when the main thread is idle.
  const [late, setLate] = useState(() => CONFIG.chapters.list.some((c) => c.slug === window.location.hash.slice(1)));
  const [ST, setST] = useState(null);
  const setLateRef = useRef(setLate);
  const onBelowReady = useCallback((st) => setST(() => st), []);
  // Otherwise they mount (idle) once the guest is within ~3 screens of the end of the palace journey.
  useEffect(() => {
    if (late) return undefined;
    const near = () => window.scrollY + window.innerHeight * 3 > L.height;
    const check = () => near() && (window.removeEventListener("scroll", check), whenIdle(() => setLate(true)));
    window.addEventListener("scroll", check, { passive: true });
    check();
    return () => window.removeEventListener("scroll", check);
  }, [late, L.height]);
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
    const t = setTimeout(() => fonts.then(land), known ? 120 : 0);
    return () => {
      cancelled = true;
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
        <LanternField items={items} bind={bindLantern} layers={["back", "mid"]} />
      </div>
      <div className="names-layer" ref={bind("names")}>
        <GateTop config={CONFIG} topRef={bind("top")} titleRef={bind("title")} datesRef={bind("dates")} />
      </div>
      <div className="fx" aria-hidden="true">
        <LanternField items={items} bind={bindLantern} layers={["front"]} />
        <GuestLantern name={guest} guestRef={bind("guest")} />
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
      {late && (
        <Suspense fallback={null}>
          <Below
            chapters={{ chapters: CONFIG.chapters.list, labels: { dress: CONFIG.chapters.dressLabel }, rootRef: chaptersRef, palmRef }}
            chapterHook={{ rootRef: chaptersRef, palmRef, lenisRef, reduced, phone: L.mode === "mobile", apiRef: chaptersApi, coverRef }}
            finale={{ copy: CONFIG.finale, guest, invited, palace: CONFIG.finale.palace, reduced, phone: L.mode === "mobile", apiRef: finaleApi, scrollBy, onCard: cardShutter }}
            closing={{ line: CONFIG.coupleLine, footer: CONFIG.footer }}
            onReady={onBelowReady}
          />
        </Suspense>
      )}
      <NowPlaying apiRef={songApi} />
    </div>
  );
}
