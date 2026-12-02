const TORAN_STEP = 96;

const Bead = ({ x, y, i }) => <circle cx={x} cy={y} r="6.2" fill={i % 3 === 1 ? "#F7C35A" : "url(#marigold)"} />;

const Leaf = ({ x, y, rot = 0, s = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <path d="M0 0C9 9 10 30 0 46C-10 30-9 9 0 0Z" fill="url(#mango)" />
    <path d="M0 3V42" stroke="#9fc46a" strokeOpacity="0.55" strokeWidth="0.9" />
  </g>
);

const Scallop = ({ i }) => {
  const beads = [];
  for (let b = 0; b <= 12; b++) {
    const t = b / 12;
    beads.push(<Bead key={b} i={b} x={t * TORAN_STEP} y={12 + 30 * 4 * t * (1 - t)} />);
  }
  return (
    <g transform={`translate(${i * TORAN_STEP} 0)`}>
      <g className="toran-swing" style={{ animationDelay: `${-(i % 5) * 0.7}s` }}>
        {beads}
        <Leaf x={TORAN_STEP / 2 - 9} y={44} rot={14} s={0.62} />
        <Leaf x={TORAN_STEP / 2 + 9} y={44} rot={-14} s={0.62} />
        <circle cx={TORAN_STEP / 2} cy={46} r="5" fill="#C2406F" />
      </g>
      <Leaf x={0} y={10} s={0.9} />
      <circle cx="0" cy="10" r="7" fill="#F2A93B" />
    </g>
  );
};

export const Toran = ({ vw, toranRef }) => {
  const n = Math.ceil(vw / TORAN_STEP) + 1;
  const w = n * TORAN_STEP;
  return (
    <div className="toran" ref={toranRef} data-testid="toran" aria-hidden="true">
      <svg viewBox={`${(w - vw) / -2} -4 ${vw} 92`} width={vw} height="92" focusable="false">
        <defs>
          <radialGradient id="marigold" cx="40%" cy="35%" r="70%">
            <stop offset="0%" stopColor="#F7C35A" />
            <stop offset="60%" stopColor="#F2A93B" />
            <stop offset="100%" stopColor="#C9682A" />
          </radialGradient>
          <linearGradient id="mango" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#3f7d3a" />
            <stop offset="100%" stopColor="#1f4d2a" />
          </linearGradient>
        </defs>
        <rect x={(w - vw) / -2} y="6" width={w} height="3" fill="#8a5a24" />
        {Array.from({ length: n }, (_, i) => (
          <Scallop key={i} i={i} />
        ))}
      </svg>
    </div>
  );
};

const Parakeet = () => (
  <svg viewBox="0 0 120 60" focusable="false">
    <path className="pk-tail" d="M44 33C30 36 14 42 2 50C16 44 31 41 46 38Z" fill="#2f7d45" />
    <path d="M40 30C48 22 66 20 78 24C88 27 92 32 90 36C80 40 60 41 46 38Z" fill="url(#pk-body)" />
    <path className="pk-wing pk-wing-far" d="M58 28C54 16 58 6 66 2C68 12 68 20 64 29Z" fill="#2e8a4a" />
    <circle cx="84" cy="28" r="7" fill="url(#pk-body)" />
    <path d="M90 26C96 26 98 30 95 34C93 31 91 30 89 31Z" fill="#C2406F" />
    <path d="M78 31C81 34 85 35 88 33" stroke="#123d26" strokeWidth="1.1" fill="none" />
    <circle cx="86" cy="26.5" r="1.3" fill="#1b1b1b" />
    <circle cx="86.4" cy="26.1" r="0.45" fill="#F7EBD3" />
    <path className="pk-wing" d="M54 30C50 46 54 56 64 59C64 48 64 40 62 31Z" fill="#46a85a" />
    <path d="M56 33C55 42 58 50 63 54" stroke="#C9A24B" strokeOpacity="0.6" strokeWidth="0.8" fill="none" />
  </svg>
);

export const Flock = ({ flockRef }) => (
  <div className="flock" ref={flockRef} data-testid="parakeet-flock" aria-hidden="true">
    <svg width="0" height="0" className="svg-defs" focusable="false">
      <defs>
        <linearGradient id="pk-body" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#8fd16f" />
          <stop offset="100%" stopColor="#2f8f4a" />
        </linearGradient>
      </defs>
    </svg>
    {[0, 1, 2, 3, 4, 5].map((i) => (
      <div key={i} className={`pk pk-${i}`}>
        <Parakeet />
      </div>
    ))}
  </div>
);

const rng = (seed) => () => {
  seed = (seed * 1664525 + 1013904223) % 4294967296;
  return seed / 4294967296;
};

export const Glints = ({ box, count }) => {
  const r = rng(29);
  const [x0, y0, x1, y1] = box;
  return (
    <g className="glints" data-testid="glints">
      {Array.from({ length: count }, (_, i) => (
        <g key={i} transform={`translate(${(x0 + r() * (x1 - x0)).toFixed(0)} ${(y0 + r() * (y1 - y0)).toFixed(0)})`}>
          <g className="glint" style={{ animationDuration: `${(5 + r() * 5).toFixed(1)}s`, animationDelay: `${(-r() * 10).toFixed(1)}s` }}>
            <ellipse rx="16" ry="1.6" fill="url(#glint-arm)" />
            <ellipse rx="1.6" ry="16" fill="url(#glint-arm)" />
            <circle r="3" fill="#FFF6DE" />
          </g>
        </g>
      ))}
    </g>
  );
};
