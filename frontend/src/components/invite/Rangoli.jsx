// Rangoli border along both carpet edges, revealed by scroll (floral and geometric motifs only).
const offsetLine = ([x0, y0], [x1, y1], d) => {
  const len = Math.hypot(x1 - x0, y1 - y0);
  const nx = -(y1 - y0) / len;
  const ny = (x1 - x0) / len;
  return [[x0 + nx * d, y0 + ny * d], [x1 + nx * d, y1 + ny * d]];
};

const Flower = () => (
  <g>
    {Array.from({ length: 8 }, (_, i) => (
      <ellipse key={i} cx="0" cy="-15" rx="6.5" ry="12" fill={i % 2 ? "#F2A93B" : "#E8892B"} transform={`rotate(${i * 45})`} />
    ))}
    <circle r="7" fill="#C2406F" />
    <circle r="2.6" fill="#F7EBD3" />
  </g>
);

const Diamond = () => (
  <g>
    <rect x="-15" y="-15" width="30" height="30" transform="rotate(45)" fill="none" stroke="#C2406F" strokeWidth="5" />
    <rect x="-6" y="-6" width="12" height="12" transform="rotate(45)" fill="#F2A93B" />
    {[0, 90, 180, 270].map((a) => (
      <circle key={a} cx="0" cy="-27" r="3.4" fill="#F7EBD3" transform={`rotate(${a})`} />
    ))}
  </g>
);

export const Rangoli = ({ edge, axis, gap = 150 }) => {
  const [a, b] = edge;
  const lines = [
    { d: 26, c: "#F2A93B", w: 9 },
    { d: 46, c: "#C2406F", w: 6 },
    { d: 62, c: "#F7EBD3", w: 3 },
  ];
  const [m0, m1] = offsetLine(a, b, 104);
  const len = Math.hypot(m1[0] - m0[0], m1[1] - m0[1]);
  const n = Math.floor(len / gap);
  const side = (
    <>
      {lines.map((l, i) => {
        const [p, q] = offsetLine(a, b, l.d);
        return <path key={i} className="rg-line" d={`M${p[0]} ${p[1]}L${q[0]} ${q[1]}`} stroke={l.c} strokeWidth={l.w} pathLength="1" fill="none" strokeLinecap="round" />;
      })}
      {Array.from({ length: n }, (_, i) => {
        const t = (i + 0.5) / n;
        return (
          <g key={i} className="rg-motif" data-at={t.toFixed(3)} transform={`translate(${(m0[0] + (m1[0] - m0[0]) * t).toFixed(1)} ${(m0[1] + (m1[1] - m0[1]) * t).toFixed(1)})`}>
            <g className="rg-motif-in">{i % 2 ? <Diamond /> : <Flower />}</g>
          </g>
        );
      })}
    </>
  );
  return (
    <g className="rangoli" data-testid="rangoli">
      <g>{side}</g>
      <g transform={`translate(${axis * 2} 0) scale(-1 1)`}>{side}</g>
    </g>
  );
};
