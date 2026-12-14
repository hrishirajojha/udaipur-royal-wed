const pad = (n) => String(n).padStart(2, "0");
const local = (iso) => iso.slice(0, 19).replace(/[-:]/g, "");
const esc = (s) => s.replace(/\\/g, "\\\\").replace(/([,;])/g, "\\$1");

const stamp = () => {
  const d = new Date();
  return `${d.getUTCFullYear()}${pad(d.getUTCMonth() + 1)}${pad(d.getUTCDate())}T${pad(d.getUTCHours())}${pad(d.getUTCMinutes())}${pad(d.getUTCSeconds())}Z`;
};

export function buildIcs(config) {
  const tz = config.timezone;
  const loc = esc(`${config.venue.name}, ${config.venue.city}`);
  const now = stamp();
  const events = config.events.map((e) => [
    "BEGIN:VEVENT",
    `UID:${e.id}-2027@vihaan-weds-tara`,
    `DTSTAMP:${now}`,
    `DTSTART;TZID=${tz}:${local(e.start)}`,
    `DTEND;TZID=${tz}:${local(e.end)}`,
    `SUMMARY:${esc(`${e.subtitle || e.name} · ${config.couple.first} & ${config.couple.second}`)}`,
    `LOCATION:${loc}`,
    "END:VEVENT",
  ]);
  return [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//Vihaan & Tara//Invitation//EN",
    "CALSCALE:GREGORIAN",
    "METHOD:PUBLISH",
    "BEGIN:VTIMEZONE",
    `TZID:${tz}`,
    "BEGIN:STANDARD",
    "DTSTART:19700101T000000",
    "TZOFFSETFROM:+0530",
    "TZOFFSETTO:+0530",
    "TZNAME:IST",
    "END:STANDARD",
    "END:VTIMEZONE",
    ...events.flat(),
    "END:VCALENDAR",
    "",
  ].join("\r\n");
}

export function downloadIcs(config) {
  const blob = new Blob([buildIcs(config)], { type: "text/calendar;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  if (!("download" in a)) {
    window.open(url, "_blank", "noopener");
    return;
  }
  a.href = url;
  a.download = "vihaan-tara-celebrations.ics";
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 60000);
}

const IOS = () => /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);

// iPhones open a text/calendar URL straight in Calendar ("Add All"); everyone else, and any failure, gets the file download.
export function saveDates(config) {
  if (!IOS()) return downloadIcs(config);
  const url = `${process.env.REACT_APP_BACKEND_URL}/api/calendar.ics`;
  fetch(url, { method: "HEAD" })
    .then((r) => {
      if (!r.ok) throw new Error(String(r.status));
      window.location.href = url;
    })
    .catch(() => downloadIcs(config));
}
