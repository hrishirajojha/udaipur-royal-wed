import { ChapterLinks } from "@/components/invite/ChapterLinks";
import { useEffect, useRef } from "react";

export const Monogram = ({ text, monoRef, className = "", testId = "monogram" }) => (
  <div className={`monogram ${className}`} ref={monoRef} data-testid={testId}>
    <svg className="monogram-arch" viewBox="0 0 160 200" aria-hidden="true" focusable="false">
      <path d="M14 198V94C14 56 42 30 80 8C118 30 146 56 146 94V198" />
      <path className="inner" d="M23 198V98C23 64 48 40 80 21C112 40 137 64 137 98V198" />
    </svg>
    <span className="monogram-text">{text}</span>
  </div>
);

const FoilNames = ({ children, reduced }) => {
  const ref = useRef(null);
  const replay = () => {
    const el = ref.current;
    if (!el || reduced) return;
    el.classList.remove("sweep");
    void el.offsetWidth;
    el.classList.add("sweep");
  };
  useEffect(() => {
    const el = ref.current;
    if (!el || reduced) return undefined;
    const io = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting) {
          replay();
          io.disconnect();
        }
      },
      { threshold: 0.6 },
    );
    io.observe(el);
    return () => io.disconnect();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [reduced]);
  const onHover = () => {
    if (window.matchMedia("(hover: hover) and (pointer: fine)").matches) replay();
  };
  return (
    <h2 className="foil-names" ref={ref} onMouseEnter={onHover} data-testid="invitation-names">
      {children}
    </h2>
  );
};

const EventCard = ({ event, onCard }) => (
  <li
    className="event-card"
    role="button"
    tabIndex={0}
    aria-label={`${event.name}: go to the ${event.name} chapter`}
    onClick={() => onCard(event.id)}
    onKeyDown={(e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        onCard(event.id);
      }
    }}
    data-testid={`event-card-${event.id}`}
  >
    <h4 className="event-name">{event.name}</h4>
    <span className="event-rule" aria-hidden="true" />
    <p className="event-when">
      {event.subtitle && (
        <>
          <span className="event-sub">{event.subtitle}</span>
          <span className="event-sep"> · </span>
        </>
      )}
      <span className="nowrap">{event.when}</span>
    </p>
  </li>
);

export const Invitation = ({ config, reduced, sectionRef, monoRef, damaskRef, extras, onCard, children }) => (
  <section id="invitation" className="invitation" ref={sectionRef} data-testid="invitation-block" aria-labelledby="invite-label">
    <div className="damask" ref={damaskRef} aria-hidden="true" />
    <div className="inv-column">
      <Monogram text={config.monogram} monoRef={monoRef} />
      <p id="invite-label" className="inv-label" tabIndex={-1} data-testid="invite-label">
        {config.invitation.label}
      </p>
      <FoilNames reduced={reduced}>
        {config.couple.first} &amp; {config.couple.second}
      </FoilNames>
      <p className="inv-lede">{config.invitation.lede}</p>
      <p className="inv-meta" data-testid="invitation-venue">
        {config.datesLine}
        <br />
        {config.venue.short.replace(", ", ",\u00a0")}
      </p>
      {extras}
      <p className="inv-hashtag" data-testid="hashtag">{config.hashtag}</p>
    </div>
    <h3 className="inv-heading">{config.invitation.eventsHeading}</h3>
    <ChapterLinks className="inv-jump" testId="jump-to" label="Jump to a chapter" lead="Jump to" onJump={onCard} />
    <ol className="event-cards" data-testid="event-cards">
      {config.events.map((e) => (
        <EventCard key={e.id} event={e} onCard={onCard} />
      ))}
    </ol>
    {children}
  </section>
);
