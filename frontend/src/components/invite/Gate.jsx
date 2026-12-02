export const GateTop = ({ config, topRef, titleRef, datesRef }) => (
  <div className="gate-top" ref={topRef}>
    <div className="scrim scrim-top" aria-hidden="true" />
    <div className="gate-title" ref={titleRef}>
      <h1 className="gate-names" data-testid="gate-names">
        {config.couple.first} <span className="amp">&amp;</span> {config.couple.second}
      </h1>
      <p className="dates-line" ref={datesRef} data-testid="dates-line">
        {config.datesLine}
      </p>
    </div>
  </div>
);

export const GateBottom = ({ config, greeting, opened, onOpen, onSkip, bottomRef }) => (
  <div className="gate-bottom" ref={bottomRef}>
    <div className="scrim scrim-bottom" aria-hidden="true" />
    <div className="gate-backdrop" aria-hidden="true" />
    <p className="greeting-pill" data-testid="greeting-pill">{greeting}</p>
    <button
      type="button"
      className={`open-button${opened ? " is-gone" : ""}`}
      data-testid="open-button"
      onClick={onOpen}
      tabIndex={opened ? -1 : 0}
      aria-hidden={opened ? "true" : undefined}
    >
      {config.gate.openLabel}
    </button>
    <a
      href="#invitation"
      className={`skip-link${opened ? " is-gone" : ""}`}
      data-testid="skip-intro-link"
      onClick={onSkip}
      tabIndex={opened ? -1 : 0}
      aria-hidden={opened ? "true" : undefined}
    >
      {config.gate.skipLabel}
    </a>
  </div>
);

export const LanternLoader = () => (
  <div className="lantern-loader" role="status" aria-label="Loading invitation" data-testid="plate-loader">
    <span className="lantern-loader-body" />
  </div>
);
