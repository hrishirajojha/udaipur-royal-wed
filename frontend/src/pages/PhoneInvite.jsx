import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { buildGreeting, guestName } from "@/lib/greeting";
import { usePrefersReducedMotion } from "@/lib/media";
import { computeLayout } from "@/lib/strip";
import { CONFIG } from "@/lib/config";
import { afterIntroUnlock } from "@/lib/intro";
import { Strip } from "@/components/invite/Strip";
import { Cue, GateTop } from "@/components/invite/Gate";
import { PEACOCK_ASPECT, PEACOCK_FEET, Peacock } from "@/components/invite/Peacock";
import { Countdown, InviteActions } from "@/components/invite/Extras";
import { NowPlaying } from "@/components/invite/NowPlaying";
import { Chapters } from "@/components/invite/Chapters";
import { Finale } from "@/components/invite/Finale";
import { Invitation } from "@/components/invite/Invitation";
import { shutterNod } from "@/lib/shutter";

// The still page for phones and low-end devices: native scroll, no canvases, no rAF loops, no scroll-driven work.
const Mount = ({ name }) => <div className={`mount mount-${name}`} data-mount={name} aria-hidden="true" />;
const phoneSrc = (src) => (src.startsWith("/chapters/") ? src.replace(/^\/chapters\/(bg\/)?/, (m) => `${m}m/`) : src);
const chapterEl = (slug) => document.getElementById(`chapter-${slug}`);

// Chapter art: phone files, native lazy loading; the next chapter's images load and decode one screen early.
const useStillArt = (rootRef) =>
  useLayoutEffect(() => {
    rootRef.current.parentElement.querySelectorAll(".chapters img[data-src], .finale img[data-src]").forEach((img) => {
      img.loading = "lazy";
      img.decoding = "async";
      img.src = phoneSrc(img.dataset.src);
      img.removeAttribute("data-src");
    });
    const secs = [...rootRef.current.querySelectorAll(".chapter")];
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (!e.isIntersecting) return;
          const el = e.target;
          io.unobserve(el);
          el.classList.add("is-entering", "is-in");
          setTimeout(() => el.classList.remove("is-entering"), 600);
          const next = secs[secs.indexOf(el) + 1];
          if (next)
            next.querySelectorAll(".ch-hero img").forEach((img) => {
              img.loading = "eager";
              if (img.decode) img.decode().catch(() => {});
            });
        });
      },
      { threshold: 0.12 },
    );
    secs.forEach((s) => io.observe(s));
    return () => io.disconnect();
  }, [rootRef]);

export default function PhoneInvite() {
  const cfg = CONFIG.strip;
  const reduced = usePrefersReducedMotion();
  const [L] = useState(() => computeLayout(cfg));
  const greeting = useMemo(() => buildGreeting(window.location.search, CONFIG.greeting), []);
  const guest = useMemo(() => guestName(window.location.search, CONFIG.greeting) || cfg.guestFallback, [cfg]);
  const invited = useMemo(() => {
    const n = guestName(window.location.search, CONFIG.greeting);
    const f = CONFIG.finale;
    return n ? { full: `${n} ${f.invitedSuffix}`, name: n, rest: f.invitedSuffix } : { full: f.noGuest.join(" "), name: f.noGuest[0], rest: f.noGuest[1] };
  }, []);
  const chaptersRef = useRef(null);
  const palmRef = useRef(null);
  const finaleApi = useRef(null);
  const songApi = useRef(null);
  const invRef = useRef(null);
  const bottomRef = useRef(null);
  const [fanned, setFanned] = useState(false);
  const fanT = useRef(0);

  // Takeover from the static shell: same geometry; the shell's strip goes once React's first tiles are decoded.
  useLayoutEffect(() => {
    document.body.style.minHeight = `${Math.ceil(L.height)}px`;
    const inv = invRef.current;
    inv.style.marginTop = `${L.carpet - L.height}px`;
    inv.style.setProperty("--damask-top", `${L.height - L.carpet}px`);
    const clip = document.getElementById("boot-strip-clip");
    if (!clip) return;
    const tiles = [...document.querySelectorAll(".journey .strip-tile")].slice(0, 2);
    Promise.all(tiles.map((t) => (t.decode ? t.decode().catch(() => {}) : null))).then(() => clip.remove());
  }, [L]);
  useStillArt(chaptersRef);

  // The scroll cue goes on the first scroll (one passive listener that removes itself; no layout reads).
  useEffect(() => {
    const gone = () => {
      if (bottomRef.current) bottomRef.current.classList.add("is-gone");
      window.removeEventListener("scroll", gone);
    };
    window.addEventListener("scroll", gone, { passive: true });
    return () => window.removeEventListener("scroll", gone);
  }, []);

  const scrollToChapter = useCallback(
    (slug) => {
      const el = CONFIG.chapters.list.some((c) => c.slug === slug) && chapterEl(slug);
      if (!el) return false;
      el.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "start" });
      return true;
    },
    [reduced],
  );
  const scrollBy = useCallback((dy) => window.scrollBy(0, dy), []);
  const fan = useCallback(() => {
    setFanned(true);
    clearTimeout(fanT.current);
    fanT.current = setTimeout(() => setFanned(false), 2800);
  }, []);
  const cardShutter = useCallback(() => shutterNod({ reduced }), [reduced]);

  // A chapter hash lands on that chapter: on load once the fonts are in, and whenever only the hash changes.
  useEffect(() => {
    if ("scrollRestoration" in window.history) window.history.scrollRestoration = "manual";
    const land = () => {
      const el = chapterEl(window.location.hash.slice(1));
      if (el && CONFIG.chapters.list.some((c) => `chapter-${c.slug}` === el.id)) window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY);
    };
    const off = afterIntroUnlock(() => (document.fonts ? document.fonts.ready : Promise.resolve()).then(land));
    window.addEventListener("hashchange", land);
    return () => {
      off();
      window.removeEventListener("hashchange", land);
    };
  }, []);

  useEffect(() => {
    window.__invite = {
      butter: true,
      layout: () => ({ ...L, y: undefined }),
      scrollToChapter,
      mountChapters: () => Promise.resolve(),
      chapterPins: () => Object.fromEntries(CONFIG.chapters.list.map((c) => [c.slug, { start: chapterEl(c.slug).getBoundingClientRect().top + window.scrollY }])),
      loops: () => ({ loops: 0, canvases: document.querySelectorAll("canvas").length, tasks: [], engines: [] }),
      lenis: () => false,
      sound: () => ({ on: Boolean(songApi.current && songApi.current.playing()) }),
      finaleState: () => (finaleApi.current ? { state: finaleApi.current.state(), phase: finaleApi.current.phase(), fromStorage: finaleApi.current.fromStorage } : null),
    };
  }, [L, scrollToChapter]);

  const P = cfg.art.peacock;
  return (
    <div
      className="invite layout-mobile is-still"
      data-layout="mobile"
      style={{ background: `linear-gradient(to bottom, transparent ${Math.round(L.height)}px, var(--teal) ${Math.round(L.height)}px, var(--teal) var(--fin-top, 100%), #141c4a var(--fin-top, 100%))` }}
    >
      <section className="journey" data-testid="journey" aria-label="Opening journey" style={{ height: L.height }}>
        <Strip cfg={cfg} L={L} lights={false}>
          <Peacock
            style={{
              left: (P.x - PEACOCK_FEET[0] * P.h * PEACOCK_ASPECT) * L.k,
              top: (P.y - PEACOCK_FEET[1] * P.h) * L.k,
              width: P.h * PEACOCK_ASPECT * L.k,
              height: P.h * L.k,
            }}
            onTap={fan}
            fanned={fanned}
            idle={false}
          />
        </Strip>
        <div className="gate" data-testid="gate">
          <Cue greeting={greeting} label={CONFIG.opening.cue} bottomRef={bottomRef} />
        </div>
      </section>
      <div className="names-layer">
        <GateTop config={CONFIG} />
      </div>
      <Invitation
        config={CONFIG}
        reduced
        sectionRef={invRef}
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
      <Finale copy={CONFIG.finale} guest={guest} invited={invited} palace={CONFIG.finale.palace} reduced phone apiRef={finaleApi} scrollBy={scrollBy} onCard={cardShutter} onJump={scrollToChapter} closing={{ line: CONFIG.coupleLine, footer: CONFIG.footer }} />
    </div>
  );
}
