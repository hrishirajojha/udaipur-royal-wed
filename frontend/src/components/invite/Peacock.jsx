import { useIntroHold } from "@/lib/intro";
// Painted peacock sprite (generated parts): body on the rail, a head layer that turns, and a fanned tail for the tap.
export const PEACOCK_ASPECT = 1926 / 1882;
export const PEACOCK_FEET = [0.3951, 0.475];
const SHIMMER_MASK = { WebkitMaskImage: "url(/peacock/peacock-fan.webp)", maskImage: "url(/peacock/peacock-fan.webp)" };

export const Peacock = ({ style, onTap, fanned, headRef, btnRef, idle }) => {
  const held = useIntroHold();
  const src = (f) => (held ? undefined : `/peacock/${f}.webp`);
  return (
  <button
    ref={btnRef}
    type="button"
    className={`peacock${fanned ? " is-fanned" : ""}${idle ? " is-idle" : ""}`}
    style={style}
    onClick={onTap}
    aria-label="Peacock on the stair rail: tap to fan its tail"
    data-testid="peacock"
  >
    <img className="pc-layer pc-fan" src={src("peacock-fan")} alt="" draggable="false" decoding="async" loading="lazy" crossOrigin="anonymous" />
    <span className="pc-layer pc-shimmer" style={held ? undefined : SHIMMER_MASK} aria-hidden="true" />
    <img className="pc-layer pc-body" src={src("peacock-body")} alt="" draggable="false" decoding="async" loading="lazy" />
    <img className="pc-layer pc-head" ref={headRef} src={src("peacock-head")} alt="" draggable="false" decoding="async" loading="lazy" />
  </button>
  );
};
