import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import "@/invite.css";
import "@/journey.css";
import { buildGreeting, guestName } from "@/lib/greeting";
import { playShutter } from "@/lib/shutter";
import { usePrefersReducedMotion } from "@/lib/media";
import { clamp01, computeLayout, sectionAt } from "@/lib/strip";
import { makeLanterns } from "@/lib/lanterns";
import { useScrollLock } from "@/hooks/useScrollLock";
import { useJourney } from "@/hooks/useJourney";
import { Strip } from "@/components/invite/Strip";
import { GuestLantern, LanternDefs, LanternField } from "@/components/invite/Lanterns";
import { GateBottom, GateTop } from "@/components/invite/Gate";
import { Flock, Toran } from "@/components/invite/Ornaments";
import { Peacock } from "@/components/invite/Peacock";
import { Countdown, InviteActions } from "@/components/invite/Extras";
import { SoundToggle } from "@/components/invite/SoundToggle";
import { usePointerFx } from "@/hooks/usePointerFx";
import { Ambient } from "@/lib/ambient";
import { Invitation } from "@/components/invite/Invitation";

// ── Editable copy: change anything here, nothing else needs touching ──
export const CONFIG = {
  couple: { first: "Kabir", second: "Ira" },
  monogram: "K & I",
  datesLine: "Fri 12 – Sun 14 February 2027",
  venue: {
    name: "Aravali Palace (fictional)",
    short: "Aravali Palace · Udaipur, Rajasthan",
    city: "Udaipur, Rajasthan",
    lat: 24.5764,
    lng: 73.6835,
  },
  hashtag: "#KabirWedsIra",
  countdownTarget: "2027-02-12T11:00:00+05:30",
  countdownDone: "The celebrations have begun",
  timezone: "Asia/Kolkata",
  greeting: { prefix: "Dear", familySuffix: "& family", fallback: "Dear Guest", maxLength: 40 },
  gate: { openLabel: "Click to open", skipLabel: "Skip intro" },
  captions: { invited: "You are invited", venue: "Aravali Palace · Udaipur, Rajasthan" },
  invitation: {
    label: "INVITE",
    lede: "Together with their families, Kabir and Ira invite you to three days of colour, music and celebration by the lake.",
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
    kabir: "Kabir collects postcards from places he hasn't been yet and believes every plan improves with a long drive. He met Ira over rooftop chai and has been late to everything since.",
    ira: "Ira keeps a notebook of recipes she never follows and a playlist for every mood. She says yes to adventures, no to alarms, and yes to Kabir.",
  },
  coupleLine: "Two people. One very long celebration.",
  strip: {
    // Switch to "/strip/" once the painted tiles are approved; nothing else changes.
    base: "/strip-placeholder/",
    file: "strip-{n}.webp",
    tiles: 5,
    tileWidth: 1792,
    tileHeight: 1344,
    eager: 2,
    phoneWidth: 2,
    // Tile units from the strip top (1 = one tile height).
    domeTip: 0.64,
    dome: 1.04,
    courtyard: 3.0,
    carpetStart: 3.75,
    carpet: 4.0,
    teal: 4.75,
    skyOverlayEnd: 2.0,
    grainEnd: 3.7,
    domePeek: 0.18,
    // "auto" lands the dome tips just above the bottom of the first screen; a number (px) overrides.
    desktopTopOffset: "auto",
    phoneTopOffset: "auto",
    skyTop: "#141842",
    guestFallback: "With love",
    // Optional per-tile art heights (px at tileWidth); defaults to tileHeight for every tile.
    tileHeights: null,
    // Art-aligned layers, in art pixels of the 1792-wide strip (re-anchor these when the real tiles land).
    art: {
      axis: 896,
      skyEnd: 1240,
      lights: [
        [412, 1727, 645, 1646, 70],
        [645, 1646, 1147, 1646, 120],
        [1147, 1646, 1380, 1727, 70],
        [130, 2050, 640, 2050, 80],
        [1152, 2050, 1662, 2050, 80],
      ],
      facade: [220, 2160, 1572, 3900],
      glints: 26,
      fountain: {
        top: 4571,
        arcs: [
          [[0, 4575], [190, 4635], 60],
          [[190, 4640], [330, 4755], 50],
          [[330, 4760], [494, 4885], 40],
        ],
        pool: { cy: 4891, rx: 494, ry: 72 },
      },
      peacock: { x: 1240, y: 4470, h: 300 },
      forecourt: [4032, 5040],
      carpetEdge: [[730, 5040], [-397, 6384]],
      rangoliEdge: [[730, 5040], [9, 5900]],
      carpetRest: [5080, 5900],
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
  const [opened, setOpened] = useState(false);
  const [flashKey, setFlashKey] = useState(0);
  const greeting = useMemo(() => buildGreeting(window.location.search, CONFIG.greeting), []);
  const guest = useMemo(() => guestName(window.location.search, CONFIG.greeting) || cfg.guestFallback, [cfg]);
  const items = useMemo(() => makeLanterns(L.mode === "mobile"), [L.mode]);

  const refs = useRef({ lanterns: [] });
  const apiRef = useRef(null);
  const openedRef = useRef(false);
  const ambientRef = useRef(null);
  const [soundOn, setSoundOn] = useState(false);
  const [fanned, setFanned] = useState(false);
  const LRef = useRef(L);
  LRef.current = L;
  const bind = (k) => (el) => {
    refs.current[k] = el;
  };
  const bindLantern = (i) => (el) => {
    refs.current.lanterns[i] = el;
  };

  useScrollLock(!opened);
  const lenisRef = useJourney({ cfg, L, reduced, items, refs, apiRef, ambientRef, openedRef });
  const { idle, requestGyro, fine } = usePointerFx({ refs, apiRef, LRef, art: cfg.art, reduced });

  const toggleSound = useCallback(() => {
    if (!ambientRef.current) ambientRef.current = new Ambient();
    const amb = ambientRef.current;
    if (amb.on) {
      amb.disable();
      setSoundOn(false);
    } else {
      setSoundOn(true);
      amb.enable().then(() => apiRef.current && apiRef.current.update(window.scrollY));
    }
  }, []);

  const fan = useCallback(() => {
    if (reduced) return;
    setFanned(true);
    clearTimeout(refs.current.fanT);
    refs.current.fanT = setTimeout(() => setFanned(false), 2800);
  }, [reduced]);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, []);

  useLayoutEffect(() => {
    const inv = refs.current.invitation;
    inv.style.marginTop = `${L.carpet - L.height}px`;
    inv.style.setProperty("--damask-top", `${L.height - L.carpet}px`);
    if (apiRef.current) apiRef.current.update(window.scrollY);
  }, [L]);

  const unlock = useCallback(() => {
    window.scrollTo(0, 0);
    const lenis = lenisRef.current;
    if (lenis) {
      lenis.scrollTo(0, { immediate: true, force: true });
      lenis.start();
    }
    openedRef.current = true;
    document.documentElement.classList.remove("gate-locked");
    setOpened(true);
  }, [lenisRef]);

  const open = useCallback(() => {
    if (openedRef.current) return;
    requestGyro();
    unlock();
    setFlashKey((k) => k + 1);
    playShutter();
  }, [unlock, requestGyro]);

  const skip = useCallback(
    (e) => {
      if (e) e.preventDefault();
      if (!openedRef.current) unlock();
      const l = LRef.current;
      const target = Math.round(l.carpet - MONO_DONE * l.vh);
      const label = refs.current.invitation.querySelector("#invite-label");
      const done = () => label && label.focus({ preventScroll: true });
      const lenis = lenisRef.current;
      if (lenis && !reduced) {
        lenis.scrollTo(target, { duration: 2.6, force: true, easing: (t) => 1 - Math.pow(1 - t, 3), onComplete: done });
      } else {
        window.scrollTo(0, target);
        done();
      }
    },
    [reduced, unlock, lenisRef],
  );

  useEffect(() => {
    const maxY = () => document.documentElement.scrollHeight - window.innerHeight;
    const jump = (y) => {
      const lenis = lenisRef.current;
      if (lenis) lenis.scrollTo(y, { immediate: true, force: true });
      else window.scrollTo(0, y);
      if (apiRef.current) apiRef.current.update(window.scrollY);
      return window.scrollY;
    };
    window.__invite = {
      open: () => open(),
      skip: () => skip(),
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
      particles: () => (apiRef.current ? apiRef.current.particles() : { live: 0, peak: 0, cap: 0 }),
      sound: () => (ambientRef.current ? { on: ambientRef.current.on, sources: ambientRef.current.sources || null } : { on: false, sources: null }),
      loopRunning: () => (apiRef.current ? apiRef.current.running() : false),
      lenis: () => Boolean(lenisRef.current),
    };
  }, [open, skip, cfg, lenisRef]);

  return (
    <div className={`invite layout-${L.mode}${reduced ? " is-reduced" : ""}`} data-layout={L.mode} data-plate-set={L.mode}>
      <LanternDefs />
      <section className="journey" data-testid="journey" aria-label="Opening journey" style={{ height: L.height }}>
        <Strip cfg={cfg} L={L} skyRef={bind("sky")} artRef={bind("art")}>
          <Peacock
            style={{
              left: cfg.art.peacock.x * L.k - (cfg.art.peacock.h * L.k * 220) / 600,
              top: (cfg.art.peacock.y - cfg.art.peacock.h) * L.k,
              width: (cfg.art.peacock.h * L.k * 220) / 300,
              height: cfg.art.peacock.h * L.k,
            }}
            onTap={fan}
            fanned={fanned}
            idle={idle && !reduced}
            headRef={bind("peacockHead")}
            btnRef={bind("peacock")}
          />
        </Strip>
        <div className="gate" data-testid="gate" data-state={opened ? "open" : "closed"}>
          <GateBottom config={CONFIG} greeting={greeting} opened={opened} onOpen={open} onSkip={skip} bottomRef={bind("bottom")} />
        </div>
      </section>

      <div className="fx fx-back" aria-hidden="true">
        {!reduced && <canvas className="fireworks" ref={bind("artCanvas")} data-testid="art-fx-canvas" />}
        {!reduced && <canvas className="fireworks" ref={bind("canvas")} data-testid="fireworks-canvas" />}
        <LanternField items={items} bind={bindLantern} layers={["back", "mid"]} />
      </div>
      <div className="names-layer" ref={bind("names")}>
        <GateTop config={CONFIG} topRef={bind("top")} titleRef={bind("title")} datesRef={bind("dates")} />
      </div>
      <div className="fx" aria-hidden="true">
        <LanternField items={items} bind={bindLantern} layers={["front"]} />
        <GuestLantern name={guest} guestRef={bind("guest")} />
        {!reduced && <Flock flockRef={bind("flock")} />}
        <Toran vw={L.vw} toranRef={bind("toran")} />
        {!reduced && fine && <div className="cursor-glow" ref={bind("glow")} data-testid="cursor-glow" />}
      </div>

      <Invitation
        config={CONFIG}
        reduced={reduced}
        sectionRef={bind("invitation")}
        monoRef={bind("invMono")}
        damaskRef={bind("invDamask")}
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
      <Mount name="footer" />
      <Mount name="audio-bed" />
      <SoundToggle on={soundOn} onToggle={toggleSound} />
      {flashKey > 0 && <div key={flashKey} className="shutter-flash" data-testid="shutter-flash" aria-hidden="true" />}
    </div>
  );
}
