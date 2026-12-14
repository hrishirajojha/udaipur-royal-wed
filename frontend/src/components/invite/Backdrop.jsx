import { PHONE_MQ } from "@/lib/device";
import { useIntroHold } from "@/lib/intro";
// Layered paper-cut backgrounds behind each chapter hero (back 0.3x / mid 0.6x / front 1.2x).
const Img = ({ src, className }) => <img data-src={src} alt="" className={`ch-img bd-img ${className}`} decoding="async" />;

export const BackdropSprites = () => (
  <svg width="0" height="0" style={{ position: "absolute" }} aria-hidden="true" focusable="false">
    <defs>
      <radialGradient id="bd-mg" cx="45%" cy="40%" r="60%">
        <stop offset="0" stopColor="#FFC23D" />
        <stop offset="0.6" stopColor="#F08A1C" />
        <stop offset="1" stopColor="#B85A0C" />
      </radialGradient>
      <linearGradient id="bd-brass" x1="0" x2="1">
        <stop offset="0" stopColor="#7A5418" />
        <stop offset="0.45" stopColor="#E3BE6A" />
        <stop offset="1" stopColor="#8C6420" />
      </linearGradient>
    </defs>
    <symbol id="bd-marigold" viewBox="0 0 20 20">
      <circle cx="10" cy="10" r="9" fill="url(#bd-mg)" />
      <path d="M10 2.5v15M2.5 10h15M4.7 4.7l10.6 10.6M15.3 4.7 4.7 15.3" stroke="#B8560A" strokeWidth="0.8" opacity="0.55" />
    </symbol>
    <symbol id="bd-leaf" viewBox="0 0 20 44">
      <path d="M10 0C19 12 17 30 10 44 3 30 1 12 10 0Z" fill="#3E6B1F" />
      <path d="M10 2v40" stroke="#2A4A12" strokeWidth="1" />
    </symbol>
    <symbol id="bd-bell" viewBox="0 0 30 52">
      <path d="M15 0v12" stroke="#7A5418" strokeWidth="2" />
      <path d="M15 11c-7 0-10 7-10 16 0 7-3 10-4 12h28c-1-2-4-5-4-12 0-9-3-16-10-16Z" fill="url(#bd-brass)" />
      <rect x="1" y="38" width="28" height="3" rx="1.5" fill="#8C6420" />
      <circle cx="15" cy="46" r="4" fill="#B8862F" />
    </symbol>
  </svg>
);

const Toran = () => (
  <div className="bd-toran" aria-hidden="true">
    <div className="bd-toran-rope" />
    {[0, 1, 2].map((g) => (
      <div key={g} className="bd-toran-row" style={{ "--d": `${g * -1.3}s` }}>
        {Array.from({ length: 18 }, (_, i) => (
          <svg key={i} className={`bd-toran-item${i % 2 ? " is-mg" : ""}${i % 3 === g ? "" : " is-off"}`} viewBox={i % 2 ? "0 0 20 20" : "0 0 20 44"}>
            {i % 3 === g && <use href={i % 2 ? "#bd-marigold" : "#bd-leaf"} />}
          </svg>
        ))}
      </div>
    ))}
    {["l", "r"].map((s) => (
      <svg key={s} className={`bd-bell bd-bell-${s}`} viewBox="0 0 30 52">
        <use href="#bd-bell" />
      </svg>
    ))}
  </div>
);

const Strings = ({ kind, list }) => (
  <div className={`bd-strings bd-strings-${kind}`} aria-hidden="true">
    {list.map(([x, len, d], i) => (
      <span key={i} className={`bd-string${i > 1 ? " is-wide" : ""}`} style={{ left: `${x}%`, height: `${len}%`, "--d": `${d}s` }} />
    ))}
  </div>
);

const Birds = ({ kind, n }) => (
  <div className={`bd-birds bd-${kind}`} aria-hidden="true">
    {Array.from({ length: n }, (_, i) => (
      <svg key={i} className={`bd-bird b${i}`} viewBox="0 0 80 50">
        <path className="bd-wing-b" d="M50 27C54 15 62 7 72 4c-3 10-9 18-15 25Z" />
        <path d="M60 21c6 0 10 4 9 8l7 2-8 2c-3 4-10 6-18 6-10 0-21-2-32-4L1 41l14-9c10-7 27-11 45-11Z" />
        <path className="bd-wing-f" d="M46 25C42 13 31 4 18 1c5 9 10 17 13 26Z" />
        <circle cx="64" cy="26" r="1.6" fill="#1a1a1a" />
      </svg>
    ))}
  </div>
);

// Fairy lights: two criss-cross catenaries below the copy, plus a swag along the top edge.
const LIGHTS = [
  [[0, 34], [50, 62], [100, 46]],
  [[0, 48], [50, 60], [100, 32]],
  [[0, 3], [50, 9], [100, 3]],
];
const qp = ([a, c, b], t) => [0, 1].map((k) => (1 - t) * (1 - t) * a[k] + 2 * (1 - t) * t * c[k] + t * t * b[k]);
const FairyLights = () => (
  <div className="bd-lights" aria-hidden="true">
    <svg viewBox="0 0 100 100" preserveAspectRatio="none">
      {LIGHTS.map(([a, c, b], i) => (
        <path key={i} d={`M${a} Q${c} ${b}`} vectorEffect="non-scaling-stroke" />
      ))}
    </svg>
    {[0, 1, 2].map((g) => (
      <span key={g} className="bd-bulbs" style={{ "--d": `${g * -0.87}s` }}>
        {LIGHTS.flatMap((L, i) =>
          Array.from({ length: 15 }, (_, k) => k).filter((k) => (k + i) % 3 === g).map((k) => {
            const [x, y] = qp(L, (k + 0.5) / 15);
            return <span key={`${i}-${k}`} className="bd-bulb" style={{ left: `${x}%`, top: `${y}%` }} />;
          }),
        )}
      </span>
    ))}
  </div>
);

const Bangles = () =>
  ["l", "r"].map((s) => (
    <div key={s} className={`bd-bangles bd-bangles-${s}`} aria-hidden="true">
      {["#2E7D4F", "#C2406F", "#D9A23A", "#2E7D4F", "#E07A9C", "#D9A23A", "#C2406F"].map((c, i) => (
        <span key={i} style={{ "--c": c }} />
      ))}
      <i className="bd-glint" />
    </div>
  ));

// ~60 scattered round stars (seeded, so every load is the same): varied size and brightness, thinning towards the lake.
const rnd = (i, n) => {
  const x = Math.sin(i * 12.9898 + n * 78.233) * 43758.5453;
  return x - Math.floor(x);
};
const STARS = Array.from({ length: 60 }, (_, i) => {
  const top = rnd(i, 2) ** 1.3 * 56;
  return { left: `${(rnd(i, 1) * 100).toFixed(2)}%`, top: `${top.toFixed(2)}%`, "--d": `${(1 + rnd(i, 3) * 2.2).toFixed(2)}px`, "--o": ((0.35 + rnd(i, 4) * 0.6) * (1 - top / 80)).toFixed(2) };
});

// Painted brass trumpet (left) and wedding dhol (right), cut off by the bottom corners; phones load the pre-blurred /chapters/m/ files.
const Band = () => (
  <div className="bd-band" aria-hidden="true">
    <Img src="/chapters/wedding/trumpet.webp" className="bd-trumpet" />
    <Img src="/chapters/wedding/dhol.webp" className="bd-drum" />
  </div>
);

// Desktop only: small painted white pigeons flapping from a 3-frame wing sprite (CSS steps()).
const PIGEON_SPRITE = { "--pigeon": "url(/chapters/wedding/pigeons.webp)" };
const Pigeons = () => {
  const held = useIntroHold();
  return (
  <div className="bd-birds bd-pigeons" aria-hidden="true" data-testid="wedding-pigeons" style={held ? undefined : PIGEON_SPRITE}>
    {Array.from({ length: 6 }, (_, i) => (
      <i key={i} className={`bd-bird b${i}`} />
    ))}
  </div>
  );
};

const Layer = ({ depth, children }) => (
  <div className={`bd-layer bd-${depth}`} data-depth={depth}>
    <div className="bd-tilt">{children}</div>
  </div>
);

const BACK = {
  haldi: (
    <>
      <span className="bd-sun" />
      <Img src="/chapters/bg/side-haldi.webp" className="bd-side bd-jharokha bd-l" />
      <Img src="/chapters/bg/side-haldi.webp" className="bd-side bd-jharokha bd-r" />
    </>
  ),
  mehendi: (
    <>
      <Img src="/chapters/bg/side-mehendi.webp" className="bd-side bd-leaves bd-l" />
      <Img src="/chapters/bg/side-mehendi.webp" className="bd-side bd-leaves bd-r" />
    </>
  ),
  sangeet: (
    <>
      <span className="bd-mirrors">
        {[1, 2].map((k) => (
          <span key={k} className={`bd-glint-win w${k}`}>
            <span className="bd-glint-dots" />
          </span>
        ))}
      </span>
      <Img src="/chapters/bg/side-sangeet.webp" className="bd-side bd-curtain bd-l" />
      <Img src="/chapters/bg/side-sangeet.webp" className="bd-side bd-curtain bd-r" />
    </>
  ),
  wedding: <Img src="/chapters/bg/side-wedding.webp" className="bd-side bd-canopy" />,
  reception: <span className="bd-horizon" />,
};

const MID = {
  haldi: (
    <>
      <span className="bd-pattern" />
      <Toran />
      <Strings kind="marigold" list={[[1.2, 40, 0], [98.8, 44, -1.6], [5, 30, -0.8], [95, 34, -2.2]]} />
    </>
  ),
  mehendi: (
    <>
      <span className="bd-pattern" />
      <Strings kind="jasmine" list={[[1.2, 46, 0], [98.8, 40, -1.4], [5, 32, -0.6], [95, 36, -2]]} />
    </>
  ),
  sangeet: (
    <>
      <FairyLights />
      <div className="bd-disco-dots">
        {Array.from({ length: 6 }, (_, i) => (
          <span key={i} className={`dd d${i}`} />
        ))}
      </div>
    </>
  ),
  wedding: <span className="bd-pattern" />,
  reception: (
    <span className="bd-twinkles">
      {STARS.map((st, i) => (
        <i key={i} style={st} />
      ))}
    </span>
  ),
};

const FRONT = {
  haldi: (
    <>
      <span className="bd-rays" />
      <Birds kind="parakeets" n={5} />
    </>
  ),
  mehendi: <Bangles />,
  sangeet: null,
  wedding: (
    <>
      <Pigeons />
    </>
  ),
  reception: null,
};

export const Backdrop = ({ slug }) => (
  <div className={`bd bd-${slug}`} data-testid={`backdrop-${slug}`}>
    <Layer depth="back">
      <Img src={`/chapters/bg/${slug}.webp`} className="bd-wide" />
      {BACK[slug]}
    </Layer>
    <Layer depth="mid">{MID[slug]}</Layer>
    <span className="bd-light" />
    <Layer depth="front">{FRONT[slug]}</Layer>
    {slug === "wedding" && (
      <Layer depth={window.matchMedia(PHONE_MQ).matches ? "back" : "front"}>
        <Band />
      </Layer>
    )}
  </div>
);

export const Boats = () => (
  <div className="bd-boats" aria-hidden="true">
    {[0, 1].map((i) => (
      <span key={i} className={`bd-boat k${i}`}>
        <img data-src="/chapters/bg/boat.webp" alt="" className="ch-img" decoding="async" />
      </span>
    ))}
  </div>
);
