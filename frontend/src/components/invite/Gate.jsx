export const GateTop = ({ config, topRef, titleRef, datesRef }) => (
  <div className="gate-top" ref={topRef}>
    <div className="gate-title" ref={titleRef}>
      <h1 className="gate-names" data-testid="gate-names">
        {config.couple.first}
        <b className="amp">&amp;</b>
        {config.couple.second}
      </h1>
      <p className="dates-line" ref={datesRef} data-testid="dates-line">
        {config.datesLine}
      </p>
    </div>
  </div>
);

// Reference .cue: guest pill, "SCROLL TO ENTER" and the dripping gold line.
export const Cue = ({ greeting, label, bottomRef }) => (
  <div className="gate-bottom cue" ref={bottomRef} data-testid="scroll-cue">
    <span className="dear" data-testid="greeting-pill">
      {greeting}
    </span>
    {label}
    <i aria-hidden="true" />
  </div>
);

export const LanternLoader = () => (
  <div className="lantern-loader" role="status" aria-label="Loading invitation" data-testid="plate-loader">
    <span className="lantern-loader-body" />
  </div>
);
