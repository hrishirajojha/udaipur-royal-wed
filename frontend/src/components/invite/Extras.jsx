import { useEffect, useState } from "react";
import { CalendarPlus, MessageCircle } from "lucide-react";
import { saveDates } from "@/lib/ics";

const UNITS = [
  ["days", 86400],
  ["hours", 3600],
  ["minutes", 60],
  ["seconds", 1],
];

const split = (ms) => {
  let s = Math.max(0, Math.floor(ms / 1000));
  return UNITS.map(([label, size]) => {
    const v = Math.floor(s / size);
    s -= v * size;
    return [label, v];
  });
};

const Arch = () => (
  <svg className="cd-arch" viewBox="0 0 60 76" aria-hidden="true" focusable="false">
    <path d="M4 75V34C4 18 15 8 30 2C45 8 56 18 56 34V75" />
  </svg>
);

// Short unit names so the 14px labels sit inside the arches on a 320px phone.
const CD_SHORT = { minutes: "mins", seconds: "secs" };

export const Countdown = ({ target, doneLabel }) => {
  const end = new Date(target).getTime();
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);
  if (now >= end) {
    return (
      <p className="countdown-done" data-testid="countdown-done">
        {doneLabel}
      </p>
    );
  }
  return (
    <ol className="countdown" data-testid="countdown" aria-label="Time until the celebrations begin">
      {split(end - now).map(([label, v]) => (
        <li key={label} className="cd-unit" data-testid={`countdown-${label}`}>
          <Arch />
          <span className="cd-num">{label === "days" ? v : String(v).padStart(2, "0")}</span>
          <span className="cd-label">{CD_SHORT[label] || label}</span>
        </li>
      ))}
    </ol>
  );
};

export const InviteActions = ({ config }) => {
  const share = () => {
    const text = `${config.couple.first} & ${config.couple.second} · ${config.datesLine} · ${config.venue.city}`;
    window.open(`https://wa.me/?text=${encodeURIComponent(`${text}\n${window.location.origin}${window.location.pathname}`)}`, "_blank", "noopener");
  };
  return (
    <div className="inv-actions">
      <button type="button" className="inv-action" onClick={() => saveDates(config)} data-testid="save-dates-button">
        <CalendarPlus size={18} strokeWidth={1.5} aria-hidden="true" />
        Save the dates
      </button>
      <button type="button" className="inv-action" onClick={share} data-testid="whatsapp-share-button">
        <MessageCircle size={18} strokeWidth={1.5} aria-hidden="true" />
        Share on WhatsApp
      </button>
    </div>
  );
};
