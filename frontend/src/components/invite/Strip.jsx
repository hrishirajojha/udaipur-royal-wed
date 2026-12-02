import { useEffect, useRef, useState } from "react";
import { tileHeights, tileSrc } from "@/lib/strip";
import { Glints } from "@/components/invite/Ornaments";
import { Rangoli } from "@/components/invite/Rangoli";

const Tile = ({ cfg, i, h, onLoad, near }) => (
  <img
    className="strip-tile"
    src={near ? tileSrc(cfg, i + 1) : undefined}
    alt={i === 0 ? cfg.alt : ""}
    width={cfg.tileWidth}
    height={h}
    style={{ aspectRatio: `${cfg.tileWidth} / ${h}` }}
    loading={i < cfg.eager ? "eager" : "lazy"}
    decoding="async"
    fetchPriority={i === 0 ? "high" : "low"}
    onLoad={onLoad}
    data-testid={`strip-tile-${i + 1}`}
  />
);

// Tiles past the eager count get their src only when they come within ~1 screen of the viewport.
const useNearTiles = (ref, eager) => {
  const [near, setNear] = useState(() => new Set());
  useEffect(() => {
    const imgs = [...ref.current.querySelectorAll(".strip-tile")].slice(eager);
    const io = new IntersectionObserver(
      (entries) => {
        const hit = entries.filter((e) => e.isIntersecting).map((e) => imgs.indexOf(e.target) + eager);
        if (hit.length) setNear((s) => new Set([...s, ...hit]));
      },
      { rootMargin: "60% 0px 60% 0px" },
    );
    imgs.forEach((im) => io.observe(im));
    return () => io.disconnect();
  }, [ref, eager]);
  return near;
};

export const Strip = ({ cfg, L, skyRef, artRef, onFirstLoad, children }) => {
  const ref = useRef(null);
  const near = useNearTiles(ref, cfg.eager);
  const A = cfg.art;
  return (
    <div
      className="strip"
      ref={ref}
      data-testid="strip"
      data-layout={L.mode}
      style={{ top: L.offset, width: L.stripW, marginLeft: -L.stripW / 2, height: L.stripH }}
    >
      {L.ext > 0 && <div className="strip-ext" style={{ height: L.ext + 2, top: -L.ext, background: cfg.skyTop }} aria-hidden="true" />}
      {tileHeights(cfg).map((h, i) => (
        <Tile key={i} cfg={cfg} i={i} h={h} near={i < cfg.eager || near.has(i)} onLoad={i === 0 ? onFirstLoad : undefined} />
      ))}
      {L.ext > 0 && <div className="strip-ext-blend" style={{ background: `linear-gradient(${cfg.skyTop}, transparent)` }} aria-hidden="true" />}
      <div className="strip-sky" ref={skyRef} data-testid="sky-overlay" aria-hidden="true" style={{ top: -L.ext, height: L.ext + cfg.skyOverlayEnd * L.tileH }} />
      <div className="strip-grain" data-testid="grain" aria-hidden="true" style={{ top: -L.ext, height: L.ext + cfg.grainEnd * L.tileH }} />
      <svg className="strip-art" ref={artRef} viewBox={`0 0 ${cfg.tileWidth} ${L.artH}`} preserveAspectRatio="none" aria-hidden="true" focusable="false">
        <defs>
          <radialGradient id="glint-arm">
            <stop offset="0%" stopColor="#FFF6DE" stopOpacity="0.95" />
            <stop offset="100%" stopColor="#FFE3A3" stopOpacity="0" />
          </radialGradient>
        </defs>
        <Glints box={A.facade} count={A.glints} />
        <Rangoli edge={A.rangoliEdge} axis={A.axis} />
      </svg>
      {children}
    </div>
  );
};
