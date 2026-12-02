export const LanternDefs = () => (
  <svg className="svg-defs" width="0" height="0" aria-hidden="true" focusable="false">
    <defs>
      <radialGradient id="lantern-glow" cx="50%" cy="58%" r="62%">
        <stop offset="0%" stopColor="#F7EBD3" />
        <stop offset="18%" stopColor="#F2A93B" />
        <stop offset="55%" stopColor="#E8892B" />
        <stop offset="100%" stopColor="#C2406F" />
      </radialGradient>
      <radialGradient id="guest-glow" cx="50%" cy="55%" r="65%">
        <stop offset="0%" stopColor="#E8892B" />
        <stop offset="45%" stopColor="#C2406F" />
        <stop offset="100%" stopColor="#6E1838" />
      </radialGradient>
      <symbol id="lantern-art" viewBox="0 0 100 130">
        <path d="M31 15C9 31 7 79 27 111H73C93 79 91 31 69 15Z" fill="url(#lantern-glow)" />
        <g fill="none" stroke="#C2406F" strokeOpacity="0.55" strokeWidth="1.3">
          <path d="M38 15C27 45 27 85 39 111" />
          <path d="M44 15C39 45 39 85 45 111" />
          <path d="M50 15V111" />
          <path d="M56 15C61 45 61 85 55 111" />
          <path d="M62 15C73 45 73 85 61 111" />
        </g>
        <rect x="33" y="9" width="34" height="6" rx="2" fill="#C9A24B" />
        <rect x="29" y="110" width="42" height="6" rx="2" fill="#C9A24B" />
        <ellipse cx="50" cy="104" rx="7" ry="4" fill="#F7EBD3" fillOpacity="0.85" />
      </symbol>
      <symbol id="guest-art" viewBox="0 0 100 130">
        <path d="M29 15C5 33 4 80 25 112H75C96 80 95 33 71 15Z" fill="url(#guest-glow)" />
        <g fill="none" stroke="#F2A93B" strokeOpacity="0.28" strokeWidth="0.9">
          <path d="M36 15C24 45 24 85 37 112" />
          <path d="M43 15C37 45 37 85 44 112" />
          <path d="M50 15V112" />
          <path d="M57 15C63 45 63 85 56 112" />
          <path d="M64 15C76 45 76 85 63 112" />
        </g>
        <rect x="31" y="8" width="38" height="7" rx="2" fill="#C9A24B" />
        <rect x="27" y="111" width="46" height="7" rx="2" fill="#C9A24B" />
      </symbol>
    </defs>
  </svg>
);

const Art = ({ id }) => (
  <>
    <svg viewBox="0 0 100 130" className="ln-bloom" focusable="false">
      <use href={`#${id}`} />
    </svg>
    <svg viewBox="0 0 100 130" className="ln-art" focusable="false">
      <use href={`#${id}`} />
    </svg>
  </>
);

export const LanternField = ({ items, bind, layers }) => (
  <>
    {layers.map((layer) => (
      <div key={layer} className={`ln-layer ln-${layer}`} data-testid={`lanterns-${layer}`}>
        {items.map((it, i) =>
          it.layer === layer ? (
            <div key={i} className="ln" ref={bind(i)} style={{ width: it.size, height: Math.round(it.size * 1.3) }}>
              <div className="ln-float" style={{ animationDuration: `${it.dur}s`, animationDelay: `${it.delay}s` }}>
                <div className="ln-sway" style={{ animationDuration: `${it.swayDur}s`, animationDelay: `${it.delay / 3}s` }}>
                  <Art id="lantern-art" />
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
        <Art id="guest-art" />
        <p className={`ln-guest-text${name.length > 11 ? " is-long" : ""}`} data-testid="guest-lantern-text">
          {name}
        </p>
      </div>
    </div>
  </div>
);
