import { SpriteLantern } from "@/components/invite/SpriteLantern";

export const LanternField = ({ items, bind, layers }) => (
  <>
    {layers.map((layer) => (
      <div key={layer} className={`ln-layer ln-${layer}`} data-testid={`lanterns-${layer}`}>
        {items.map((it, i) =>
          it.layer === layer ? (
            <div key={i} className="ln" ref={bind(i)} style={{ width: it.size, height: Math.round(it.size * 1.3) }}>
              <div className="ln-float" style={{ animationDuration: `${it.dur}s`, animationDelay: `${it.delay}s` }}>
                <div className="ln-sway" style={{ animationDuration: `${it.swayDur}s`, animationDelay: `${it.delay / 3}s` }}>
                  <SpriteLantern w={it.size > 70 ? 128 : 64} />
                </div>
              </div>
            </div>
          ) : null,
        )}
      </div>
    ))}
  </>
);

export const GuestLantern = ({ name, guestRef }) => (
  <div className="ln ln-guest" ref={guestRef} data-testid="guest-lantern" aria-hidden="true">
    <div className="ln-float">
      <div className="ln-sway">
        <SpriteLantern w={128} />
        <p className={`ln-guest-text${name.length > 11 ? " is-long" : ""}`} data-testid="guest-lantern-text">
          {name}
        </p>
      </div>
    </div>
  </div>
);
