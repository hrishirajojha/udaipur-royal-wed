import React from "react";
import { useEffect, useRef, useState } from "react";
import { drawSplat, growDrips, makeSplat } from "@/lib/splash";
import { playDhol } from "@/lib/dhol";
import { Backdrop, BackdropSprites, Boats } from "./Backdrop";
import { SpriteLantern } from "./SpriteLantern";
import { BUTTER } from "@/lib/device";
import { useIntroHold } from "@/lib/intro";

// Lazy art: the real src is set by useChapters about one screen ahead.
const Art = ({ src, alt, className, testId }) => <img data-src={src} alt={alt} className={`ch-img ${className}`} decoding="async" data-testid={testId} />;

// Static colour splats, painted once into images (no live canvases).
const splashUrls = () =>
  [0, 1, 2, 3, 4, 5, 6].map((i) => {
    const c = document.createElement("canvas");
    c.width = c.height = 360;
    const g = c.getContext("2d");
    const s = makeSplat(180, 160, 1.7 + (i % 3) * 0.25);
    drawSplat(g, s);
    growDrips(g, s, 99);
    return c.toDataURL("image/png");
  });

// Phones load the same splats as files (exported once) instead of painting them at runtime.
const stillSplashes = () => [0, 1, 2, 3, 4, 5, 6].map((i) => `/chapters/m/splash-${i}.webp`);
const Splashes = () => {
  const [urls] = useState(BUTTER ? stillSplashes : splashUrls);
  const held = useIntroHold();
  return (
    <div className="ch-splashes" aria-hidden="true">
      {urls.map((u, i) => (
        <img key={i} className={`ch-splash s${i}`} src={held ? undefined : u} alt="" />
      ))}
    </div>
  );
};

// Phones show the finished henna as one image, so no SVG is built (no React render) mid-scroll.
const StillPalm = ({ palmRef }) => (
  <div className="ch-palm" ref={palmRef} data-testid="mehendi-palm">
    <img className="pm-still" src="/chapters/m/palm-done.webp" width="937" height="2247" alt="An open palm with henna drawn on it" loading="lazy" decoding="async" />
  </div>
);

const Palm = ({ palmRef }) => {
  const [data, setData] = useState(null);
  useEffect(() => {
    if (BUTTER) return undefined;
    const el = palmRef.current;
    const io = new IntersectionObserver(
      (es) => {
        if (!es.some((e) => e.isIntersecting)) return;
        io.disconnect();
        fetch("/chapters/palm.json")
          .then((r) => r.json())
          .then(setData);
      },
      { rootMargin: "100% 0px" },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [palmRef]);
  return (
    <div className="ch-palm" ref={palmRef} data-testid="mehendi-palm">
      {data && (
        <svg viewBox={`40 140 ${data.w - 60} ${data.h - 140}`} role="img" aria-label="An open palm with henna being drawn on it">
          <g className="pm-skin">{data.sil.map((d, i) => <path key={i} d={d} />)}</g>
          <g className="pm-outline">{data.outline.map((d, i) => <path key={i} d={d} />)}</g>
          {data.groups.map((g) => (
            <g key={g.name} className="pm-group" data-group={g.name}>
              <g className="pm-fills">
                {g.fills.map(([d, e], i) => (
                  <path key={i} d={d} style={{ "--e": e }} />
                ))}
              </g>
              <g className="pm-strokes">
                {g.strokes.map(([d, s, e], i) => (
                  <path key={i} d={d} pathLength="1" style={{ "--s": s, "--r": (1 / Math.max(0.01, e - s)).toFixed(3) }} />
                ))}
              </g>
            </g>
          ))}
        </svg>
      )}
    </div>
  );
};

const Petals = () => BUTTER ? null : (
  <div className="ch-petals" aria-hidden="true">
    {Array.from({ length: 32 }, (_, i) => (
      <span key={i} className={`ch-petal p${i % 3}${i >= 28 ? " is-wide" : ""}`} />
    ))}
  </div>
);

const RiseLanterns = () => (
  <div className="ch-rise" aria-hidden="true">
    {Array.from({ length: 14 }, (_, i) => (
      <span key={i} className="ch-rise-l" style={{ left: `${6 + ((i * 37) % 88)}%`, "--s": 0.55 + ((i * 7) % 5) * 0.12, "--k": (i * 5) % 7 }}>
        <SpriteLantern w={64} />
      </span>
    ))}
  </div>
);

const Spotlights = () => BUTTER ? null : (
  <div className="ch-spots" aria-hidden="true">
    <span className="spot a" />
    <span className="spot b" />
    <span className="spot c" />
  </div>
);

const Dhol = ({ c }) => {
  const [beat, setBeat] = useState(0);
  return (
    <button
      type="button"
      className={`ch-dhol${beat ? (beat % 2 ? " beat-a" : " beat-b") : ""}`}
      data-beat={beat}
      onClick={() => {
        playDhol();
        setBeat((b) => b + 1);
      }}
      aria-label={c.dholLabel}
      data-testid="sangeet-dhol-button"
    >
      <Art src={c.art.dhol} alt="" className="ch-dhol-img" testId="sangeet-dhol-art" />
    </button>
  );
};

const Hero = ({ c, palmRef }) => {
  if (c.slug === "haldi")
    return (
      <>
        <Splashes />
        <Art src={c.art.urn} alt={c.alt} className="ch-urn" testId="haldi-urn" />
      </>
    );
  if (c.slug === "mehendi") return BUTTER ? <StillPalm palmRef={palmRef} /> : <Palm palmRef={palmRef} />;
  if (c.slug === "sangeet")
    return (
      <>
        <div className="ch-disco-wrap">
          <Art src={c.art.disco} alt={c.alt} className="ch-disco" testId="sangeet-disco" />
        </div>
        <Dhol c={c} />
      </>
    );
  if (c.slug === "wedding")
    return (
      <>
        <Petals />
        {/* The car box has the car's aspect, so the shadows and petal heaps stay locked to the tyres while it rises. */}
        <div className="ch-car-box" data-testid="wedding-car-box">
          <span className="ch-car-shadow" aria-hidden="true">
            <i />
            <i />
          </span>
          <Art src={c.art.car} alt={c.alt} className="ch-car" testId="wedding-car" />
          <Art src={c.art.heap} alt="" className="ch-heap ch-heap-l" testId="wedding-heap-left" />
          <Art src={c.art.heap} alt="" className="ch-heap ch-heap-r" testId="wedding-heap-right" />
        </div>
      </>
    );
  return (
    <>
      <Art src={c.art.palace} alt={c.alt} className="ch-palace" testId="reception-palace" />
      <Boats />
      <RiseLanterns />
    </>
  );
};

export const Chapters = ({ chapters, labels, rootRef, palmRef }) => (
  <div className="chapters" ref={rootRef} data-testid="chapters">
    {!BUTTER && <BackdropSprites />}
    {chapters.map((c, i) => (
      // The track reserves the chapter's whole scroll length in CSS (1 + 1.5 screens); the section sticks inside it.
      <div className="ch-track" key={c.slug} data-track={c.slug} style={{ zIndex: 10 + i }}>
      <section
        id={`chapter-${c.slug}`}
        className={`chapter ch-${c.slug}`}
        data-chapter={c.slug}
        style={{ "--ch-bg": c.bg, "--ch-ink": c.ink, "--ch-soft": c.soft }}
        aria-labelledby={`ch-name-${c.slug}`}
        data-testid={`chapter-${c.slug}`}
      >
        <div className="ch-bg" aria-hidden="true">
          <Backdrop slug={c.slug} />
          {c.slug === "wedding" && !BUTTER && <canvas className="bd-fx" data-testid="wedding-fx" />}
          {c.slug === "sangeet" && (
            <>
              <span className="ch-glow" />
              <Spotlights />
              {!BUTTER && <canvas className="ch-confetti" data-testid="sangeet-confetti" />}
            </>
          )}
        </div>
        {c.slug === "wedding" && <img data-src={c.art.aisle} alt="" className="ch-aisle" decoding="async" data-testid="wedding-aisle" />}
        <div className="ch-copy">
          <h2 className="ch-name" id={`ch-name-${c.slug}`} data-testid={`chapter-name-${c.slug}`}>
            {c.name}
          </h2>
          <p className="ch-when" data-testid={`chapter-when-${c.slug}`}>
            {/* Date and time stay together; on phones the venue takes its own line and the separator drops. */}
            <span className="ch-when-dt">{c.when.split(" · ").slice(0, -1).join(" · ")}</span>
            <span className="ch-when-sep"> · </span>
            <span className="ch-when-part ch-venue">{c.when.split(" · ").pop()}</span>
          </p>
          <p className="ch-dress" data-testid={`chapter-dress-${c.slug}`}>
            <span className="ch-dress-label">{labels.dress}</span> {c.dress}
          </p>
        </div>
        <div className="ch-hero" data-testid={`chapter-hero-${c.slug}`}>
          <Hero c={c} palmRef={palmRef} />
        </div>
        {!BUTTER && c.slug !== "wedding" && c.slug !== "sangeet" && <canvas className="bd-fx" aria-hidden="true" data-testid={`${c.slug}-fx`} />}
      </section>
      </div>
    ))}
  </div>
);
