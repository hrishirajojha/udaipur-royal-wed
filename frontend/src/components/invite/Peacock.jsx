const FEATHERS = Array.from({ length: 15 }, (_, i) => -78 + (i * 156) / 14);

const Feather = ({ a, i }) => (
  <g transform={`rotate(${a})`}>
    <path d="M0 0L0 -112" stroke="#C9A24B" strokeOpacity="0.7" strokeWidth="1.2" />
    <path d="M0 -60C-9 -80-10-104 0-128C10-104 9-80 0-60Z" fill="url(#pc-plume)" />
    <ellipse cy="-114" rx="9" ry="12" fill="#C9A24B" />
    <ellipse cy="-114" rx="6.8" ry="9.4" fill="#0e6b55" />
    <ellipse className="pc-eye" cy="-113" rx="4" ry="5.6" fill="#1c2760" style={{ animationDelay: `${(i % 5) * 0.18}s` }} />
    <ellipse cy="-114.5" rx="1.6" ry="2.2" fill="#5fd0c0" />
  </g>
);

export const Peacock = ({ style, onTap, fanned, headRef, btnRef, idle }) => (
  <button
    ref={btnRef}
    type="button"
    className={`peacock${fanned ? " is-fanned" : ""}${idle ? " is-idle" : ""}`}
    style={style}
    onClick={onTap}
    aria-label="Peacock on the railing: tap to fan its tail"
    data-testid="peacock"
  >
    <svg viewBox="0 0 220 300" focusable="false" aria-hidden="true">
      <defs>
        <linearGradient id="pc-body" x1="0" y1="0" x2="0.4" y2="1">
          <stop offset="0%" stopColor="#2b62c4" />
          <stop offset="100%" stopColor="#123a86" />
        </linearGradient>
        <linearGradient id="pc-train" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#167a64" />
          <stop offset="100%" stopColor="#0c4a46" />
        </linearGradient>
        <linearGradient id="pc-plume" x1="0" y1="1" x2="0" y2="0">
          <stop offset="0%" stopColor="#0c4a46" />
          <stop offset="100%" stopColor="#2f9a6a" />
        </linearGradient>
      </defs>
      <g className="pc-fan" transform="translate(104 176)">
        {FEATHERS.map((a, i) => (
          <Feather key={i} a={a} i={i} />
        ))}
      </g>
      <g className="pc-train">
        <path d="M112 196C140 214 170 246 214 292L192 296C160 262 130 236 102 212Z" fill="url(#pc-train)" />
        {[0.2, 0.42, 0.64, 0.86].map((t) => (
          <ellipse key={t} cx={112 + t * 90} cy={204 + t * 86} rx="4.4" ry="3" fill="#C9A24B" opacity="0.85" />
        ))}
      </g>
      <path d="M96 214L92 276M112 214L114 276" stroke="#b08a52" strokeWidth="3" strokeLinecap="round" />
      <path d="M84 150C66 172 70 210 100 218C126 222 134 196 124 172C116 154 100 144 84 150Z" fill="url(#pc-body)" />
      <path d="M100 168C114 172 124 186 122 204C112 196 102 186 100 168Z" fill="#8a6a3a" opacity="0.85" />
      <path d="M102 172C112 178 118 188 118 198" stroke="#C9A24B" strokeOpacity="0.6" strokeWidth="1" fill="none" />
      <g className="pc-head" ref={headRef}>
        <path d="M88 156C84 134 82 116 86 100L96 100C96 118 98 136 100 154Z" fill="url(#pc-body)" />
        <ellipse cx="90" cy="94" rx="11" ry="10" fill="#2b62c4" />
        <path d="M80 94L68 98L80 100Z" fill="#C9A24B" />
        <ellipse cx="86" cy="91" rx="3.6" ry="2.6" fill="#F7EBD3" />
        <circle cx="85.4" cy="91" r="1.5" fill="#0b1230" />
        <g stroke="#2b62c4" strokeWidth="1.1">
          <path d="M90 84L84 66M92 84L92 64M94 84L100 66" />
        </g>
        <circle cx="84" cy="65" r="2.6" fill="#C9A24B" />
        <circle cx="92" cy="63" r="2.6" fill="#C9A24B" />
        <circle cx="100" cy="65" r="2.6" fill="#C9A24B" />
      </g>
    </svg>
  </button>
);
