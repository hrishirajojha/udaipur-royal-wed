import { useEffect, useRef, useState } from "react";
import { tileHeights, tileSrc } from "@/lib/strip";
import { Glints } from "@/components/invite/Ornaments";
import { Rangoli } from "@/components/invite/Rangoli";
import { fairyLights, lightsBand } from "@/lib/fairylights";
import { BUTTER } from "@/lib/device";
import { useIntroHold } from "@/lib/intro";

// Phones (<700px) always take the 828px-wide tiles, whatever their pixel ratio (REQ-468).
const Tile = ({ cfg, i, h, onLoad, near, held }) => (
  <picture className="strip-pic">
    <source media="(max-width: 699px)" srcSet={near ? tileSrc(cfg, i + 1).replace("/strip/", "/strip/m/") : undefined} />
    <img
    className={i === 0 ? "strip-tile strip-tile-1" : "strip-tile"}
    src={near ? tileSrc(cfg, i + 1) : undefined}
    alt={i === 0 ? cfg.alt : ""}
    width={cfg.tileWidth}
    height={h}
    style={{ aspectRatio: `${cfg.tileWidth} / ${h}` }}
    loading={i === 0 ? "eager" : "lazy"}
    decoding="async"
    fetchPriority={i === 0 && !held ? "high" : "low"}
    onLoad={onLoad}
    data-testid={`strip-tile-${i + 1}`}
  />
  </picture>
);

// Tiles past the eager count get their src only when they come within ~1.5 screens of the viewport.
const useNearTiles = (ref, eager) => {
  const [near, setNear] = useState(() => new Set());
  const held = useIntroHold();
  useEffect(() => {
    if (held) return undefined;
    const imgs = [...ref.current.querySelectorAll(".strip-tile")].slice(eager);
    const io = new IntersectionObserver(
      (entries) => {
        const hit = entries.filter((e) => e.isIntersecting).map((e) => imgs.indexOf(e.target) + eager);
        if (hit.length) setNear((s) => new Set([...s, ...hit]));
      },
      { rootMargin: "150% 0px 150% 0px" },
    );
    imgs.forEach((im) => io.observe(im));
    return () => io.disconnect();
  }, [ref, eager, held]);
  return near;
};

const FairyLights = ({ lights, L }) => {
  const ref = useRef(null);
  const [top, bot] = lightsBand(lights);
  useEffect(() => fairyLights(ref.current, lights, L.k, top), [lights, L.k, top]);
  return <canvas className="fairy-lights" ref={ref} style={{ top: top * L.k, height: (bot - top) * L.k }} aria-hidden="true" data-testid="fairy-lights" />;
};

// Grain starts where strip-01's painted sky is masked away, so nothing sits over the live sky.
const grainStyle = (cfg, L) => {
  const top = 0.45 * L.tileH;
  const m = `linear-gradient(to bottom, transparent 0, #000 ${Math.round(0.25 * L.tileH)}px, #000 88%, transparent 100%)`;
  return { top, height: cfg.grainEnd * L.tileH - top, WebkitMaskImage: m, maskImage: m };
};

export const Strip = ({ cfg, L, artRef, onFirstLoad, lights, children }) => {
  const ref = useRef(null);
  const near = useNearTiles(ref, cfg.eager);
  const held = useIntroHold();
  const A = cfg.art;
  return (
    <div
      className="strip"
      ref={ref}
      data-testid="strip"
      data-layout={L.mode}
      style={{ top: L.offset, width: L.stripW, marginLeft: -L.stripW / 2, height: L.stripH }}
    >
      {tileHeights(cfg).map((h, i) => (
        <Tile key={i} cfg={cfg} i={i} h={h} near={i === 0 || (!held && (i < cfg.eager || near.has(i)))} held={held} onLoad={i === 0 ? onFirstLoad : undefined} />
      ))}
      {!BUTTER && <div className="strip-grain" data-testid="grain" aria-hidden="true" style={grainStyle(cfg, L)} />}
      <svg className="strip-art" ref={artRef} viewBox={`0 0 ${cfg.tileWidth} ${L.artH}`} preserveAspectRatio="none" aria-hidden="true" focusable="false">
        <defs>
          <radialGradient id="glint-arm">
            <stop offset="0%" stopColor="#FFF6DE" stopOpacity="0.95" />
            <stop offset="100%" stopColor="#FFE3A3" stopOpacity="0" />
          </radialGradient>
        </defs>
        {!BUTTER && <Glints box={A.facade} count={A.glints} />}
        <Rangoli edge={A.rangoliEdge} axis={A.axis} />
      </svg>
      {lights && <FairyLights lights={A.lights} L={L} />}
      {children}
    </div>
  );
};
